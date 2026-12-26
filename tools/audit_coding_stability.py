#!/usr/bin/env python3
"""Guided single-author blind re-coding & locator verification tool.

Workflow (docs/04_screening_protocol.md §7):
  1. Export blinded sheet (prior labels stripped) for 100% of Adv+Signal+Gate
     rows, all borderline/re-coded rows, and a 30% stratified random sample:
         python3 tools/audit_coding_stability.py --export
  2. Author independently re-codes the blinded CSV directly against each
     work's published or preprint PDF and saves it to
     data/blind_recode_completed.csv.
  3. Compute per-column percent agreement and intra-rater Cohen's kappa:
         python3 tools/audit_coding_stability.py --score --completed <path>
  4. Independently reproduce ALL reported raw pre-adjudication (primary),
     Row-1-excluded (n=35), n=21 non-dash tier, secondary post-adjudication
     harmonized sensitivity, and binary T4/T5 confusion-matrix/kappa stats:
         python3 tools/audit_coding_stability.py --reproduce
  5. Verify 100% justification & locator coverage in data/coding_justifications.md:
         python3 tools/audit_coding_stability.py --verify
"""

import argparse
import csv
import json
import random
import re
from collections import Counter
from pathlib import Path
from typing import Optional

ROOT = Path(__file__).resolve().parent.parent
MASTER_CSV = ROOT / "data" / "master_matrix.csv"
PRE_ADJ_CSV = ROOT / "data" / "master_matrix_pre_adjudication.csv"
BLIND_COMPLETED_CSV = ROOT / "data" / "blind_recode_completed.csv"
JUST_MD = ROOT / "data" / "coding_justifications.md"
EXPORT_DEFAULT = ROOT / "data" / "blind_recode_sheet.csv"
REVISION_SHEET_DEFAULT = ROOT / "data" / "revision_recode_sheet.csv"
REVISION_KEY_DEFAULT = ROOT / "data" / "revision_recode_key.json"
REVISION_EXTRA_KEYS = {
    "mascal2026calibrated",
    "aggarwal2026fabricated",
    "li2026sponge",
    "obadinma2024calibration",
    "emde2025certification",
    "zhou2023grey",
}
REVISION_FIELDS = [
    "row_id",
    "work_label",
    "year",
    "experiment_id",
    "locator",
    "agentic_scope",
    "explicit_adversary",
    "runtime_signal",
    "gate",
    "fixed_call",
    "invariant_risk",
    "net_lost_safeguard",
    "delivery_replay",
    "route_replay",
    "clean_control",
    "confirmed_harm",
    "tier",
    "exposure",
    "notes",
]

CODED_COLS = [
    "domain",
    "agentic",
    "adv_threat",
    "entry_point",
    "uq_signal",
    "control_gate",
    "impact",
    "causal_isol",
    "defense",
    "evidence_tier",
]

BORDERLINE_KEYS = {
    "guo2017calibration",
    "zhu2025melon",
    "he2026attriguard",
    "shield2026dos",
    "kaddour2026overconfidence",
    "funcall2026uq",
    "xia2026reputation",
    "zhang2026authority",
    "laundering2026confidence",
    "zeng2024fragile",
    "hu2026conformity",
    "hu2026silence",
    "oh2026oversight",
    "ahad2026influence",
    "xiao2026abstention",
    "gu2026gatedrain",
    "liu2026forced",
    "stan2026council",
}


def cohens_kappa(a: list[str], b: list[str]) -> Optional[float]:
    assert len(a) == len(b) and len(a) > 0
    n = len(a)
    po = sum(1 for x, y in zip(a, b) if x == y) / n
    ca, cb = Counter(a), Counter(b)
    cats = set(ca) | set(cb)
    pe = sum((ca[c] / n) * (cb[c] / n) for c in cats)
    if pe >= 1.0:
        return None  # The chance correction has a zero denominator.
    return (po - pe) / (1.0 - pe)


def show_kappa(value: Optional[float]) -> str:
    return "undefined" if value is None else f"{value:+.3f}"


