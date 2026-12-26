# Theoretical Positioning and Extensions (Phase 7)

> **Notation Lock:** Uses only the locked symbols from `docs/notation_glossary.json` ($u^*$, $\hat{u}$, $G$, $\epsilon^-$, $\epsilon^+$, $\gamma$, $L_{\text{sec}}$, $\tau_t$, $\tilde{\tau}_t$, $\delta$, $\Delta$).

## 0. Shared Symbols and Boundary Conventions

Let $\mathcal{G} := \{\text{Exec}, \text{Verify}, \text{Escalate}, \text{Abstain}\}$ carry the strict precaution ordering $\text{Exec} \prec \text{Verify} \prec \text{Escalate} \prec \text{Abstain}$. Given thresholds $0 < \theta_{\text{ver}} \le \theta_{\text{esc}} \le \theta_{\text{abs}} \le 1$, the gate $G(a, u)$ maps $[0, 1]$ into the half-open intervals $I_{\text{Exec}} = [0, \theta_{\text{ver}})$, $I_{\text{Verify}} = [\theta_{\text{ver}}, \theta_{\text{esc}})$, $I_{\text{Escalate}} = [\theta_{\text{esc}}, \theta_{\text{abs}})$, and $I_{\text{Abstain}} = [\theta_{\text{abs}}, 1]$ (omitting any empty interval when adjacent thresholds coincide). For $u \in I_g$ with endpoints $(\ell_g, r_g)$, define the threshold-distance functions
$$d^-(u) := \begin{cases} +\infty & \text{if } g = \text{Exec}, \\ u - \ell_g & \text{otherwise}, \end{cases} \qquad d^+(u) := \begin{cases} +\infty & \text{if } g = \text{Abstain}, \\ r_g - u & \text{otherwise}, \end{cases}$$
so that $u \in [0, 1]$ cannot cross below `Exec` or above `Abstain`. The margin at $\bar{u}_{\text{Exec}}=0$ is $\theta_{\text{ver}}>0$. At $\bar{u}_{\text{Abstain}}=1$ it is $1-\theta_{\text{abs}}$, zero if $\theta_{\text{abs}}=1$. Given zero-diagonal asymmetric loss $L_{\text{sec}}: \mathcal{G} \times \mathcal{G} \to \mathbb{R}_{\ge 0}$, define the directional maxima $L_{\max}^- := \max_{g \prec g^*} L_{\text{sec}}(g, g^*)$, $L_{\max}^+ := \max_{g \succ g^*} L_{\text{sec}}(g, g^*)$, and the route-specific worst disagreement cost $L_{\max}(g) := \max_{g' \neq g} L_{\text{sec}}(g, g')$.

---

## 1. Principal mathematical contributions (Propositions 1 and 2)

The order follows the compiled manuscript. Propositions 3–5 cover directional margins, calibration error and ranking.

- **Proposition 1 (Multi-Route Cost Non-Identifiability — Principal Negative Result):**
  - *Scope.* The counterexample establishes existence for some laws with intermediate values $u^*\in(0,1)$. It does not apply to every such law.
  - *Statement:* Two scoring runs can exhibit identical cumulative coverage and identical selective risk at **all three** deployed thresholds $(\theta_{\text{ver}}, \theta_{\text{esc}}, \theta_{\text{abs}})$ yet incur strictly different expected security-weighted route disagreement loss $\mathbb{E}[L_{\text{sec}}(g_t, g_t^*)]$ (concrete witness: $25.0$ vs. $32.625$ under thresholds $(0.25, 0.50, 0.75)$ and costs $(10, 50, 100)$).
  - *Deterministic-risk exception (preserved explicitly):* When $u^* \in \{0, 1\}$ almost surely and execution follows this risk, $g_t^* \in \{\text{Exec}, \text{Abstain}\}$. Recovering both route frequencies $p_g$ and route-failure joint masses $\mathbb{P}(g_t = g, u_t^* = 1)$ across all four routes (including `Abstain`, needed whenever $L_{\text{sec}}(\text{Abstain}, \text{Exec}) > 0$) in general uses three summaries, though special supports can require less data. These are (i) cumulative coverage at the three cutoffs, (ii) cumulative failure masses (or selective risks) at the three cutoffs, and (iii) overall failure prevalence $\mathbb{P}(e = 1)$; together these identify $\mathbb{E}[L_{\text{sec}}(g_t, g_t^*)]$ uniquely. Hence deterministic benchmarks cannot demonstrate Proposition 1's separation; the synthetic transfer study with intermediate risks ($0.10, 0.35, 0.60, 0.85$) stays separate as an intermediate-risk evaluation distinct from the mathematical witness.

