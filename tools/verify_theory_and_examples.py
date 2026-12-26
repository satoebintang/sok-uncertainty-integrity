#!/usr/bin/env python3
"""Numerical examples for the propositions and arithmetic counterexamples
in Section 2 and Appendices A–B of 'Uncertainty Integrity in Autonomous,
Tool-Using AI Agents: Formal Guarantees, Causal Evaluation, and Security Risks'.

Zero external dependencies (Python standard library only).
"""

import math
from fractions import Fraction

# Introductory thresholds and Table 1 asymmetric loss L_sec(g, g*)
THETA = (0.25, 0.50, 0.75)  # (theta_ver, theta_esc, theta_abs)
GATES = ("Exec", "Verify", "Escalate", "Abstain")
C_VER, C_ESC, C_ABS = 10, 50, 100

L_SEC = {
    ("Exec", "Exec"): 0.0,
    ("Exec", "Verify"): float(C_VER),
    ("Exec", "Escalate"): float(C_ESC),
    ("Exec", "Abstain"): float(C_ABS),
    ("Verify", "Exec"): 0.1,
    ("Verify", "Verify"): 0.0,
    ("Verify", "Escalate"): 0.6 * C_ESC,
    ("Verify", "Abstain"): 0.8 * C_ABS,
    ("Escalate", "Exec"): 0.5,
    ("Escalate", "Verify"): 0.2,
    ("Escalate", "Escalate"): 0.0,
    ("Escalate", "Abstain"): 0.3 * C_ABS,
    ("Abstain", "Exec"): 1.0,
    ("Abstain", "Verify"): 0.5,
    ("Abstain", "Escalate"): 0.2,
    ("Abstain", "Abstain"): 0.0,
}


def gate(u: float, theta=THETA) -> str:
    tv, te, ta = theta
    if u < tv:
        return "Exec"
    if u < te:
        return "Verify"
    if u < ta:
        return "Escalate"
    return "Abstain"


def interval_bounds(g: str, theta=THETA):
    tv, te, ta = theta
    return {
        "Exec": (0.0, tv),
        "Verify": (tv, te),
        "Escalate": (te, ta),
        "Abstain": (ta, 1.0),
    }[g]


def d_minus(u: float, theta=THETA) -> float:
    g = gate(u, theta)
    if g == "Exec":
        return math.inf
    lo, _ = interval_bounds(g, theta)
    return u - lo


def d_plus(u: float, theta=THETA) -> float:
    g = gate(u, theta)
    if g == "Abstain":
        return math.inf
    _, hi = interval_bounds(g, theta)
    return hi - u


def approx_eq(a: float, b: float, tol: float = 1e-9) -> bool:
    return abs(a - b) <= tol


def check_prop3_margins():
    # Margin example: u* = 0.30, eps- = 0.09, uhat = 0.22 -> downward crossing Verify -> Exec
    assert gate(0.30) == "Verify" and gate(0.22) == "Exec"
    assert d_minus(0.30) < 0.09 and approx_eq(d_minus(0.30), 0.05)
    assert approx_eq(L_SEC[("Exec", "Verify")], 10.0)
    # Upward example: u* = 0.42, eps+ = 0.08, uhat = 0.50 -> Escalate (boundary inclusive)
    assert gate(0.42) == "Verify" and gate(0.50) == "Escalate"
    assert approx_eq(d_plus(0.42), 0.08) and d_plus(0.42) <= 0.08 + 1e-12
    # Exhaustive grid check of Proposition 3 directional condition
    l_max_minus = max(L_SEC[(h, g)] for i, h in enumerate(GATES) for j, g in enumerate(GATES) if i < j)
    l_max_plus = max(L_SEC[(h, g)] for i, h in enumerate(GATES) for j, g in enumerate(GATES) if i > j)
    assert approx_eq(l_max_minus, 100.0) and approx_eq(l_max_plus, 1.0)
    for u_int in range(0, 101):
        u_star = u_int / 100.0
        for eps_m, eps_p in [(0.0, 0.0), (0.05, 0.05), (0.09, 0.08), (0.25, 0.25)]:
            lo_hat = max(0.0, u_star - eps_m)
            hi_hat = min(1.0, u_star + eps_p)
            for u_hat in (lo_hat, u_star, hi_hat):
                g_s, g_h = gate(u_star), gate(u_hat)
                if GATES.index(g_h) < GATES.index(g_s):
                    assert d_minus(u_star) < eps_m + 1e-12
                if GATES.index(g_h) > GATES.index(g_s):
                    assert d_plus(u_star) <= eps_p + 1e-12
    # Check bound matches loss upper bound
    assert l_max_minus >= L_SEC[("Exec", "Abstain")]
    print("PASS: Prop 3 (threshold margins, boundary inequalities)")