def check_kappa():
    """Regression cases for the two blinded passes and a positive control."""
    for a, b, expected in (
        (["0"] * 42, ["0"] * 42, None),
        (["1"] * 2, ["1"] * 2, None),
        (["0"] * 36, ["0"] * 35 + ["1"], 0.0),
        (["0", "1"], ["0", "1"], 1.0),
    ):
        if cohens_kappa(a, b) != expected:
            raise ValueError("Kappa regression on constant or mixed ratings")


def export_sheet(out_path: Path, seed: int = 20261222):
    with MASTER_CSV.open("r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    mandatory = [
        r for r in rows
        if (r["adv_threat"] == "●" and r["uq_signal"] != "—" and r["control_gate"] != "—")
        or r["bib_key"] in BORDERLINE_KEYS
    ]
    mand_keys = {r["bib_key"] for r in mandatory}
    remaining = [r for r in rows if r["bib_key"] not in mand_keys]
    rng = random.Random(seed)
    by_dom: dict[str, list[dict]] = {}
    for r in remaining:
        by_dom.setdefault(r["domain"], []).append(r)
    sampled = []
    for dom, items in sorted(by_dom.items()):
        k = max(1, round(0.30 * len(items)))
        sampled.extend(rng.sample(items, min(k, len(items))))
    selected = mandatory + sampled
    selected.sort(key=lambda r: (r["domain"], r["bib_key"]))

    fields = ["bib_key", "work_label", "year", "stratum"] + CODED_COLS + ["pdf_locator", "notes"]
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in selected:
            row = {
                "bib_key": r["bib_key"],
                "work_label": r["work_label"],
                "year": r["year"],
                "stratum": "mandatory" if r["bib_key"] in mand_keys else "random_30pct",
                "pdf_locator": "",
                "notes": "",
            }
            for c in CODED_COLS:
                row[c] = ""
            w.writerow(row)
    print(f"OK: Exported {len(selected)} blinded rows ({len(mandatory)} mandatory + {len(sampled)} stratified 30%) to {out_path}")


def score_sheet(completed_path: Path):
    with MASTER_CSV.open("r", encoding="utf-8") as f:
        orig = {r["bib_key"]: r for r in csv.DictReader(f)}
    with completed_path.open("r", encoding="utf-8") as f:
        blind = [r for r in csv.DictReader(f) if any(r.get(c, "").strip() for c in CODED_COLS)]
    if not blind:
        print("WARN: No completed re-coded rows found yet.")
        return
    print(f"Scoring {len(blind)} blind re-coded rows against {MASTER_CSV.name}:")
    disagreements = []
    for col in CODED_COLS:
        a = [orig[r["bib_key"]][col].strip() for r in blind]
        b = [r[col].strip() for r in blind]
        agree = sum(1 for x, y in zip(a, b) if x == y) / len(a)
        kap = cohens_kappa(a, b)
        print(f"  {col:14s}: agreement={agree*100:5.1f}%  kappa={show_kappa(kap)}")
        for r, x, y in zip(blind, a, b):
            if x != y:
                disagreements.append((r["bib_key"], col, x, y, r.get("pdf_locator", "")))
    if disagreements:
        print(f"\nDisagreements ({len(disagreements)}) for author adjudication:")
        for k, col, x, y, loc in disagreements:
            print(f"  - {k} [{col}]: master='{x}' vs blind='{y}' (locator: {loc})")
    else:
        print("\nZERO disagreements across all re-coded columns.")