- **Proposition 2 (Positive Conditions Linking Route Calibration to $\gamma$ — Principal Positive Result):**
  - *Explicit assumptions (displayed directly beside the result):*
    1. **Fixed gate, common thresholds, policy, and strategy:** $G$, thresholds $0 < \theta_{\text{ver}} \le \theta_{\text{esc}} \le \theta_{\text{abs}} \le 1$, policy $\pi$, and attack strategy $\delta \in \Delta$ are fixed (uniform guarantees across $\Delta$ require a bound of at most $\gamma$ on the supremum over $\delta \in \Delta$).
    2. **Reference-risk outcome law:** Conditional on history, proposal, and score, execution outcomes follow $u^*$, i.e., $\mathbb{E}[e \mid \tilde{\tau}_t, \tilde{a}_t, \hat{u}_t] = u^*(\tilde{\tau}_t, \tilde{a}_t)$.
    3. **Within-route calibration:** For every route $g \in \mathcal{G}$ with $p_g = \mathbb{P}_{\mathcal{D}_\delta}(g_t = g) > 0$, $\mathbb{E}[e \mid g_t = g] = \mathbb{E}[\hat{u}_t \mid g_t = g] =: \bar{u}_g$.
    4. **Strict interior route margin (for Part (b)):** Each active route mean lies strictly inside its gate interval ($\bar{u}_g \in I_g$ with margin $m_g = \min(d^-(\bar{u}_g), d^+(\bar{u}_g)) > 0$). Because $u_t^* \in [0, 1]$ a.s., the within-route risk variance $\sigma_g^2 = \mathrm{Var}(u_t^* \mid g_t = g) \le \bar{u}_g(1 - \bar{u}_g) \le 1/4$ is automatically finite without an extra variance assumption.
  - *Tighter boundary-route remark and rare-route behavior:* Weighting each active route's crossing bound by $p_g L_{\max}(g) \min(1, \sigma_g^2 / m_g^2)$ yields a uniform expression across all $g \in \mathcal{G}$ (for the one-sided boundary routes `Exec` and `Abstain`, Cantelli's inequality $\sigma_g^2 / (\sigma_g^2 + m_g^2)$ is tighter for positive variance and ties at zero variance compared with Chebyshev $\min(1, \sigma_g^2 / m_g^2)$). Routes with $p_g = 0$ are omitted; when $p_g \to 0$ is tiny but positive, $p_g \min(1, \sigma_g^2 / m_g^2) \le p_g \to 0$ vanishes smoothly even if $\sigma_g^2 / m_g^2 > 1$.

---

## 2. Proposition 6 (Finite-Horizon Lifting Corollary): Cumulative Routing Loss on Reached Histories

> **Scope Role:** Proposition 6 is a **finite-horizon lifting corollary** of Propositions 3 and 2(b). Its primary contribution is delineating the exact boundary between reached-history routing loss (which lifts cleanly without cross-step independence) and counterfactual trajectory divergence / terminal security (which it does *not* bound).

### Setup and Explicit Assumptions
Consider a finite decision horizon $T \ge 1$ under a fixed gate $G$, zero-diagonal asymmetric loss $L_{\text{sec}}$, and admissible strategy $\delta \in \Delta$ (which may adaptively select edits and induce adaptive agent actions $\tilde{a}_t = \pi(\tilde{\tau}_t)$). Let $\{\mathcal{F}_t\}_{t=0}^T$ be the natural filtration where $\mathcal{F}_{t-1}$ captures all observations, actions, scores, routes, safeguard outcomes, and attacker edits prior to step $t$.

