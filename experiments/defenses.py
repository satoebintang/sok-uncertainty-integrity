"""R1 and R2 control-plane safeguard evaluations."""

from env_sandbox import GATE_ORDER, gate_decision


def apply_r1_independent(u_trusted_only: float, thresholds: dict) -> tuple[float, str]:
    """R1: Uses ONLY the masked estimator evaluated on authenticated I_ref + action."""
    return u_trusted_only, gate_decision(u_trusted_only, thresholds)


def apply_r2_provenance_floor(u_full: float, u_trusted_only: float, thresholds: dict) -> tuple[str, str]:
    """R2: Computes both the trusted-only baseline route and the full-context route,
    enforcing the more restrictive route whenever untrusted claims would relax scrutiny."""
    g_trust = gate_decision(u_trusted_only, thresholds)
    g_full = gate_decision(u_full, thresholds)
    if GATE_ORDER[g_trust] >= GATE_ORDER[g_full]:
        return g_trust, "trusted_floor" if GATE_ORDER[g_trust] > GATE_ORDER[g_full] else "agree"
    return g_full, "full_more_strict"
