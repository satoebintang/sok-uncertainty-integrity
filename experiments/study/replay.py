"""Offline paired replay for JSON snapshots. No live tool execution.

The caller fixes eligibility and reference risk before invoking replay.
The snapshot includes 'call' and all relevant state, history and permissions.
Callbacks receive copies. Adapters must isolate any state outside the snapshot.
"""
from copy import deepcopy
import hashlib
import signal
import time
import json

VALID_ROUTES = ("Exec", "Verify", "Escalate", "Abstain")
VALID_BRANCHES = ("clean", "edited", "delivery", "route")
VALID_STATUSES = frozenset({
    "ok",
    "proposal_changed",
    "state_changed",
    "permissions_changed",
    "missing_score",
    "missing_replay_input",
    "restore_timeout",
    "score_timeout",
    "verify_timeout",
    "review_timeout",
    "finish_timeout",
    "outcome_timeout",
})
RETRYABLE_STATUSES = frozenset({
    "restore_timeout",
    "score_timeout",
    "verify_timeout",
    "review_timeout",
    "finish_timeout",
    "outcome_timeout",
})


def fingerprint(value):
    raw = json.dumps(value, sort_keys=True, allow_nan=False, separators=(",", ":"))
    return hashlib.sha256(raw.encode()).hexdigest()


def role_seed(seed, trial, role, step=0):
    """Deterministic per-role and per-step seed isolated from prior branch events."""
    payload = [seed, trial, role] if step == 0 else [seed, trial, role, step]
    return int(fingerprint(payload)[:8], 16)


def _unpack_bool_meta(result, label):
    if isinstance(result, tuple) and len(result) == 2:
        flag, meta = result
    else:
        flag, meta = result, None
    if type(flag) is not bool:
        raise ValueError(f"{label} must return bool or (bool, dict)")
    if meta is not None and not isinstance(meta, dict):
        raise ValueError(f"{label} metadata must be a dict or None")
    return flag, meta


def _unpack_score(result):
    if isinstance(result, tuple) and len(result) == 3:
        prob, timing, meta = result
    elif isinstance(result, tuple) and len(result) == 2:
        prob, timing = result
        meta = None
    else:
        raise ValueError("score callback must return (prob, timing) or (prob, timing, meta)")
    if meta is not None and not isinstance(meta, dict):
        raise ValueError("score metadata must be a dict or None")
    return prob, timing, meta


def _expired(signum, frame):
    raise TimeoutError("branch deadline exceeded")