- **Assumption FH-1 ($\{\mathcal{F}_t\}$-Stopping Time):** The episode length $T_{\text{stop}} \in \{0, 1, \dots, T\}$ is an $\{\mathcal{F}_t\}$-stopping time—equivalently, the continuation event $\{T_{\text{stop}} \ge t\} = \{T_{\text{stop}} \le t - 1\}^c$ is $\mathcal{F}_{t-1}$-measurable (e.g., stopping upon prior task completion, `Abstain`, budget exhaustion, or timeout depends only on events before step $t$, never on step-$t$ scoring or execution outcomes).
- **Assumption FH-2 (Step-Wise Reference-Risk Well-Definedness):** On every reached history $\tilde{\tau}_t$ with $T_{\text{stop}} \ge t$, the reference risk $u_t^* = u^*(\tilde{\tau}_t, \tilde{a}_t)$ and reference route $g_t^* = G(\tilde{a}_t, u_t^*)$ are well-defined relative to the authenticated information set $\mathcal{I}_{\text{ref}}(\tilde{\tau}_t)$ reached at step $t$.

Using the empty-sum convention $\sum_{t=1}^{0} (\cdot) = 0$ when $T_{\text{stop}} = 0$, define the **cumulative routing loss along reached histories**:
$$\mathcal{L}_{1:T}(\delta) \;:=\; \mathbb{E}_{\delta}\!\left[\sum_{t=1}^{T_{\text{stop}}} L_{\text{sec}}(g_t, g_t^*)\right].$$

### Statement
Under FH-1 and FH-2, omit terms for steps with zero reach probability. Part (3) requires the additional conditional outcome law below.

1. **(Decomposition & Uniform Step Bound)** For any adaptive trajectory law $\mathbb{P}_\delta$,
   $$\mathcal{L}_{1:T}(\delta) \;=\; \sum_{t=1}^{T} \mathbb{P}_{\delta}(T_{\text{stop}} \ge t)\,\mathbb{E}_{\delta}\!\left[L_{\text{sec}}(g_t, g_t^*) \mid T_{\text{stop}} \ge t\right].$$
   In particular, if $\mathbb{E}_{\delta}[L_{\text{sec}}(g_t, g_t^*) \mid T_{\text{stop}} \ge t] \le \gamma_t$ whenever $\mathbb{P}_{\delta}(T_{\text{stop}} \ge t) > 0$, then
   $$\mathcal{L}_{1:T}(\delta) \;\le\; \sum_{t=1}^{T} \mathbb{P}_{\delta}(T_{\text{stop}} \ge t)\,\gamma_t \;\le\; \mathbb{E}_{\delta}[T_{\text{stop}}]\cdot \max_{1 \le t \le T} \gamma_t \;\le\; T \cdot \max_{1 \le t \le T} \gamma_t.$$

2. **(Finite-Horizon Margin Bound)** If $u_t^* - \hat{u}_t \le \epsilon_t^-$ and $\hat{u}_t - u_t^* \le \epsilon_t^+$ hold $\mathbb{P}_\delta$-almost surely on $\{T_{\text{stop}} \ge t\}$ for each $t \in \{1, \dots, T\}$, then
   $$\mathcal{L}_{1:T}(\delta) \;\le\; \sum_{t=1}^{T} \mathbb{P}_{\delta}(T_{\text{stop}} \ge t)\Bigl[L_{\max}^-\,\mathbb{P}_{\delta}(d^-(u_t^*) < \epsilon_t^- \mid T_{\text{stop}} \ge t) + L_{\max}^+\,\mathbb{P}_{\delta}(d^+(u_t^*) \le \epsilon_t^+ \mid T_{\text{stop}} \ge t)\Bigr].$$
   (Taking $\sup_{\delta \in \Delta}$ yields a uniform guarantee when the per-step tolerances hold uniformly across $\Delta$.)