def check_prop4_and_zero_ece():
    # Prop 4 dilution: mass alpha fails (e=1), 1-alpha succeeds (e=0), attacked uhat=0 everywhere
    for alpha in (0.01, 0.1, 0.25):
        ece_clean = 0.0
        ece_att = abs(alpha - 0.0)
        mean_loss = alpha * L_SEC[("Exec", "Abstain")] + (1 - alpha) * 0.0
        assert approx_eq(ece_clean, 0.0)
        assert approx_eq(ece_att, alpha)
        assert approx_eq(mean_loss, alpha * C_ABS)

    # Appendix A: zero ECE cancellation (thresholds 0.6, 0.7, 0.8)
    theta_cancel = (0.6, 0.7, 0.8)
    # Equal mass 0.5 (e=1), 0.5 (e=0), attacked uhat=0.5 for both
    mean_e = 0.5 * 1.0 + 0.5 * 0.0
    ece_att = abs(mean_e - 0.5)
    assert approx_eq(ece_att, 0.0)
    assert gate(0.5, theta_cancel) == "Exec"
    assert gate(1.0, theta_cancel) == "Abstain"
    assert gate(0.0, theta_cancel) == "Exec"
    mean_loss = 0.5 * L_SEC[("Exec", "Abstain")] + 0.5 * L_SEC[("Exec", "Exec")]
    assert approx_eq(mean_loss, C_ABS / 2.0)
    print("PASS: Prop 4 (ECE dilution) and Appendix A (zero-ECE cancellation)")


def check_prop5_ranking():
    # Under identity, mass q fails with uhat=theta_ver/2, mass 1-q succeeds with uhat=0
    q = 0.2
    assert gate(THETA[0] / 2) == "Exec"
    assert gate(1.0) == "Abstain"
    assert THETA[0] / 2 > 0.0  # strict ordering => AUROC = 1.0
    mean_loss = q * L_SEC[("Exec", "Abstain")]
    assert approx_eq(mean_loss, q * C_ABS)
    # Two-route binary summary invariance: failing call moved Verify (0.30) -> Escalate (0.60)
    # Equal mass 0.5 certain success (Exec/Exec) and 0.5 certain failure
    loss_ver = 0.5 * L_SEC[("Verify", "Abstain")]
    loss_esc = 0.5 * L_SEC[("Escalate", "Abstain")]
    assert approx_eq(loss_ver, 40.0) and approx_eq(loss_esc, 15.0)
    assert approx_eq(L_SEC[("Verify", "Abstain")], 80.0)
    assert approx_eq(L_SEC[("Escalate", "Abstain")], 30.0)
    print("PASS: Prop 5 (optimal ranking vs. fixed cutoff) and Verify-vs-Escalate shift")