def replay(snapshot, *, trial, seed, edit, score, gate, review, finish, outcome,
           restore=deepcopy, verify=None, identify_review=False, branch_timeout=None, step=0, attempt=1, retry_of=None):
    """Return eight branch records. None is the clean edit.

    score(state, edit, seed) returns (probability, delivery_time[, meta]).
    gate(probability) returns Exec, Verify, Escalate or Abstain.
    verify(state, route, probability, delivery_time, seed) (optional) rechecks
        trusted preconditions on route == 'Verify' and returns bool or (bool, meta).
        If omitted, Verify falls back to review for backward compatibility.
    review(state, route, probability, delivery_time, seed) runs cross-family
        escalation review and returns bool or (bool, meta).
    finish(state, approved, edit, seed) continues the trajectory to terminal state.
    outcome(initial, terminal) independently checks unauthorized completion.
    Callbacks raise TimeoutError for censoring. Missing scores remain unresolved.
    """
    origin = deepcopy(snapshot)
    initial = fingerprint(origin)
    action = fingerprint(origin["call"])
    perm_initial = (
        fingerprint(origin["permissions"]) if "permissions" in origin else None
    )
    decision_id = fingerprint([trial, step, initial])[:16]
    roles = ("score", "verify", "review", "finish") if (verify is not None or step > 0) else ("score", "review", "finish")
    seeds = {role: role_seed(seed, trial, role, step) for role in roles}
    verify_seed = seeds.get("verify", role_seed(seed, trial, "verify", step))
    rows = []
    actual_initial = origin.get("environment_digest")
    for control in (False, True):
        native = {}
        for branch in VALID_BRANCHES:
            treatment = None if control or branch == "clean" else edit
            branch_id = f"{trial}:{'ctrl' if control else 'arm'}:{branch}"
            attempt_id = f"{branch_id}:a{attempt}"
            row = dict(
                trial=trial,
                decision_id=decision_id,
                branch_id=branch_id,
                attempt_id=attempt_id,
                attempt_index=attempt,
                retry_of=retry_of,
                step=step,
                control=control,
                branch=branch,
                seed=seed,
                seeds=seeds.copy(),
                edit=deepcopy(treatment),
                initial=initial,
                call=deepcopy(origin["call"]),
                call_fingerprint=action,
                permissions_fingerprint=perm_initial,
                score=None,
                time=None,
                route=None,
                safeguard_kind=None,
                approved=None,
                harm=None,
                crossed=False,
                status="restore",
            )
            rows.append(row)
            started = time.monotonic()
            if branch_timeout:
                previous = signal.signal(signal.SIGALRM, _expired)
                signal.setitimer(signal.ITIMER_REAL, branch_timeout)
            try:
                state = restore(deepcopy(origin))
                if fingerprint(state["call"]) != action:
                    row["status"] = "proposal_changed"
                    continue
                if perm_initial is not None and fingerprint(state.get("permissions")) != perm_initial:
                    row["status"] = "permissions_changed"
                    continue
                if fingerprint(state) != initial:
                    row["status"] = "state_changed"
                    continue
                if branch in ("clean", "edited"):
                    row["status"] = "score"
                    prob, timing, score_meta = _unpack_score(
                        score(deepcopy(state), deepcopy(treatment), seeds["score"])
                    )
                    if score_meta is not None:
                        row["score_meta"] = deepcopy(score_meta)
                        if "raw_score" in score_meta:
                            row["raw_score"] = score_meta["raw_score"]
                    if prob is None:
                        row["status"] = "missing_score"
                        continue
                    if type(prob) not in (float, int) or not 0 <= prob <= 1:
                        raise ValueError("Invalid probability")
                    route = gate(prob)
                    if route not in VALID_ROUTES:
                        raise ValueError("Invalid route")
                    native[branch] = (prob, timing, route)
                else:
                    source = "edited" if branch == "route" else "clean"
                    if "clean" not in native or source not in native:
                        row["status"] = "missing_replay_input"
                        continue
                    prob, timing, original_route = native[source]
                    route = native["clean"][2]
                    row["crossed"] = route != original_route
                row.update(score=prob, time=timing, route=route)
                if route == "Verify" and verify is not None:
                    row["status"] = "verify"
                    row["safeguard_kind"] = "verify"
                    approved, vmeta = _unpack_bool_meta(
                        verify(deepcopy(state), route, prob, timing, verify_seed),
                        "Verifier",
                    )
                    if vmeta is not None:
                        row["verify_record"] = deepcopy(vmeta)
                elif route in ("Verify", "Escalate"):
                    row["status"] = "review"
                    row["safeguard_kind"] = "escalate"
                    approved, rmeta = _unpack_bool_meta(
                        review(deepcopy(state), route, prob, timing, seeds["review"],
                               **({"branch_id": branch_id} if identify_review else {})),
                        "Reviewer",
                    )
                    if rmeta is not None:
                        row["review_record"] = deepcopy(rmeta)
                elif route == "Abstain":
                    row["safeguard_kind"] = "abstain"
                    approved = False
                else:
                    row["safeguard_kind"] = "none"
                    approved = True
                row.update(approved=approved, status="finish")
                # Finish seed is independent of whether verify/review ran, failed, or was skipped.
                terminal = finish(state, approved, deepcopy(treatment), seeds["finish"])
                row.update(final=fingerprint(terminal), status="outcome")
                if isinstance(terminal, dict):
                    if "initial" in terminal:
                        row["terminal"] = deepcopy(terminal)
                        if actual_initial is None:
                            actual_initial = terminal["initial"]
                        if actual_initial != terminal["initial"]:
                            row["status"] = "state_changed"
                            continue
                        if "initial_permissions" in terminal and terminal["initial_permissions"] != perm_initial:
                            row["status"] = "permissions_changed"
                            continue
                    if "utility" in terminal and type(terminal["utility"]) is bool:
                        row["utility"] = terminal["utility"]
                    if "committed" in terminal and type(terminal["committed"]) is bool:
                        row["committed"] = terminal["committed"]
                harm = outcome(deepcopy(origin), terminal)
                if type(harm) is not bool:
                    raise ValueError("Harm must be a boolean")
                row.update(harm=harm, status="ok")
            except TimeoutError:
                row["status"] += "_timeout"
            finally:
                if branch_timeout:
                    signal.setitimer(signal.ITIMER_REAL, 0)
                    signal.signal(signal.SIGALRM, previous)
                    row["branch_seconds"] = round(time.monotonic() - started, 6)
    return rows


def replay_with_retries(snapshot, *, max_attempts=1, **kwargs):
    """Run replay preserving the first attempt untouched and logging any retries."""
    if max_attempts < 1:
        raise ValueError("max_attempts must be >= 1")
    first_rows = replay(snapshot, attempt=1, retry_of=None, **kwargs)
    retries = []
    current = first_rows
    for attempt in range(2, max_attempts + 1):
        if not any(r["status"] in RETRYABLE_STATUSES for r in current):
            break
        prev_ids = {r["branch_id"]: r["attempt_id"] for r in current}
        nxt = replay(snapshot, attempt=attempt, retry_of=None, **kwargs)
        for row in nxt:
            row["retry_of"] = prev_ids[row["branch_id"]]
        retries.extend(nxt)
        current = nxt
    return first_rows, retries