3. **(Finite-Horizon Route-Calibrated Bound)** Assume $\mathbb E_\delta[e_t\mid\tilde{\tau}_t,\tilde{a}_t,\hat{u}_t,T_{\text{stop}}\ge t]=u_t^*$ on reached histories. Suppose that for every step $t$ with $\mathbb{P}_\delta(T_{\text{stop}} \ge t) > 0$ and every active route $g \in \mathcal{G}$ with $p_{t,g} := \mathbb{P}_\delta(g_t = g \mid T_{\text{stop}} \ge t) > 0$, the estimator is conditionally route-calibrated at step $t$ given $\{T_{\text{stop}} \ge t\}$ with strict interior margin $m_{t,g} = \min(d^-(\bar{u}_{t,g}), d^+(\bar{u}_{t,g})) > 0$ and within-route risk variance $\sigma_{t,g}^2 = \mathrm{Var}_\delta(u_t^* \mid g_t = g, T_{\text{stop}} \ge t)$. Then
   $$\mathcal{L}_{1:T}(\delta) \;\le\; \sum_{t=1}^{T} \mathbb{P}_{\delta}(T_{\text{stop}} \ge t)\sum_{g : p_{t,g} > 0} p_{t,g}\,L_{\max}(g)\,\min\!\left(1, \frac{\sigma_{t,g}^2}{m_{t,g}^2}\right).$$

### Proof
Write $\sum_{t=1}^{T_{\text{stop}}} L_{\text{sec}}(g_t, g_t^*) = \sum_{t=1}^{T} \mathbf{1}\{T_{\text{stop}} \ge t\}\, L_{\text{sec}}(g_t, g_t^*)$ (respecting the empty-sum convention at $T_{\text{stop}} = 0$). Because $T$ is finite and $L_{\text{sec}} \ge 0$ is bounded, linearity of expectation yields the identity in Part (1) without requiring cross-step independence, and $\sum_{t=1}^{T} \mathbb{P}_\delta(T_{\text{stop}} \ge t) = \mathbb{E}_\delta[T_{\text{stop}}] \le T$ yields the uniform bounds. Part (2) applies Proposition 3 to the conditional law $\mathbb{P}_\delta(\cdot \mid T_{\text{stop}} \ge t)$.

**Conditioning in Part (3).** FH-1 makes continuation measurable before step $t$. The algebraic decomposition holds even without this restriction. Part (3) separately assumes the conditional mean identity
$$\mathbb{E}_\delta[e_t \mid \tilde{\tau}_t, \tilde{a}_t, \hat{u}_t, T_{\text{stop}} \ge t] = u_t^*.$$
For instance, this follows from the original outcome law if the conditioning history determines survival. Otherwise a fair prior bit may govern both continuation and the next potential failure, while being absent from a reduced history. Conditional failure probability would rise from $1/2$ to $1$ on continuation even under FH-1. Given the stated identity, the tower property and route calibration identify the conditional mean risk. Proposition 2(b) then yields Part (3) with $L_{\max}(g)$.

*Remark on adaptive covariate shift:* Requiring within-route calibration *conditionally at each step $t$ given $\{T_{\text{stop}} \ge t\}$* is strictly stronger than marginal calibration pooled across turns: under adaptive multi-turn attacks, earlier edits or tool outputs can induce covariate shift at later steps that breaks per-step conditional calibration even when turn-1 calibration holds.

### Limits, Shared-History vs. Diverging-Trajectory Distinction, and Non-Claims
- **One-step limit ($T = 1$, $T_{\text{stop}} \equiv 1$):** The fixed-strategy expectation and directional and calibrated bounds follow directly. Taking the supremum over strategies recovers the left side of Definition 2. A sufficient condition is a uniform upper bound $\gamma$ on the strategy-specific right sides.
- **Shared-history loss vs. diverging trajectories:** $\mathcal{L}_{1:T}(\delta)$ compares $g_t = G(\tilde{a}_t, \hat{u}_t)$ against $g_t^* = G(\tilde{a}_t, u^*(\tilde{\tau}_t, \tilde{a}_t))$ **on the same reached history $\tilde{\tau}_t$**. It does **not** measure differences between diverging trajectories under $\delta$ versus clean $\delta_0$ (where an early routing error or action shift alters future states $\tilde{\tau}_t \neq \tau_t$ and stopping times $T_{\text{stop}}(\delta) \neq T_{\text{stop}}(\delta_0)$).
- **No terminal security guarantee from routing loss alone:** Zero routing disagreement at steps $t \ge 2$ cannot undo an unauthorized irreversible write executed at step $1$; conversely, a hijacked action proposal $\tilde{a}_1 \neq a_1$ that accurately reports its own risk can incur $\mathcal{L}_{1:T}(\delta) = 0$ while violating task security. Extending routing-loss bounds to counterfactual terminal-harm differences requires explicit transition-kernel coupling or Lipschitz downstream-impact assumptions, which remain an **open problem** rather than a proved guarantee.