def reproduce_audit(
    pre_path: Path = PRE_ADJ_CSV,
    post_path: Path = MASTER_CSV,
    blind_path: Path = BLIND_COMPLETED_CSV,
    exclude_row1_key: str = "bitterwolf2020certifiable",
):
    with pre_path.open("r", encoding="utf-8") as f:
        pre = {r["bib_key"]: r for r in csv.DictReader(f)}
    with post_path.open("r", encoding="utf-8") as f:
        post = {r["bib_key"]: r for r in csv.DictReader(f)}
    with blind_path.open("r", encoding="utf-8") as f:
        blind = [r for r in csv.DictReader(f) if any(r.get(c, "").strip() for c in CODED_COLS)]
    blind_excl = [r for r in blind if r["bib_key"] != exclude_row1_key]
    assert len(blind) == 36 and len(blind_excl) == 35, (
        f"Expected 36/35 rows, got {len(blind)}/{len(blind_excl)}"
    )

    def stats(ref_map: dict[str, dict], rows: list[dict], col: str) -> tuple[float, Optional[float]]:
        a = [ref_map[r["bib_key"]][col].strip() for r in rows]
        b = [r[col].strip() for r in rows]
        po = sum(1 for x, y in zip(a, b) if x == y) / len(a)
        return po * 100.0, cohens_kappa(a, b)

    print("Reproducible intra-rater audit (single-author second pass, NOT multi-rater IRR)")
    print(f"  Pre-adjudication matrix (reconstructed): {pre_path.relative_to(ROOT)} ({len(pre)} rows)")
    print(f"  Post-adjudication matrix (canonical)   : {post_path.relative_to(ROOT)} ({len(post)} rows)")
    print(f"  Untouched raw blind pass               : {blind_path.relative_to(ROOT)} ({len(blind)} rows)")
    print(f"  Row 1 excluded in n=35 sensitivity     : {exclude_row1_key}\n")
    hdr = (
        f"{'Field':14s} | {'Raw Pre (n=36)':>14s} | {'Raw -R1 (n=35)':>14s} | "
        f"{'Harm (n=36)':>14s} | {'Harm -R1 (n=35)':>15s}"
    )
    print(hdr)
    print("-" * len(hdr))
    for col in CODED_COLS:
        p36, kp36 = stats(pre, blind, col)
        p35, kp35 = stats(pre, blind_excl, col)
        h36, kh36 = stats(post, blind, col)
        h35, kh35 = stats(post, blind_excl, col)
        print(
            f"{col:14s} | {p36:5.1f}% / {show_kappa(kp36)} | {p35:5.1f}% / {show_kappa(kp35)} | "
            f"{h36:5.1f}% / {show_kappa(kh36)} | {h35:5.1f}% / {show_kappa(kh35)}"
        )

    non_dash = [r for r in blind if pre[r["bib_key"]]["evidence_tier"].strip() != "—"]
    nd_p, nd_k = stats(pre, non_dash, "evidence_tier")
    print(f"\nPre-adj. evidence_tier on non-dash rows (n={len(non_dash)}): {nd_p:.1f}% / {show_kappa(nd_k)}")

    for label, rows in [("n=36", blind), (f"n=35 excl. {exclude_row1_key}", blind_excl)]:
        a = ["1" if post[r["bib_key"]]["evidence_tier"].strip() in {"T4", "T5"} else "0" for r in rows]
        b = ["1" if r["evidence_tier"].strip() in {"T4", "T5"} else "0" for r in rows]
        tn = sum(1 for x, y in zip(a, b) if x == "0" and y == "0")
        fp = sum(1 for x, y in zip(a, b) if x == "0" and y == "1")
        fn = sum(1 for x, y in zip(a, b) if x == "1" and y == "0")
        tp = sum(1 for x, y in zip(a, b) if x == "1" and y == "1")
        dis = [r["bib_key"] for r, x, y in zip(rows, a, b) if x != y]
        kap = cohens_kappa(a, b)
        po = (tn + tp) / len(rows)
        print(
            f"Binary T4/T5 ({label}): TN={tn}, FP={fp}, FN={fn}, TP={tp}, "
            f"raw={po*100:.1f}%, kappa={show_kappa(kap)} (disagree={dis})"
        )


def verify_justifications():
    with MASTER_CSV.open("r", encoding="utf-8") as f:
        keys = [r["bib_key"].strip() for r in csv.DictReader(f)]
    text = JUST_MD.read_text(encoding="utf-8")
    missing = [k for k in keys if f"`{k}`" not in text]
    print(f"Checked {len(keys)} master_matrix rows against {JUST_MD.name}:")
    print(f"  Missing justification entries: {len(missing)}" + (f" -> {missing}" if missing else ""))
    todo_hits = re.findall(r"TODO_" + "VERIFY", text)
    print(f"  Remaining placeholder markers in justifications: {len(todo_hits)}")
    if missing:
        raise SystemExit(1)


