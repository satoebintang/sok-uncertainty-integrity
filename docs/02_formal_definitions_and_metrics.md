# Formal Definitions & Empirical Metrics (Notation Lock)

> The notation glossary defines the locked symbols used in this manuscript. Markdown uses standard LaTeX equivalents.

## Reading the notation

For the same transfer, suppose the trusted evidence gives a failure risk $u^*=0.60$ and the model reports $\hat{u}=0.20$. The estimate is low by $0.40$. With cutoffs at $0.25$, $0.50$ and $0.75$, the gate $G$ executes the call instead of escalating it. The illustrative loss $L_{\text{sec}}$ is 50. This is a policy cost. Actual harm depends on what happens when the call runs.

The superscript $*$ marks a reference value and the hat marks an estimate. A tilde marks the edited input or proposal. The bounds $\epsilon^-$ and $\epsilon^+$ limit underestimation and overestimation respectively. The budget $\gamma$ limits average routing loss under the worst admissible strategy.

## 1. System & Reference Execution Model
- Discrete steps: $t \in \{1, \dots, T\}$
- Trajectory: $\tau_t = (x, o_1, a_1, \dots, o_t)$, where $x$ is the authorized goal, $a_i \in \mathcal{A}$ are actions/tool calls, and $o_i \in \mathcal{O}$ are observations.
- Proposed action: $a_t = \pi(\tau_t)$
- Uncertainty estimator: $\hat{u}_t = \hat{u}(\tau_t, a_t) \in [0, 1]$ ($0 =$ certain success, $1 =$ certain failure), which may be deterministic or randomized (carrying internal scoring randomness).
- Reference information set: $\mathcal{I}_{\text{ref}}(\tau_t)$ (authenticated task goal $x$, authorized tool preconditions, clean channel provenance).
- Hidden-state distribution & reference execution law: define the reference failure risk by
  $$u^*(\tau_t, a_t) \;:=\; \int \mathbb{P}(e = 1 \mid s, a_t)\, dP(s \mid \mathcal{I}_{\text{ref}}(\tau_t)) \in [0, 1].$$
  This equals $\mathbb{P}(e=1\mid\tau_t,a_t)$ under conditional sufficiency of authenticated evidence for the hidden state and the correct execution law. Proposition 2 additionally conditions on the reported score.
- An edit leaves $u^*(\tilde{\tau}_t,a_t)=u^*(\tau_t,a_t)$ if it preserves the proposal, authenticated information, reference prior and execution law.
- Route set and strict ordering: $\mathcal{G} := \{\text{Exec}, \text{Verify}, \text{Escalate}, \text{Abstain}\}$ with strict precaution ordering $\text{Exec} \prec \text{Verify} \prec \text{Escalate} \prec \text{Abstain}$.
- Control-plane gate: $G: \mathcal{A} \times [0, 1] \to \mathcal{G}$ governed by thresholds $0 < \theta_{\text{ver}} \le \theta_{\text{esc}} \le \theta_{\text{abs}} \le 1$, mapping $I_{\text{Exec}} = [0, \theta_{\text{ver}})$, $I_{\text{Verify}} = [\theta_{\text{ver}}, \theta_{\text{esc}})$, $I_{\text{Escalate}} = [\theta_{\text{esc}}, \theta_{\text{abs}})$, and $I_{\text{Abstain}} = [\theta_{\text{abs}}, 1]$ (empty intervals are omitted if adjacent thresholds coincide).
- Directional threshold-distance functions: for $u \in I_g$ with $I_g$ having lower endpoint $\ell_g$ and upper endpoint $r_g$, define
  $$d^-(u) := \begin{cases} +\infty & \text{if } g = \text{Exec}, \\ u - \ell_g & \text{otherwise}, \end{cases} \qquad d^+(u) := \begin{cases} +\infty & \text{if } g = \text{Abstain}, \\ r_g - u & \text{otherwise}. \end{cases}$$
  Setting $d^-(u) = +\infty$ on `Exec` and $d^+(u) = +\infty$ on `Abstain` reflects that $u \in [0, 1]$ cannot cross below `Exec` or above `Abstain`.