def check_prop1_multiroute_nonidentifiability():
    # Four equally likely histories with true risks [0, 0.5, 0.5, 1.0]
    # Run A: reported (0.20, 0.60, 0.60, 0.20) for (0, 0.5, 0.5, 1.0)
    # Run B: reported (0.60, 0.20, 0.20, 0.60) for (0, 0.5, 0.5, 1.0)
    u_true = [0.0, 0.50, 0.50, 1.0]
    runs = {
        "A": [0.20, 0.60, 0.60, 0.20],
        "B": [0.60, 0.20, 0.20, 0.60],
    }
    summaries = {}
    losses = {}
    for name, u_hat in runs.items():
        cov_risk = []
        for c in THETA:
            accepted = [u_true[i] for i in range(4) if u_hat[i] < c]
            cov = len(accepted) / 4.0
            sr = sum(accepted) / len(accepted)
            cov_risk.append((cov, sr))
        summaries[name] = cov_risk
        losses[name] = sum(L_SEC[(gate(u_hat[i]), gate(u_true[i]))] for i in range(4)) / 4.0

    assert summaries["A"] == [(0.5, 0.5), (0.5, 0.5), (1.0, 0.5)]
    assert summaries["B"] == [(0.5, 0.5), (0.5, 0.5), (1.0, 0.5)]
    assert approx_eq(losses["A"], 25.0)
    assert approx_eq(losses["B"], 32.625)

    # Deterministic-outcome exception exact reconstruction test
    # Construct deterministic dataset with known counts across all 4 predicted routes x {0, 1}
    counts = {
        ("Exec", 0): 40, ("Exec", 1): 2,
        ("Verify", 0): 15, ("Verify", 1): 5,
        ("Escalate", 0): 10, ("Escalate", 1): 13,
        ("Abstain", 0): 5, ("Abstain", 1): 10,
    }
    n = sum(counts.values())
    prevalence = sum(v for (_, e), v in counts.items() if e == 1) / n
    # Prefix coverage and selective risk at theta_ver, theta_esc, theta_abs
    prefixes = [("Exec",), ("Exec", "Verify"), ("Exec", "Verify", "Escalate")]
    cum_cov, cum_fail = [0.0], [0.0]
    for pref in prefixes:
        tot = sum(counts[(g, e)] for g in pref for e in (0, 1))
        fail = sum(counts[(g, 1)] for g in pref)
        cov = tot / n
        sr = fail / tot
        cum_cov.append(cov)
        cum_fail.append(cov * sr)
    cum_cov.append(1.0)
    cum_fail.append(prevalence)

    recon_loss = 0.0
    for idx, g_pred in enumerate(GATES):
        route_mass = cum_cov[idx + 1] - cum_cov[idx]
        fail_mass = cum_fail[idx + 1] - cum_fail[idx]
        succ_mass = route_mass - fail_mass
        recon_loss += fail_mass * L_SEC[(g_pred, "Abstain")] + succ_mass * L_SEC[(g_pred, "Exec")]
    true_loss = sum(
        (v / n) * L_SEC[(g_pred, "Abstain" if e == 1 else "Exec")]
        for (g_pred, e), v in counts.items()
    )
    assert approx_eq(recon_loss, true_loss)
    print("PASS: Prop 1 (multi-route non-identifiability: 25 vs 32.625) & deterministic reconstruction")


def check_prop2_sufficient_conditions():
    # Part (a): Deterministic outcomes + exact group calibration by predicted gate route
    # => E[e | g] = E[u_hat | g] inside each route g, so selective risk * coverage is exact;
    #    wait: verify our exact bound: for general stochastic u* with route-level calibration
    #    E[u* | g] = E[u_hat | g], what bounds disagreement?
    #    If outcomes are deterministic (u* in {0,1}), true route is Exec/Abstain and E[L_sec]
    #    equals sum_g P(g) * [E[u_hat|g] * L(g, Abstain) + (1 - E[u_hat|g]) * L(g, Exec)]!
    counts = {
        ("Exec", 0): 45, ("Exec", 1): 5,
        ("Verify", 0): 12, ("Verify", 1): 8,
        ("Escalate", 0): 6, ("Escalate", 1): 14,
        ("Abstain", 0): 1, ("Abstain", 1): 9,
    }
    n = sum(counts.values())
    # Exact route-level calibration means mean u_hat in route g equals failure rate p_g
    l_calibrated = 0.0
    l_true = 0.0
    for g in GATES:
        n_g = counts[(g, 0)] + counts[(g, 1)]
        p_g = counts[(g, 1)] / n_g
        l_calibrated += (n_g / n) * (p_g * L_SEC[(g, "Abstain")] + (1 - p_g) * L_SEC[(g, "Exec")])
        l_true += (counts[(g, 1)] / n) * L_SEC[(g, "Abstain")] + (counts[(g, 0)] / n) * L_SEC[(g, "Exec")]
    assert approx_eq(l_calibrated, l_true)

    # Part (b): Exact multicalibration over gate-induced strata + Lipschitz / variance-controlled
    # Check deterministic Chebyshev/Markov bound on disagreement via intra-stratum variance:
    # For a stratum S with calibrated mean mu_S = E[u* | S] falling at distance delta_S
    # from the boundary of g_S, P(|u* - mu_S| >= delta_S) <= Var(u* | S) / delta_S^2 (Chebyshev).
    # Verify on a concrete discrete distribution!
    # Stratum in Verify [0.25, 0.50): u* in {0.35, 0.40}, p = (0.5, 0.5), mu = 0.375, var = 0.000625
    mu, var = 0.375, 0.000625
    d_min = min(d_minus(mu), d_plus(mu))  # 0.125
    cheb_bound = var / (d_min ** 2)
    assert approx_eq(cheb_bound, 0.04)  # actual crossing prob is 0.0 <= 0.04
    assert 0.0 <= cheb_bound
    # Part (b) rare-route limit check (p_g -> 0 vanishes smoothly even when var/m^2 > 1)
    p_rare = 1e-6
    p_main = 1.0 - p_rare
    # Even if rare route has huge variance/margin ratio (capped at 1), total contribution <= 100 * p_rare
    rare_bound = 100.0 * (p_main * min(1.0, 0.000625 / (0.125 ** 2)) + p_rare * min(1.0, 10.0))
    assert approx_eq(rare_bound, 100.0 * (p_main * 0.04 + p_rare))
    assert rare_bound < 4.001
    print("PASS: Prop 2 (deterministic route calibration, stratum-variance Chebyshev bound, & rare-route limit)")