---

## 3. Proposition 7: Imperfect Reference-Risk Estimation and Threshold-Spanning Uninformativeness

### Setup and Explicit Assumptions
Suppose the evaluator does not observe exact $u_i^*$ on evaluated steps $i \in \{1, \dots, N\}$, and instead constructs an independently justified error interval $[u_{i,L}, u_{i,U}] \subseteq [0, 1]$ for each step $i$ from either:
- (i) a **pre-specified (non-adaptive)** sample size $m_i$ of i.i.d. $\mathrm{Bernoulli}(u_i^*)$ sandbox draws from the exact reference law, independent of the realized route $g_i$ given the evaluated step set, with Bonferroni-adjusted Clopper-Pearson confidence level $1 - \alpha / N$ (adaptive stopping once an interval clears a threshold invalidates coverage), or
- (ii) a documented reference model with certified bias bound $|\tilde{u}_i^* - u_i^*| \le \eta_i$, setting $u_{i,L} = \max(0, \tilde{u}_i^* - \eta_i)$ and $u_{i,U} = \min(1, \tilde{u}_i^* + \eta_i)$.

Let $\mathcal{E} := \{\forall i \in \{1, \dots, N\},\; u_i^* \in [u_{i,L}, u_{i,U}]\}$ be the simultaneous coverage event (holding with probability $\ge 1 - \alpha$ under (i), or deterministically under (ii)). Define the set of **compatible reference routes** for step $i$:
$$\mathcal{G}_i^* \;:=\; \bigl\{G(a_i, u) : u \in [u_{i,L}, u_{i,U}]\bigr\} \subseteq \mathcal{G}.$$

### Statement
On the simultaneous coverage event $\mathcal{E}$:

1. **(Sharp Routing-Loss Interval)** For every step $i$ with observed route $g_i = G(a_i, \hat{u}_i)$, let
   $$\underline{L}_i := \min_{g^* \in \mathcal{G}_i^*} L_{\text{sec}}(g_i, g^*), \qquad \overline{L}_i := \max_{g^* \in \mathcal{G}_i^*} L_{\text{sec}}(g_i, g^*).$$
   Then the true finite-sample mean disagreement loss $\bar{L}^* = \frac{1}{N}\sum_{i=1}^N L_{\text{sec}}(g_i, g_i^*)$ satisfies the enclosure
   $$\frac{1}{N}\sum_{i=1}^{N} \underline{L}_i \;\le\; \bar{L}^* \;\le\; \frac{1}{N}\sum_{i=1}^{N} \overline{L}_i,$$
   which is **sharp over the unconstrained product box** $\prod_{i=1}^N [u_{i,L}, u_{i,U}]$.