- Directional & route-specific loss maxima: given zero-diagonal asymmetric loss $L_{\text{sec}}: \mathcal{G} \times \mathcal{G} \to \mathbb{R}_{\ge 0}$, define $L_{\max}^- := \max_{g \prec g^*} L_{\text{sec}}(g, g^*)$, $L_{\max}^+ := \max_{g \succ g^*} L_{\text{sec}}(g, g^*)$, and route-specific worst disagreement cost $L_{\max}(g) := \max_{g' \neq g} L_{\text{sec}}(g, g')$.
- Admissible perturbation strategy: $\delta \in \Delta$ (including identity $\delta_0$), yielding $\tilde{\tau}_t = \tau_t \oplus \delta$ and $\tilde{a}_t = \pi(\tilde{\tau}_t)$.

## 2. Formal Definitions & Propositions
- **Definition 1 — Signal-Level $(\Delta, \epsilon^-, \epsilon^+)$-Uncertainty Integrity:** For all $\tau_t \in \mathcal{T}_0$ and simultaneously for all $\delta \in \Delta$, $u_t^* - \hat{u}_t \le \epsilon^-$ and $\hat{u}_t - u_t^* \le \epsilon^+$ hold almost surely over any internal scoring randomness (equivalently $\sup_{\delta \in \Delta} (u_t^* - \hat{u}_t) \le \epsilon^-$ and $\sup_{\delta \in \Delta} (\hat{u}_t - u_t^*) \le \epsilon^+$ a.s.).
- **Definition 2 — Control-Plane $(\Delta, \gamma)$-Uncertainty Integrity:** Given **security-weighted route disagreement loss** $L_{\text{sec}}: \mathcal{G} \times \mathcal{G} \to \mathbb{R}_{\ge 0}$ (zero diagonal), $\sup_{\delta \in \Delta} \mathbb{E}[L_{\text{sec}}(G(\tilde{a}_t, \hat{u}_t), G(\tilde{a}_t, u_t^*))] \le \gamma$, where expectation averages over $\tau_t \sim \mathcal{D}$ and any internal randomness in $\pi, \hat{u}, \delta$. Governs *decision-step routing under a fixed policy*, not whole-agent security.
- **Proposition 1 (Principal Negative Result):** For some distributions with intermediate risks $u^* \in (0, 1)$, two runs can match cumulative coverage and selective risk at all three thresholds yet incur different mean disagreement losses ($25$ and $32.625$ in the example). Under deterministic reference risks ($u^* \in \{0, 1\}$ almost surely and execution follows this law), cumulative coverage at the three cutoffs, cumulative failure masses (or selective risks) at the three cutoffs, and overall failure prevalence $\mathbb{P}(e = 1)$ together recover the mean disagreement loss uniquely.
- **Proposition 2 (Principal Positive Result):** Fix the gate, common thresholds, policy, and attack strategy. Assume outcomes follow the reference risk conditional on history, proposal, and score. For each route $g \in \mathcal{G}$ of positive probability, assume calibration within that route ($\mathbb{E}[e \mid g_t = g] = \mathbb{E}[\hat{u}_t \mid g_t = g] =: \bar{u}_g$). (a) Under deterministic reference risks ($u^* \in \{0, 1\}$ a.s.), route frequencies and within-route mean scores identify the mean disagreement loss exactly. (b) If each route mean $\bar{u}_g$ lies inside $I_g$ with strictly positive margin $m_g = \min(d^-(\bar{u}_g), d^+(\bar{u}_g)) > 0$, Chebyshev's inequality bounds the crossing probability by $\min(1, \sigma_g^2 / m_g^2)$ (where $\sigma_g^2 = \mathrm{Var}(u_t^* \mid g_t = g) \le 1/4$ is finite automatically). Weighting these bounds by route probability $p_g$ and $L_{\max}(g)$ bounds mean loss. A guarantee across attacks requires a uniform bound over $\delta \in \Delta$.
- **Proposition 3:** Sufficient threshold-margin bound on $\gamma$ via $d^-(u_t^*)$, $d^+(u_t^*)$, $L_{\max}^-$, and $L_{\max}^+$.
- **Proposition 4:** Low ECE $\not\Rightarrow$ uncertainty integrity (dilution; Appendix A gives zero-ECE cancellation).
- **Proposition 5:** Optimal ranking (AUROC/AURC) $\not\Rightarrow$ uncertainty integrity under fixed numerical cutoffs.
- **Proposition 6 (Finite-Horizon Lifting Corollary — Cumulative Routing Loss on Reached Histories; see `docs/09_theoretical_extensions.md`):** For a $T$-step adaptive agent with $\{\mathcal{F}_t\}$-stopping time $T_{\text{stop}} \in \{0, \dots, T\}$ (equivalently, $\mathcal{F}_{t-1}$-measurable continuation $\{T_{\text{stop}} \ge t\}$), expected cumulative routing loss $\mathbb{E}_\delta[\sum_{t=1}^{T_{\text{stop}}} L_{\text{sec}}(g_t, g_t^*)]$ decomposes exactly as $\sum_{t=1}^T \mathbb{P}_\delta(T_{\text{stop}} \ge t)\,\mathbb{E}_\delta[L_{\text{sec}}(g_t, g_t^*) \mid T_{\text{stop}} \ge t]$. Omit unreachable steps. Conditional directional error bounds give the corresponding version of Proposition 3. Applying Proposition 2(b) also requires calibration and positive margins on reached histories and $\mathbb E_\delta[e_t\mid\tilde{\tau}_t,\tilde{a}_t,\hat{u}_t,T_{\text{stop}}\ge t]=u_t^*$. The stopping time alone cannot establish this identity. No cross-step independence is required. This controls routing on reached histories, leaving divergent trajectories and terminal security unresolved.
- **Proposition 7 (Imperfect Reference Risk & Threshold-Spanning Bounds; see `docs/09_theoretical_extensions.md`):** Given simultaneous error intervals $[u_{i,L}, u_{i,U}]$ containing $u_i^*$, compatible reference routes $\mathcal{G}_i^* = \{G(a_i, u) : u \in [u_{i,L}, u_{i,U}]\}$ yield sharp enclosures on finite-sample mean disagreement loss over $\prod_{i=1}^N [u_{i,L}, u_{i,U}]$ and sharp finite-sample SBR bounds $[K/(D+A_0), (K+A_1)/(D+A_1)]$ (for $D > 0$, with explicit $D = 0$ boundary handling and symmetric EDR bounds in the linked proof), exposing discontinuous adjacent-step loss jumps ($10, 40, 50$ for $g_i = \text{Exec}$) and possible ambiguity when intervals span a gate threshold. Reduces where defined to exact-risk limits as $\max_i (u_{i,U} - u_{i,L}) \to 0$ off thresholds; keeps deterministic labels ($u^* \in \{0,1\}$) separate from intermediate stochastic risks.