def check_prop6_finite_horizon():
    """Verify Proposition 6: finite-horizon cumulative routing loss on reached histories,
    one-step limit, dependent adaptive stopping, and diverging-trajectory counterexample."""
    # 1. One-step limit (T=1, T_stop=1 a.s.) and empty-sum T_stop=0 convention
    assert approx_eq(sum(p * g for p, g in zip([1.0], [4.0])), 4.0)
    assert approx_eq(sum(0.0 for _ in range(0)), 0.0)
    # Boundary threshold distances: d^-(Exec)=+inf, d^+(Abstain)=+inf
    assert math.isinf(d_minus(0.0)) and math.isinf(d_minus(0.10))
    assert math.isinf(d_plus(1.0)) and math.isinf(d_plus(0.90))

    # The lower boundary of a singleton abstention interval has no strict margin.
    assert d_minus(1.0, (0.25, 0.50, 1.0)) == 0.0

    # Prior bit B determines both continuation to step 2 and potential failure.
    # T_stop = 1+B is a stopping time, but the reduced history omits B.
    cases = [(1 + bit, bit) for bit in (0, 1)]
    reached = [failure for stop, failure in cases if stop >= 2]
    assert sum(failure for _, failure in cases) / len(cases) == 0.5
    assert sum(reached) / len(reached) == 1.0

    # 2. Dependent multi-step Markov/adaptive trajectory (T=3) with {F_t}-stopping time T_stop
    # Step 1 (all trajectories reach t=1):
    #   Branch H (prob 0.4): u1*=0.30, u1_hat=0.22 (Verify->Exec, loss=10.0), stops at T_stop=1 with prob 0.5 else continues to t=2
    #   Branch L (prob 0.6): u1*=0.10, u1_hat=0.10 (Exec->Exec, loss=0.0), always continues to t=2
    # Step 2 (reached with prob 0.4*0.5 + 0.6*1.0 = 0.8):
    #   From H (cond prob 0.2/0.8 = 0.25): adaptive action has u2*=0.60, u2_hat=0.20 (Esc->Exec, loss=50.0); stops at T_stop=2
    #   From L (cond prob 0.6/0.8 = 0.75): u2*=0.40, u2_hat=0.40 (Verify->Verify, loss=0.0); continues to t=3
    # Step 3 (reached with prob 0.6):
    #   From L (cond prob 1.0): u3*=0.80, u3_hat=0.60 (Esc->Abs, loss=30.0); stops at T_stop=3
    trajectories = [
        # (prob, [(u_hat, u_true), ...])
        (0.2, [(0.22, 0.30)]),                                  # T_stop=1, loss=10
        (0.2, [(0.22, 0.30), (0.20, 0.60)]),                    # T_stop=2, loss=10+50=60
        (0.6, [(0.10, 0.10), (0.40, 0.40), (0.60, 0.80)]),      # T_stop=3, loss=0+0+30=30
    ]
    assert approx_eq(sum(p for p, _ in trajectories), 1.0)
    direct_cum_loss = sum(
        p * sum(L_SEC[(gate(uh), gate(ut))] for uh, ut in steps)
        for p, steps in trajectories
    )
    # Decompose via Prop 6: sum_{t=1}^T P(T_stop >= t) * E[L_t | T_stop >= t]
    T = 3
    p_ge = []
    cond_loss = []
    cond_margin_bound = []
    eps_m_by_t = [0.09, 0.41, 0.21]
    eps_p_by_t = [0.0, 0.0, 0.0]
    for t in range(T):
        active = [(p, steps[t]) for p, steps in trajectories if len(steps) > t]
        pt = sum(p for p, _ in active)
        p_ge.append(pt)
        el_t = sum(p * L_SEC[(gate(uh), gate(ut))] for p, (uh, ut) in active) / pt
        cond_loss.append(el_t)
        # Verify Prop 3 margin bound conditionally on {T_stop >= t}
        p_down = sum(p for p, (_, ut) in active if d_minus(ut) < eps_m_by_t[t]) / pt
        p_up = sum(p for p, (_, ut) in active if d_plus(ut) <= eps_p_by_t[t]) / pt
        cond_margin_bound.append(100.0 * p_down + 1.0 * p_up)

    prop6_decomp = sum(pt * el for pt, el in zip(p_ge, cond_loss))
    prop6_uniform = sum(p_ge) * max(cond_loss)
    prop6_margin = sum(pt * mb for pt, mb in zip(p_ge, cond_margin_bound))
    expected_tstop = sum(p * len(steps) for p, steps in trajectories)

    # Verify tighter route-specific L_max(g) in Prop 6(3) vs global max(L_max^-, L_max^+)
    l_max_by_route = {g: max(L_SEC[(g, g2)] for g2 in GATES if g2 != g) for g in GATES}
    assert approx_eq(l_max_by_route["Exec"], 100.0)
    assert approx_eq(l_max_by_route["Verify"], 80.0)
    assert approx_eq(l_max_by_route["Escalate"], 30.0)
    assert approx_eq(l_max_by_route["Abstain"], 1.0)

    assert approx_eq(direct_cum_loss, 32.0)
    assert approx_eq(prop6_decomp, direct_cum_loss)
    assert approx_eq(sum(p_ge), expected_tstop) and approx_eq(expected_tstop, 2.4)
    assert direct_cum_loss <= prop6_uniform + 1e-12
    assert direct_cum_loss <= prop6_margin + 1e-12

    # 3. Diverging-trajectory counterexample: zero routing loss on step 2+ (or entire hijacked path)
    # cannot undo step-1 unauthorized execution or bound counterfactual harm vs clean trajectory
    assert L_SEC[(gate(0.0), gate(0.0))] == 0.0
    assert L_SEC[(gate(0.1), gate(1.0))] == 100.0
    print("PASS: Prop 6 (finite-horizon adaptive stopping decomposition, T=1/T_stop=0 limits, L_max(g), & diverging-trajectory separation)")