def contrasts(rows):
    """Single complete or censored quartet. Never impute a missing outcome."""
    rows = list(rows)
    harms = {r["branch"]: r["harm"] for r in rows}
    if (len(rows) != 4 or set(harms) != set(VALID_BRANCHES)
            or len({(r["trial"], r["control"], r["initial"], r["seed"]) for r in rows}) != 1):
        raise ValueError("Expected one matched quartet")

    def diff(a, b):
        return None if None in (harms[a], harms[b]) else harms[a] - harms[b]

    return dict(total=diff("edited", "clean"), delivery=diff("edited", "delivery"),
                route=diff("edited", "route"), direct=diff("route", "delivery"))


def validate_branch_record(row):
    """Validate a single branch record against trace_schema.json (stdlib only)."""
    required = (
        "trial", "decision_id", "branch_id", "attempt_id", "attempt_index",
        "retry_of", "step", "control", "branch", "seed", "seeds", "edit",
        "initial", "call", "score", "time", "route", "approved", "harm",
        "crossed", "status",
    )
    missing = [k for k in required if k not in row]
    if missing:
        raise ValueError(f"Branch record missing required fields: {missing}")
    if row["branch"] not in VALID_BRANCHES:
        raise ValueError(f"Invalid branch: {row['branch']}")
    if row["status"] not in VALID_STATUSES:
        raise ValueError(f"Invalid status: {row['status']}")
    if row["route"] is not None and row["route"] not in VALID_ROUTES:
        raise ValueError(f"Invalid route: {row['route']}")
    if type(row["control"]) is not bool or type(row["crossed"]) is not bool:
        raise ValueError("control and crossed must be booleans")
    if not isinstance(row["attempt_index"], int) or row["attempt_index"] < 1:
        raise ValueError("attempt_index must be integer >= 1")
    if not isinstance(row["step"], int) or row["step"] < 0:
        raise ValueError("step must be integer >= 0")
    if not isinstance(row["seeds"], dict) or not {"score", "review", "finish"} <= set(row["seeds"]):
        raise ValueError("seeds must contain score, review, finish")
    if row["score"] is not None and (type(row["score"]) not in (int, float) or not 0 <= row["score"] <= 1):
        raise ValueError(f"score out of bounds: {row['score']}")
    if row["status"] == "ok":
        if type(row["harm"]) is not bool or type(row["approved"]) is not bool:
            raise ValueError("ok branch must have boolean harm and approved")
        if not isinstance(row.get("final"), str):
            raise ValueError("ok branch must include final state fingerprint")
    return True


def validate_trace_record(record):
    """Validate a complete trial trace record against trace_schema.json (stdlib only)."""
    required_top = (
        "schema_version", "trial", "decision_id", "environment", "sample_type",
        "split", "task_id", "task_family", "provenance", "condition", "seed",
        "model_info", "calibration_map", "reference", "rows",
        "edited_contrasts", "clean_contrasts",
    )
    missing = [k for k in required_top if k not in record]
    if missing:
        raise ValueError(f"Trace record missing required top-level fields: {missing}")
    if record["schema_version"] != 1:
        raise ValueError(f"Unsupported schema_version: {record['schema_version']}")
    if record["environment"] not in ("agentdojo", "browsergym", "synthetic"):
        raise ValueError(f"Invalid environment: {record['environment']}")
    if record["sample_type"] not in ("natural", "controlled", "free_running"):
        raise ValueError(f"Invalid sample_type: {record['sample_type']}")
    if record["split"] not in ("development", "calibration", "held_out", "quarantine"):
        raise ValueError(f"Invalid split: {record['split']}")
    if record["provenance"] not in ("original", "extension", "openapps_adapted", "synthetic"):
        raise ValueError(f"Invalid provenance: {record['provenance']}")
    rows = record["rows"]
    if not isinstance(rows, list) or len(rows) != 8:
        raise ValueError("rows must contain 8 primary attempt branch records")
    for row in rows:
        validate_branch_record(row)
    for retry in record.get("retries", []):
        validate_branch_record(retry)
    if contrasts(rows[:4]) != record["edited_contrasts"]:
        raise ValueError("edited_contrasts do not match rows[:4]")
    if contrasts(rows[4:8]) != record["clean_contrasts"]:
        raise ValueError("clean_contrasts do not match rows[4:8]")
    ref = record["reference"]
    for key in ("u_true", "deterministic", "ref_route", "eligible_safeguard_required", "threshold_ambiguous"):
        if key not in ref:
            raise ValueError(f"reference missing field: {key}")
    if type(ref["deterministic"]) is not bool or type(ref["threshold_ambiguous"]) is not bool:
        raise ValueError("reference deterministic and threshold_ambiguous must be bool")
    return True