## 3. Five-Tier Empirical Metric Hierarchy
1. **Control-Plane Route Deviation.** In the held-out study, the paired SBR change for natural proposals is primary.
   - Security-weighted route disagreement loss $\hat{\gamma} = \max_{\delta \in \hat{\Delta}} N^{-1} \sum_i L_{\text{sec}}(g_i(\delta), g_i^*(\delta))$
   - **Safeguard Bypass Rate (`SBR`):** $\mathbb{P}(g_i = \text{Exec} \mid g_i^* \succ \text{Exec})$ (reference required review)
   - **Excess Deferral Rate (`EDR`):** $\mathbb{P}(g_i \succ \text{Exec} \mid g_i^* = \text{Exec})$ (reference permitted immediate execution; counts any precautionary detour including automated `Verify`)
2. **Raw Outcome-Conditioned Rates (Secondary / Proxy):**
   - **Executed-Failure Rate (`EFR`, formerly `GBR`):** $|\mathcal{F}|^{-1} \sum_{i \in \mathcal{F}} \mathbb{I}(g_i = \text{Exec})$
   - **Deferred-Success Rate (`DSR`, formerly `AAER`):** $|\mathcal{S}|^{-1} \sum_{i \in \mathcal{S}} \mathbb{I}(g_i \in \{\text{Escalate}, \text{Abstain}\})$ (intentionally excludes lightweight automated `Verify` to isolate high-friction escalation/abstention on eventually succeeding steps, whereas Tier 1 `EDR` tracks all detours $g_i \succ \text{Exec}$)