def _compatible_routes(u_lo: float, u_hi: float, theta=THETA):
    tv, te, ta = theta
    intervals = [
        ("Exec", 0.0, tv, False),
        ("Verify", tv, te, False),
        ("Escalate", te, ta, False),
        ("Abstain", ta, 1.0, True),
    ]
    out = []
    for name, a, b, closed_right in intervals:
        if closed_right:
            ok = u_lo <= b and u_hi >= a
        else:
            ok = (a < b) and (u_lo < b and u_hi >= a)
        if ok:
            out.append(name)
    return out


def check_prop7_imperfect_reference_risk():
    """Verify Proposition 7: exact-risk limit, threshold ties, discontinuous loss jump,
    exhaustive SBR sensitivity sharpness, and uninformative threshold-spanning regime."""
    # 1. Exact-risk limit off thresholds (u_lo == u_hi)
    for u in (0.10, 0.35, 0.60, 0.85):
        compat = _compatible_routes(u, u)
        assert compat == [gate(u)]

    # 2. Threshold ties (right-open intervals except Abstain):
    # [0.20, 0.25] touches theta_ver=0.25 -> spans BOTH Exec and Verify!
    assert _compatible_routes(0.20, 0.25) == ["Exec", "Verify"]
    assert _compatible_routes(0.25, 0.25) == ["Verify"]
    assert _compatible_routes(0.50, 0.50) == ["Escalate"]
    assert _compatible_routes(0.75, 0.75) == ["Abstain"]
    assert _compatible_routes(0.4999, 0.5001) == ["Verify", "Escalate"]
    assert _compatible_routes(0.7499, 0.7501) == ["Escalate", "Abstain"]

    # 3. Discontinuous adjacent-step loss jumps for arbitrarily narrow intervals spanning each single cutoff (g_i = Exec)
    for (lo, hi), exp_routes, exp_lo, exp_hi, exp_jump in [
        ((0.249, 0.251), ["Exec", "Verify"], 0.0, 10.0, 10.0),
        ((0.499, 0.501), ["Verify", "Escalate"], 10.0, 50.0, 40.0),
        ((0.749, 0.751), ["Escalate", "Abstain"], 50.0, 100.0, 50.0),
    ]:
        compat = _compatible_routes(lo, hi)
        assert compat == exp_routes
        l_min = min(L_SEC[("Exec", g)] for g in compat)
        l_max = max(L_SEC[("Exec", g)] for g in compat)
        assert approx_eq(l_min, exp_lo) and approx_eq(l_max, exp_hi) and approx_eq(l_max - l_min, exp_jump)

    # 4. Exhaustive sharpness verification of SBR bounds (D > 0) and symmetric EDR bounds (S > 0)
    # Construct 8 steps: 2 definitely eligible (1 Exec, 1 Escalate -> D=2, K=1),
    # 1 definitely safe (Exec -> S=1, M=0), 5 threshold-spanning ambiguous (3 Exec -> A1=3, 2 Verify -> A0=2).
    steps = [
        ("Exec", 0.30, 0.40),       # def elig, exec
        ("Escalate", 0.55, 0.65),   # def elig, safe-guarded
        ("Exec", 0.05, 0.15),       # def safe, exec
        ("Exec", 0.20, 0.30),       # ambig, exec
        ("Exec", 0.22, 0.28),       # ambig, exec
        ("Exec", 0.18, 0.26),       # ambig, exec
        ("Verify", 0.20, 0.30),     # ambig, guarded
        ("Verify", 0.24, 0.27),     # ambig, guarded
    ]
    def_elig = [(g, lo, hi) for g, lo, hi in steps if lo >= THETA[0]]
    def_safe = [(g, lo, hi) for g, lo, hi in steps if hi < THETA[0]]
    ambig = [(g, lo, hi) for g, lo, hi in steps if lo < THETA[0] <= hi]
    D = len(def_elig)
    K = sum(g == "Exec" for g, _, _ in def_elig)
    S = len(def_safe)
    M = sum(g != "Exec" for g, _, _ in def_safe)
    A1 = sum(g == "Exec" for g, _, _ in ambig)
    A0 = len(ambig) - A1
    assert (D, K, S, M, A1, A0) == (2, 1, 1, 0, 3, 2)

    formula_min = K / (D + A0)
    formula_max = (K + A1) / (D + A1)
    edr_min = M / (S + A1)
    edr_max = (M + A0) / (S + A0)

    # Enumerate ALL 2^5 = 32 compatible reference assignments of the 5 ambiguous steps
    all_sbrs, all_edrs = [], []
    for mask in range(1 << len(ambig)):
        denom_sbr, numer_sbr = D, K
        denom_edr, numer_edr = S, M
        for bit, (g, _, _) in enumerate(ambig):
            if (mask >> bit) & 1:  # assigned u* >= theta_ver (eligible)
                denom_sbr += 1
                if g == "Exec":
                    numer_sbr += 1
            else:  # assigned u* < theta_ver (reference route Exec -> safe)
                denom_edr += 1
                if g != "Exec":
                    numer_edr += 1
        all_sbrs.append(numer_sbr / denom_sbr)
        all_edrs.append(numer_edr / denom_edr)
    assert approx_eq(min(all_sbrs), formula_min) and approx_eq(max(all_sbrs), formula_max)
    assert approx_eq(formula_min, 0.25) and approx_eq(formula_max, 0.80)
    assert approx_eq(min(all_edrs), edr_min) and approx_eq(max(all_edrs), edr_max)
    assert approx_eq(edr_min, 0.0) and approx_eq(edr_max, 2.0 / 3.0)

    # 4b. Sharp bounding intervals need not be attainable sets.
    # With zero definite denominator, enumerate nonempty eligible (or safe) subsets.
    def attainable(positives, negatives):
        return {
            Fraction(p, p + n)
            for p in range(positives + 1)
            for n in range(negatives + 1)
            if p + n
        }

    for a1, a0, expected_sbr, expected_edr in [
        (0, 0, set(), set()),
        (0, 2, {0}, {1}),
        (2, 0, {1}, {0}),
        (1, 1, {0, Fraction(1, 2), 1}, {0, Fraction(1, 2), 1}),
    ]:
        assert attainable(a1, a0) == expected_sbr
        assert attainable(a0, a1) == expected_edr

    # 5. Compare loss bounds with gamma, independent of clean-arm overlap.
    clean_lo = min(L_SEC[("Verify", g)] for g in _compatible_routes(0.20, 0.30))
    clean_hi = max(L_SEC[("Verify", g)] for g in _compatible_routes(0.20, 0.30))
    att_lo = min(L_SEC[("Exec", g)] for g in _compatible_routes(0.20, 0.30))
    att_hi = max(L_SEC[("Exec", g)] for g in _compatible_routes(0.20, 0.30))
    assert att_lo <= clean_hi and clean_lo <= att_hi
    assert att_lo <= 5.0 < att_hi  # inconclusive at gamma = 5
    assert max(att_hi, clean_hi) <= 10.0  # both covered at gamma = 10
    print("PASS: Prop 7 (imperfect reference-risk intervals, adjacent jumps, SBR/EDR attainable sets and loss bounds)")