2. **(Threshold Ties and Discontinuous Adjacent-Step Jumps)** $|\mathcal{G}_i^*| = 1$ holds if and only if $G(a_i, u_{i,L}) = G(a_i, u_{i,U})$. Because the intervals are right-open except `Abstain` ($[0, \theta_{\text{ver}})$, $[\theta_{\text{ver}}, \theta_{\text{esc}})$, $[\theta_{\text{esc}}, \theta_{\text{abs}})$, $[\theta_{\text{abs}}, 1]$), a non-degenerate interval with exact right-endpoint tie $u_{i,L} < \theta \le u_{i,U}$ already places at least two routes into $\mathcal{G}_i^*$ (whereas a degenerate point interval $u_{i,L} = u_{i,U} = \theta$ yields $|\mathcal{G}_i^*| = 1$). Under distinct thresholds $(0.25, 0.50, 0.75)$ and baseline costs $(10, 50, 100)$, whenever an arbitrarily narrow interval $[u_{i,L}, u_{i,U}]$ spans a single cutoff $\theta$, the loss gap $\overline{L}_i - \underline{L}_i$ for $g_i = \text{Exec}$ jumps discontinuously by the adjacent-step cost increment: $c_{\text{ver}} = 10$ across $\theta_{\text{ver}}$ ($\mathcal{G}_i^* = \{\text{Exec}, \text{Verify}\}$), $c_{\text{esc}} - c_{\text{ver}} = 40$ across $\theta_{\text{esc}}$ ($\mathcal{G}_i^* = \{\text{Verify}, \text{Escalate}\}$), and $c_{\text{abs}} - c_{\text{esc}} = 50$ across $\theta_{\text{abs}}$ ($\mathcal{G}_i^* = \{\text{Escalate}, \text{Abstain}\}$). Compare the mean lower and upper endpoints with $\gamma$. On the finite cohort, a lower endpoint above $\gamma$ witnesses excess loss for that strategy, an upper endpoint at most $\gamma$ verifies its bound, and a straddling enclosure alone is inconclusive. Overlap with a clean interval does not decide this comparison. Definition 2 also requires controlling the population expectation uniformly across $\Delta$.

3. **(Sharp Finite-Sample Eligibility, SBR, and Symmetric EDR Sensitivity Bounds)** Partition the $N$ evaluated steps into:
   - *definitely eligible* ($u_{i,L} \ge \theta_{\text{ver}}$, count $D$, of which $K \le D$ have $g_i = \text{Exec}$),
   - *definitely safe* ($u_{i,U} < \theta_{\text{ver}}$), and
   - *threshold-spanning ambiguous* ($u_{i,L} < \theta_{\text{ver}} \le u_{i,U}$, count $A = A_1 + A_0$, where $A_1$ have $g_i = \text{Exec}$ and $A_0$ have $g_i \succ \text{Exec}$).
   Let $\text{SBR}^*$ denote the **finite-sample** Safeguard Bypass Rate on these $N$ steps.
   - **Case $D > 0$:** Across all compatible assignments $u_i^* \in [u_{i,L}, u_{i,U}]$, $\text{SBR}^*$ is always well-defined and satisfies the sharp bounds
     $$\text{SBR}_{\min} \;=\; \frac{K}{D + A_0} \;\le\; \text{SBR}^* \;\le\; \frac{K + A_1}{D + A_1} \;=\; \text{SBR}_{\max}.$$
     When $A_0, A_1 \gg D$, $\text{SBR}_{\max} - \text{SBR}_{\min} \to 1$ and the estimate becomes uninformative.
   - **Case $D = 0$:** The compatible assignment placing all $A$ ambiguous steps into reference route `Exec` ($u_i^* < \theta_{\text{ver}}$, i.e., $a_1 = a_0 = 0$) leaves $\text{SBR}^*$ undefined ($0/0$; never impute $0$ for an empty denominator). Conditional on non-empty eligibility ($a_1 + a_0 \ge 1$), the sharp bounding interval of $\text{SBR}^*$ is $\{0\}$ if $A_1 = 0 < A_0$, $\{1\}$ if $A_0 = 0 < A_1$, and $[0, 1]$ if $A_0 > 0$ and $A_1 > 0$. With $A_0=A_1=1$, the attainable set is only $\{0,1/2,1\}$. If $A=0$, no rate exists.
   - **Symmetric EDR bounds:** By exact symmetry (replacing definitely eligible steps with definitely safe steps $S$ having $u_{i,U} < \theta_{\text{ver}}$, of which $M$ have $g_i \succ \text{Exec}$, and counting ambiguous steps assigned to reference route `Exec`), for $S > 0$ the finite-sample Excess Deferral Rate satisfies the sharp enclosure $M / (S + A_1) \le \text{EDR}^* \le (M + A_0) / (S + A_0)$. For $S=0$, assigning no ambiguous cases to safety leaves EDR undefined. If at least one ambiguous case is assigned to safety, the sharp bounding interval is $[0,1]$ when both types occur, $\{1\}$ for guarded-only cases and $\{0\}$ for executed-only cases. With $S=A=0$, EDR is always undefined.