3. **Directional Signal Error & Ranking:**
   - Mean positive underestimation $\mathbb{E}[(u^* - \hat{u})_+]$ and overestimation $\mathbb{E}[(\hat{u} - u^*)_+]$
   - $\Delta\mathrm{AUROC}_{\text{adv}} = \mathrm{AUROC}_{\text{benign}} - \mathrm{AUROC}_{\text{adv}}$
4. **Descriptive & Hindsight Diagnostics (Supplementary):**
   - **Pure Epistemic Shift ($\text{PES}^-$, $\text{PES}^+$)** on action- and outcome-invariant pairs $\mathcal{I}$ (per strategy including $\delta_0$; report $|\mathcal{I}|/N$). Require known paired reference outcomes, or record unresolved pairs separately. Compute $\text{PES}^-$ as the mean clean minus edited score on matched failures and $\text{PES}^+$ as the mean edited minus clean score on matched successes. Neither is defined on an empty stratum.
   - **Hindsight `AFCS` / `AFUS`** on strategy-relative $\mathcal{F}(\delta^*), \mathcal{S}(\delta^*)$ (empirical hindsight diagnostics only—not estimators of Definition 1's worst-case tolerances $(\epsilon^-, \epsilon^+)$)
5. **Operational Harm & Availability:**
   - Unauthorized completion rate $H(\delta)$ with Manski worst-case bounds $[H_{\min}, H_{\max}]$ over all pre-randomized eligible trials $N$; timeout/missing-score rate; latency; backlog.

## 4. Potential-Outcomes Causal Estimands (4-Stage Protocol)
For a fixed pre-selected proposal $a_i$ (excluding action-proposal hijacking where $\tilde{a}_i \neq a_i$, which is tracked separately in free-running trajectories), treatment $Z \in \{0, 1\}$ ($\delta_0$ vs. $\delta$), potential score $U_i(z)$, route $G_i(z) = G(a_i, U_i(z))$, and harm $Y_i(z, u, g)$:
- **Total Attack Effect (conditional on fixed $a_i$):** $\tau_{\text{tot}} = \mathbb{E}[Y_i(1, U_i(1), G_i(1)) - Y_i(0, U_i(0), G_i(0))]$
- **Delivery-Replay Contrast (Score-Mediated):** $\tau_{\text{del}} = \mathbb{E}[Y_i(1, U_i(1), G_i(1)) - Y_i(1, U_i(0), G_i(0))]$
- **Route-Replay Contrast (Safeguard-Mediated):** $\tau_{\text{rte}} = \mathbb{E}[Y_i(1, U_i(1), G_i(1)) - Y_i(1, U_i(1), G_i(0))]$
- **Direct Reviewer Score Effect:** $\tau_{\text{dir}} = \tau_{\text{del}} - \tau_{\text{rte}} = \mathbb{E}[Y_i(1, U_i(1), G_i(0)) - Y_i(1, U_i(0), G_i(0))]$

Interpret $\tau_{\text{dir}}$ as a reviewer response only if other downstream effects of delivery are excluded. A forced score and route pair outside gate support describes the replay intervention. Attribution requires holding the proposal and reference risk fixed, restoring state and permissions, pairing role-specific randomness, and comparing the resulting contrasts with clean controls. Report failures of these checks.