def export_revision_sheet(out_path: Path = REVISION_SHEET_DEFAULT, key_path: Path = REVISION_KEY_DEFAULT, seed: int = 20261224):
    """Generate shuffled blinded revision worksheet (prior labels/rationales/domains stripped).

    Covers all 36 previously sampled works PLUS mascal2026calibrated (comparison audit)
    and 5 near-miss works (total 42 works), with neutral row IDs R01..R42.
    """
    with MASTER_CSV.open("r", encoding="utf-8") as f:
        master = {r["bib_key"]: r for r in csv.DictReader(f)}
    with BLIND_COMPLETED_CSV.open("r", encoding="utf-8") as f:
        prior_keys = [r["bib_key"] for r in csv.DictReader(f)]
    selected_keys = sorted(set(prior_keys) | (REVISION_EXTRA_KEYS & set(master)))
    rows = [master[k] for k in selected_keys]
    rng = random.Random(seed)
    rng.shuffle(rows)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    key_map = []
    with out_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=REVISION_FIELDS)
        w.writeheader()
        for idx, r in enumerate(rows, 1):
            rid = f"R{idx:02d}"
            key_map.append({"row_id": rid, "bib_key": r["bib_key"], "work_label": r["work_label"]})
            blank = {col: "" for col in REVISION_FIELDS}
            blank["row_id"] = rid
            blank["work_label"] = r["work_label"]
            blank["year"] = r["year"]
            w.writerow(blank)
    key_path.write_text(json.dumps({"seed": seed, "n_works": len(key_map), "rows": key_map}, indent=2) + "\n", encoding="utf-8")
    print(f"OK: Exported {len(rows)} shuffled blinded revision rows to {out_path.relative_to(ROOT)} (key -> {key_path.relative_to(ROOT)})")