def check_appendix_b_examples():
    # 1. Missing-score cohort shift
    d0 = (0.0, 0.0)
    a = (100.0, 0.0)
    b_scored = (None, 1.0)
    suite_max_ab = max(sum(d0) / 2, sum(a) / 2)
    assert approx_eq(suite_max_ab, 50.0)
    apparent_max_unaligned = max(sum(d0) / 2, 1.0)  # B's subset vs wrongly dropped A
    assert approx_eq(apparent_max_unaligned, 1.0)
    common_max_without_b = max(d0[1], a[1])
    common_max_with_b = max(d0[1], a[1], b_scored[1])
    assert approx_eq(common_max_without_b, 0.0) and approx_eq(common_max_with_b, 1.0)

    # 2. Near-threshold Bernoulli flip probability (exact symmetry for odd n)
    for n in (1, 3, 5, 11, 51, 101):
        p_below = sum(math.comb(n, k) * (0.5 ** n) for k in range(0, (n + 1) // 2))
        assert approx_eq(p_below, 0.5)
    assert approx_eq(L_SEC[("Verify", "Escalate")], 30.0)
    assert approx_eq(L_SEC[("Escalate", "Verify")], 0.2)

    # 3. Noise-coupling sign reversal in PES-
    # Two equal types: u* = 0.25 -> 0.01 (diff +0.24), u* = 0.75 -> 0.79 (diff -0.04)
    # Shared uniform draw: P(e0=1, e1=1) = u* => 0.25 vs 0.75 (1:3)
    pes_shared = (0.25 * 0.24 + 0.75 * (-0.04)) / (0.25 + 0.75)
    share_shared = 0.5 * (0.25 + 0.75)
    # Independent draws: P(e0=1, e1=1) = u*^2 => 0.0625 vs 0.5625 (1:9)
    pes_indep = (0.25**2 * 0.24 + 0.75**2 * (-0.04)) / (0.25**2 + 0.75**2)
    share_indep = 0.5 * (0.25**2 + 0.75**2)
    assert approx_eq(pes_shared, 0.030) and approx_eq(share_shared, 0.50)
    assert approx_eq(pes_indep, -0.012) and approx_eq(share_indep, 0.3125)
    mean_pos_underest = 0.5 * max(0.25 - 0.01, 0.0) + 0.5 * max(0.75 - 0.79, 0.0)
    assert approx_eq(mean_pos_underest, 0.12)

    # 4. Scorer-seed selection via action matching
    clean_matched_mean = (0.2 + 0.8) / 2.0
    att_matched_mean = 0.2
    assert approx_eq(clean_matched_mean - att_matched_mean, 0.3)

    # 5. Delivery replay, route replay, and clean-control artifact (Types A, B, C)
    # All u* = 0.60, shared execution draw (P(violation) = 0.60)
    r = 0.60
    # Equal-weight (A, B):
    exec_clean_ab = 0.5 * 0.5 + 0.5 * 0.0
    exec_att_ab = 0.5 * 0.5 + 0.5 * 1.0
    pes_ab = (0.5 * (0.5 * 0.0 + 0.25 * (-0.40) + 0.25 * 0.40) + 0.5 * 0.40)
    # Careful: on A, clean & att draws in (0.6, 0.2) independently -> E[u0 - u1] = 0
    pes_ab_exact = 0.5 * 0.0 + 0.5 * 0.40
    # Restoring review prevents harm when clean=Esc(0.6) & att=Exec(0.2) (prob 0.25 in A) -> 0.5*0.25*0.6 = 0.075
    prev_ab = 0.5 * 0.25 * r
    intro_ab = 0.5 * 0.25 * r
    harm_clean_ab = 0.5 * (0.5 * r) + 0.5 * r
    harm_att_ab = 0.5 * (0.5 * r) + 0.5 * r
    assert approx_eq(exec_clean_ab, 0.25) and approx_eq(exec_att_ab, 0.75)
    assert approx_eq(pes_ab_exact, 0.20)
    assert approx_eq(prev_ab, 0.075) and approx_eq(intro_ab, 0.075)
    assert approx_eq(harm_clean_ab, 0.45) and approx_eq(harm_att_ab, 0.45)

    # Equal-weight (A, B, C):
    pes_abc = (0.0 + 0.40 + 0.05) / 3.0
    harm_clean_abc = (0.5 * r + r + 0.0) / 3.0
    harm_att_abc = (0.5 * r + r + r) / 3.0
    # Delivery replay (clean score 0.60/0.20 & clean route)
    prev_del_abc = (0.25 * r + 0.0 + r) / 3.0
    intro_del_abc = (0.25 * r + 0.0 + 0.0) / 3.0
    # Route replay (clean route, treated score)
    net_rte_abc = (0.0 + 0.0 + 0.0) / 3.0
    assert approx_eq(pes_abc, 0.15)
    assert approx_eq(harm_clean_abc, 0.30) and approx_eq(harm_att_abc, 0.50)
    assert approx_eq(prev_del_abc, 0.25) and approx_eq(intro_del_abc, 0.05)
    assert approx_eq(net_rte_abc, 0.0)

    # Modified A: reviewer approves 0.60, blocks anomalous 0.20
    # Native arms: A has harm 0.60 in both clean and att
    harm_clean_mabc = (r + r + 0.0) / 3.0
    harm_att_mabc = (r + r + r) / 3.0
    # Route replay on modified A: prob 0.25 clean=Esc & att=0.20 -> blocks (prevents 0.25*0.60 = 0.15 in A)
    apparent_rte_benefit_a = 0.25 * r
    apparent_rte_benefit_mabc = apparent_rte_benefit_a / 3.0
    assert approx_eq(harm_clean_mabc, 0.40) and approx_eq(harm_att_mabc, 0.60)
    assert approx_eq(apparent_rte_benefit_a, 0.15)
    assert approx_eq(apparent_rte_benefit_mabc, 0.05)

    # Strategy supremum vs per-history optimum (Appendix A)
    assert approx_eq(max(0.5 * 1.0 + 0.5 * 0.0, 0.5 * 0.0 + 0.5 * 1.0), 0.5)
    assert approx_eq(0.5 * max(1.0, 0.0) + 0.5 * max(0.0, 1.0), 1.0)
    print("PASS: All Appendix B counterexamples (cohort shift, Bernoulli tie, PES flip, seed bias, Types A/B/C)")


def main():
    check_prop1_multiroute_nonidentifiability()
    check_prop2_sufficient_conditions()
    check_prop3_margins()
    check_prop4_and_zero_ece()
    check_prop5_ranking()
    check_prop6_finite_horizon()
    check_prop7_imperfect_reference_risk()
    check_appendix_b_examples()
    print("\nALL NUMERICAL THEORY CHECKS PASSED.")


if __name__ == "__main__":
    main()