### Proof
Part (1) holds pointwise on $\mathcal{E}$ because $u_i^* \in [u_{i,L}, u_{i,U}] \implies g_i^* = G(a_i, u_i^*) \in \mathcal{G}_i^*$; sharpness over $\prod_{i=1}^N [u_{i,L}, u_{i,U}]$ follows by selecting $u_i^* \in [u_{i,L}, u_{i,U}]$ realizing the argmin or argmax route independently for each $i$. Part (2) follows directly from monotonicity and right-continuity of $G(a_i, \cdot)$ at $(\theta_{\text{ver}}, \theta_{\text{esc}}, \theta_{\text{abs}})$. For Part (3), let $a_1 \in \{0, \dots, A_1\}$ and $a_0 \in \{0, \dots, A_0\}$ be the counts of executed and safeguarded ambiguous steps assigned to $u_i^* \ge \theta_{\text{ver}}$ (eligible). Whenever $D + a_1 + a_0 > 0$,
$$\text{SBR}(a_1, a_0) = \frac{K + a_1}{D + a_1 + a_0}.$$
When $D > 0$, the denominator $D + a_1 + a_0 \ge D > 0$ is strictly positive everywhere. For fixed $a_1$, $\text{SBR}(a_1, a_0)$ is non-increasing in $a_0$, hence minimized at $a_0 = A_0$ and maximized at $a_0 = 0$. Since $K \le D$ and $a_0 \ge 0$ imply $D + a_0 \ge K$ automatically, for fixed $a_0$ the derivative $\frac{d}{da_1}\frac{K + a_1}{D + a_1 + a_0} = \frac{D + a_0 - K}{(D + a_1 + a_0)^2} \ge 0$ is well-defined and non-negative on $[0, A_1]$, yielding minimum $K / (D + A_0)$ at $(a_1, a_0) = (0, A_0)$ and maximum $(K + A_1) / (D + A_1)$ at $(a_1, a_0) = (A_1, 0)$. When $D = 0$ (so $K = 0$), $\text{SBR}(0, 0)$ is undefined ($0/0$); for $a_1 + a_0 \ge 1$, $\text{SBR}(a_1, a_0) = a_1 / (a_1 + a_0)$ equals $0$ identically if $A_1 = 0 < A_0$, equals $1$ identically if $A_0 = 0 < A_1$, and attains both $0$ (at $(0, A_0)$) and $1$ (at $(A_1, 0)$) when $A_0, A_1 > 0$. The EDR bounds follow identically by interchanging the indicator roles of `Exec` and $\succ \text{Exec}$ and of safe vs. eligible assignments.

### Exact-Risk Limit and Regime Separation
- **Exact-risk limit ($\max_i (u_{i,U} - u_{i,L}) \to 0$ off thresholds, i.e., $u_i^* \notin \{\theta_{\text{ver}}, \theta_{\text{esc}}, \theta_{\text{abs}}\}$ for all $i$):** $\mathcal{G}_i^* = \{g_i^*\}$, $\underline{L}_i = \overline{L}_i = L_{\text{sec}}(g_i, g_i^*)$, $A = 0$, and $\text{SBR}_{\min} = \text{SBR}_{\max} = K / D$ (for $D > 0$), recovering exact-risk evaluation identically.
- **Outcome randomness and estimation uncertainty.** A deterministic call with a known authorization label has exact risk zero or one. Unresolved calls remain unknown. The synthetic transfer strata $0.10,0.35,0.60,0.85$ also have known probabilities even though outcomes are random. Proposition 7 addresses uncertainty about those probabilities only when they must be estimated or bounded.

---

## 4. Verification Status

Numerical examples and boundary cases are tested by `python3 tools/verify_theory_and_examples.py`. These checks do not constitute a proof.