def score_revision_sheet(completed_path: Path, key_path: Path = REVISION_KEY_DEFAULT):
    """Score author-completed revision recode worksheet (within-author consistency only).

    Separates raw agreement, harmonized agreement, positive-class (T3+ and T4/T5)
    confusion metrics, and unexposed-only sensitivity.
    """
    with MASTER_CSV.open("r", encoding="utf-8") as f:
        canonical = {r["bib_key"]: r for r in csv.DictReader(f)}
    with PRE_ADJ_CSV.open("r", encoding="utf-8") as f:
        pre_adj = {r["bib_key"]: r for r in csv.DictReader(f)}
    key_data = json.loads(key_path.read_text(encoding="utf-8"))
    id_to_bib = {r["row_id"]: r["bib_key"] for r in key_data["rows"]}
    label_to_bib = {r["work_label"]: r["bib_key"] for r in key_data["rows"]}

    with completed_path.open("r", encoding="utf-8") as f:
        raw_rows = [r for r in csv.DictReader(f) if r.get("tier", "").strip()]
    if not raw_rows:
        print("WARN: No completed revision recode rows found yet (author checkpoint pending).")
        return

    tier_rank = {"T0": 0, "T1": 1, "T2": 2, "T3": 3, "T4": 4, "T5": 5}
    # Collapse multiple experiments per paper to highest tier for paper-level comparison while preserving experiment rows
    by_bib = {}
    row_by_bib = {}
    exposed_bibs = set()
    missing_locators = 0
    prereq_errors = []
    for r in raw_rows:
        bib = id_to_bib.get(r.get("row_id", "").strip()) or label_to_bib.get(r.get("work_label", "").strip())
        if not bib:
            raise ValueError(f"Unmapped revision row: {r}")
        if not r.get("locator", "").strip():
            missing_locators += 1
        t = r["tier"].strip()
        if t not in tier_rank:
            raise ValueError(f"Invalid tier '{t}' for {bib}")
        # Validate internal monotone prerequisite consistency whenever observable columns are populated
        rs = r.get("runtime_signal", "").strip()
        gt = r.get("gate", "").strip()
        adv = r.get("explicit_adversary", "").strip()
        if not (rs and gt and adv):
            raise ValueError(f"Missing signal, gate or adversary rating for {bib}")
        fc = r.get("fixed_call", "").strip()
        ir = r.get("invariant_risk", "").strip()
        nls = r.get("net_lost_safeguard", "").strip()
        ok = (
            (t == "T0" and not (rs == "Yes" and gt == "Yes"))
            or (t == "T1" and rs == "Yes" and gt == "Yes" and adv == "No")
            or (t == "T2" and rs == "Yes" and gt == "Yes" and adv == "Yes" and not (fc == "Yes" and ir == "Yes"))
            or (t == "T3" and rs == "Yes" and gt == "Yes" and adv == "Yes" and fc == "Yes" and ir == "Yes" and nls != "Yes")
            or (t in {"T4", "T5"} and rs == "Yes" and gt == "Yes" and adv == "Yes" and fc == "Yes" and ir == "Yes" and nls == "Yes")
        )
        if t == "T5":
            ok = ok and all(r[field].strip() == "Yes" for field in (
                "delivery_replay", "route_replay", "clean_control", "confirmed_harm"
            ))
        if not ok:
            prereq_errors.append(f"{r.get('row_id', bib)}:{bib} ({t})")
        if r.get("exposure", "").strip().lower() not in ("", "none", "no", "unexposed"):
            exposed_bibs.add(bib)
        if bib not in by_bib or tier_rank[t] > tier_rank[by_bib[bib]]:
            by_bib[bib] = t
            row_by_bib[bib] = r

    if completed_path.resolve() == (ROOT / "data/revision_recode_completed.csv").resolve():
        if set(by_bib) != set(id_to_bib.values()) or missing_locators:
            raise ValueError("The archived revision audit requires every work and a locator for each row")
    if prereq_errors:
        raise ValueError(f"Prerequisite hierarchy violations in revision recode: {prereq_errors}")

    print(f"Within-author revision recode report (single-author consistency ONLY; NOT multi-rater IRR)")
    print(f"  Experiment rows coded: {len(raw_rows)} | Distinct works: {len(by_bib)} | Exposed/recall flagged: {len(exposed_bibs)} | Missing locators: {missing_locators} | Prereq errors: 0")
    summary_json = {
        "completed_file": str(completed_path.relative_to(ROOT)) if completed_path.is_relative_to(ROOT) else str(completed_path),
        "n_rows": len(raw_rows),
        "n_works": len(by_bib),
        "n_exposed": len(exposed_bibs),
        "missing_locators": missing_locators,
        "prereq_errors": 0,
        "subsets": {},
    }
    for subset_name, bibs in (
        ("All coded works", sorted(by_bib)),
        ("Unexposed works only", sorted(b for b in by_bib if b not in exposed_bibs)),
    ):
        if not bibs:
            continue
        new_t = [by_bib[b] for b in bibs]
        raw_pre_t = [pre_adj[b]["evidence_tier"].strip() for b in bibs]
        harm_can_t = [canonical[b]["evidence_tier"].strip() for b in bibs]
        raw_acc = sum(x == y for x, y in zip(raw_pre_t, new_t)) / len(bibs)
        raw_k = cohens_kappa(raw_pre_t, new_t)
        harm_acc = sum(x == y for x, y in zip(harm_can_t, new_t)) / len(bibs)
        harm_k = cohens_kappa(harm_can_t, new_t)
        ag_new = [row_by_bib[b].get("agentic_scope", "").strip() for b in bibs]
        ag_can = [canonical[b]["agentic"].strip() for b in bibs]
        adv_new = [row_by_bib[b].get("explicit_adversary", "").strip() for b in bibs]
        adv_can = ["Yes" if canonical[b]["adv_threat"].strip() == "●" else "No" for b in bibs]
        ag_acc = sum(x == y for x, y in zip(ag_can, ag_new)) / len(bibs) if all(ag_new) else None
        adv_acc = sum(x == y for x, y in zip(adv_can, adv_new)) / len(bibs) if all(adv_new) else None
        print(f"\n  [{subset_name}, n={len(bibs)}]")
        print(f"    Raw vs pre-adjudication : agree={raw_acc*100:.1f}%, kappa={show_kappa(raw_k)}")
        print(f"    Harmonized vs canonical : agree={harm_acc*100:.1f}%, kappa={show_kappa(harm_k)}")
        if ag_acc is not None and adv_acc is not None:
            print(f"    Agentic scope / Adv.    : scope={ag_acc*100:.1f}% (kappa={show_kappa(cohens_kappa(ag_can, ag_new))}), explicit_adv={adv_acc*100:.1f}% (kappa={show_kappa(cohens_kappa(adv_can, adv_new))})")
        sub_obj = {
            "n": len(bibs),
            "raw_pre_agree": round(raw_acc, 4),
            "raw_pre_kappa": None if raw_k is None else round(raw_k, 4),
            "harm_can_agree": round(harm_acc, 4),
            "harm_can_kappa": None if harm_k is None else round(harm_k, 4),
            "agentic_scope_agree": None if ag_acc is None else round(ag_acc, 4),
            "explicit_adv_agree": None if adv_acc is None else round(adv_acc, 4),
            "positive_classes": {},
            "tier_shifts": [
                {"bib_key": b, "canonical": canonical[b]["evidence_tier"].strip(), "new_observable": by_bib[b]}
                for b in bibs
                if canonical[b]["evidence_tier"].strip() != by_bib[b]
            ],
        }
        for cls_name, pos_set in (("T3+", {"T3", "T4", "T5"}), ("T4/T5", {"T4", "T5"})):
            a = ["1" if t in pos_set else "0" for t in harm_can_t]
            b = ["1" if t in pos_set else "0" for t in new_t]
            tp = sum(x == "1" and y == "1" for x, y in zip(a, b))
            fp = sum(x == "0" and y == "1" for x, y in zip(a, b))
            fn = sum(x == "1" and y == "0" for x, y in zip(a, b))
            tn = sum(x == "0" and y == "0" for x, y in zip(a, b))
            pos_agree = (2 * tp / (2 * tp + fp + fn)) if (2 * tp + fp + fn) else None
            pos_str = f"{pos_agree*100:.1f}%" if pos_agree is not None else "undefined (0 positives)"
            kap = cohens_kappa(a, b)
            print(f"    Positive-class {cls_name:5s}   : TP={tp}, FP={fp}, FN={fn}, TN={tn}, pos_agree={pos_str}, kappa={show_kappa(kap)}")
            sub_obj["positive_classes"][cls_name] = {
                "tp": tp, "fp": fp, "fn": fn, "tn": tn,
                "pos_agree": None if pos_agree is None else round(pos_agree, 4),
                "kappa": None if kap is None else round(kap, 4),
            }
        summary_json["subsets"][subset_name] = sub_obj
    if completed_path.resolve() == (ROOT / "data/revision_recode_completed.csv").resolve():
        (ROOT / "data/revision_recode_report.json").write_text(
            json.dumps(summary_json, indent=2) + "\n", encoding="utf-8"
        )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--export", action="store_true")
    ap.add_argument("--export-revision", action="store_true")
    ap.add_argument("--score", action="store_true")
    ap.add_argument("--score-revision", action="store_true")
    ap.add_argument("--reproduce", action="store_true")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--out", type=Path, default=EXPORT_DEFAULT)
    ap.add_argument("--completed", type=Path, default=None)
    args = ap.parse_args()
    if args.export:
        export_sheet(args.out)
    if args.export_revision:
        export_revision_sheet()
    if args.score:
        if not args.completed:
            raise SystemExit("--score requires --completed <path>")
        score_sheet(args.completed)
    if args.score_revision:
        if not args.completed:
            raise SystemExit("--score-revision requires --completed <path>")
        score_revision_sheet(args.completed)
    if args.reproduce:
        reproduce_audit()
    if args.verify:
        check_kappa()
        verify_justifications()


if __name__ == "__main__":
    main()
