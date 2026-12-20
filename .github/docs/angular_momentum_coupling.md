# Nuclear Physics Angular Momentum Coupling Guide

This document provides the theoretical background and practical usage guide for the `angular_momentum_coupling.py` utility. This tool calculates allowed final nuclear states based on quantum mechanical selection rules.

## 1. Theoretical Basis

The code implements the **Channel Spin Coupling Scheme**, which is a standard method for determining angular momentum conservation in nuclear reactions.

### Notation

| Symbol | Meaning |
| :--- | :--- |
| $J_{target}$ | Spin of target nucleus (Python target input) |
| $\pi_{target}$ | Parity of target nucleus (Python target input) |
| $s_{particle}$ | Spin of transferred particle (Python particle input) |
| $\pi_{particle}$ | Parity of transferred particle (Python particle input) |
| $T_{particle}$ | Isospin of transferred particle |
| $\ell$ | Relative orbital angular momentum between the target and the particle |
| $S$ | Channel Spin = $J_{target} + s_{particle}$ |
| $J_{final}$ | Spin of the populated final nuclear state |
| $\pi_{final}$ | Parity of the populated final nuclear state |

**Notation discipline:** Use lowercase $s_{particle}$ for the intrinsic spin of the transferred object (single nucleon, nucleon pair, or cluster). Uppercase $S$ is reserved for the channel spin formed by coupling $J_{target}$ with $s_{particle}$. Do not use $S$ to describe the transferred object itself.

### Conservation Laws

In any nuclear reaction $\text{Target} + \text{Transferred Particle} \to \text{Final State}$, the following quantities are conserved:

1. **Total Angular Momentum** ($\vec{J}$):

   $$
   \vec{J}_{final} = \vec{J}_{target} + \vec{s}_{particle} + \vec{\ell}
   $$

2. **Parity** ($\pi$):

   $$
   \pi_{final} = \pi_{target} \times \pi_{particle} \times (-1)^{\ell}
   $$

### Coupling Scheme Used in Code

The code performs the vector addition in two steps (Channel Spin representation):

1. **Calculate Channel Spin** ($\vec{S}$): Couples the target spin and particle spin.

   $$
   \vec{S} = \vec{J}_{target} + \vec{s}_{particle}
   $$

   Possible values: $|J_{target} - s_{particle}| \le S \le J_{target} + s_{particle}$

2. **Calculate Final Spin** ($\vec{J}_{final}$): Couples the channel spin with the orbital angular momentum.

   $$
   \vec{J}_{final} = \vec{\ell} + \vec{S}
   $$

   Possible values: $|\ell - S| \le J_{final} \le \ell + S$

**Important**: The `Particle` input to this tool represents the **intrinsic properties of the transferred particle**: spin $s_{particle}$, parity $\pi_{particle}$, and isospin $T_{particle}$.

## 2. Application to Different Reaction Types

To use the code correctly, you must identify the correct `Transferred Particle` input based on the reaction mechanism.

### A. Resonant Capture Reactions

Examples: $(p,\gamma)$, $(n,\gamma)$

In these reactions, a projectile fuses with the target to form a compound nucleus (resonance).

* **Particle Input**: $1/2^+$

### B. Single-Nucleon Transfer Reactions

Examples: $(d,p)$, $(p,d)$, $(^3\text{He},d)$, $(d,^3\text{He})$, $(n,d)$, $(d,n)$, $(d,t)$, $(t,d)$, $(\alpha,t)$, $(t,\alpha)$, $(^3\text{He},\alpha)$, $(\alpha,^3\text{He})$

In these reactions, a single nucleon is transferred between the projectile and the target. You need to input the properties of the **transferred nucleon**.

* **Particle Input**: $1/2^+$

### C. Two-Nucleon Transfer Reactions

In these reactions, a pair of nucleons is transferred. The total spin of this pair depends on the coupling of the two nucleons.

#### 1. Identical Nucleon Transfer (2n or 2p)

*Reactions:* $(p,t)$, $(t,p)$ (2n transfer); $(^3\text{He},n)$ (2p transfer)

For the transfer of two identical nucleons (2n or 2p) in the same shell model orbit, the **Pauli Exclusion Principle** dictates that their total wavefunction must be antisymmetric.

* If they are in a relative s-state (spatially symmetric, $L=0$), their **spin wavefunction must be antisymmetric**.
* An antiparallel spin state for two fermions corresponds to **$s_{particle}=0$** (spin singlet for the transferred pair).
* **NDS Policy**: For $(p, t)$, $(t, p)$, and $(^3\text{He}, n)$ reactions, it is standard to assume the transferred pair is in a relative $s$ state (**$s_{particle}=0$**).
* **Particle Input**: $0^+$ for transferring $s_{particle}=0, T_{particle}=1$ particle pair

#### 2. Neutron-Proton Transfer (1n1p)

*Reactions:* $(\alpha,d)$, $(d,\alpha)$, $(^3\text{He},p)$, $(p,^3\text{He})$

For the transfer of a neutron-proton pair, the selection rules depend on the projectile/ejectile properties.

* **$(\alpha,d)$ and $(d,\alpha)$**:
  * Both $d$ and $\alpha$ have $T=0$. Thus, only **$T=0$** transfer is allowed.
  * Antisymmetry requires $s_{particle}+T$ to be odd (for $L=0$). Since $T=0$, the transferred pair must be spin triplet, i.e., **$s_{particle}=1$**.
  * **Particle Input**: $1^+$ for transferring $s_{particle}=1, T_{particle}=0$ particle pair

* **$(^3\text{He}, p)$ and $(p, ^3\text{He})$**:
  * Both particles have $s_{particle}=1/2, T_{particle}=1/2$.
  * Allowed transferred-pair components: **$(s_{particle}=0, T_{particle}=1)$** and **$(s_{particle}=1, T_{particle}=0)$**.
  * **Particle Input**:
    * $0^+$ for transferring $s_{particle}=0, T_{particle}=1$ particle pair
    * $1^+$ for transferring $s_{particle}=1, T_{particle}=0$ particle pair
  * *Note: Both components can contribute.*

### D. Cluster Transfer Reactions

*Examples:* $(^6\text{Li}, d)$, $(^7\text{Li}, t)$

An alpha particle is transferred.

* **Particle Input**: $0^+$

### E. Elastic Scattering

*Examples:* $(\alpha,\alpha)$, $(p,p)$

* **$(\alpha,\alpha)$**: The alpha particle has spin $s_{\alpha}=0$. Since the projectile spin cannot flip ($S=0$), the angular momentum transfer is purely orbital ($\vec{\ell}$). This selectively excites **Natural Parity** resonances ($\pi = (-1)^\ell$) in the compound nucleus.
  * **Particle Input**: $0^+$

* **$(p,p)$**: For proton scattering on nonzero spin targets, the compound states generally have several formation
  and decay channels. The proton ($s_{p}=1/2$) can undergo spin-flip ($S=1$). It allows both Isoscalar ($T=0$) and Isovector ($T=1$) transitions.
  * **Particle Input**: $1/2^+$
  * **Particle Input**: $0^+$ for non spin-flip
  * **Particle Input**: $1^+$ for spin-flip

### F. Charge Exchange Reactions

*Examples:* $(p,n)$, $(^3\text{He}, t)$, $(^6\text{Li},^6\text{He})$

These reactions exchange nucleon type (n ↔ p), governed by the transferred angular momentum ($\Delta L$), spin ($\Delta S$), and total angular momentum ($\Delta J = \Delta L + \Delta S$, vector sum). Parity change follows $\Delta\pi = (-1)^{\Delta L}$.

#### Transition Types

* **Allowed Fermi** ($\Delta L = 0, \Delta S = 0, \Delta J = 0, \Delta T = 0, \Delta \pi = no$): The emitted electron and antineutrino ($s_e = 1/2$, $s_{\bar{\nu}} = 1/2$) or positron and neutrino ($s_{e^+} = 1/2$, $s_{\nu} = 1/2$) have antiparallel spins, and hence, no spin-flip ($\Delta S = 0$), no parity change. Excites the Isobaric Analog State with $J_f = J_i$ and $\pi_f = \pi_i$.

* **Allowed Gamow-Teller** ($\Delta L = 0, \Delta S = 1, \Delta J = 1, \Delta T = 0, \pm1, \Delta \pi = no$): The emitted leptons have parallel spins, and hence, spin-flip ($\Delta S = 1$). Selection rule: $J_f = J_i, J_i \pm 1$ but except $J_i = 0 \to J_f = 0$. Therefore, from $0^+$ targets, GT transitions selectively populate $1^+$ states. Except $T_i = 0 \to T_f = 0$.

* **Spin-Dipole** ($\Delta L = 1, \Delta S = 1$): Parity change ($\pi_f = -\pi_i$), with $\Delta J = 0, 1, 2$.

#### Particle Input

* **$(^6\text{Li},^6\text{He})$**: Pure Gamow-Teller ($1^+$ $^6\text{Li}$ to $0^+$ $^6\text{He}$ projectile).
  * **Particle Input**: $1^+$

* **$(p,n)$ and $(^3\text{He},t)$**: Mixed (Fermi + Gamow-Teller).
  * **Particle Input**: $0^+$ (Fermi)
  * **Particle Input**: $1^+$ (Gamow-Teller)

### G. Beta Decay Selection Rules

For $\beta^-$ decay, $\beta^+$ decay, and electron capture, the electron or positron and the neutrino or antineutrino each have spin $s = 1/2$. Couple their spins electron–neutrino pair $\vec{S} = \vec{s}_e + \vec{s}_\nu$ to $S = 0$ (Fermi, antiparallel) or $S = 1$ (Gamow-Teller, parallel), then couple $S$ with the lepton orbital angular momentum $\ell$.

**Total Angular Momentum** ($\vec{J}$):

$$
\vec{J}_f = \vec{J}_i + \vec{S} + \vec{\ell}
$$

Here, $\Delta J$ lists the possible total angular momentum changes from this vector coupling:

$$
\Delta J = |\ell - S|,\ldots,\ell + S.
$$

$$
\Delta\pi = (-1)^\ell
$$

#### Designations

- Coupled lepton spins: $S = 0$ (Fermi, antiparallel) or $S = 1$ (Gamow-Teller, parallel).
- Leptons (electrons / positrons / neutrinos) carry off orbital angular momentum: $\ell = 0$ (allowed), $\ell = 1$ (first-forbidden), $\ell = 2$ (second-forbidden), etc.

| $\ell$ | $S$ | $\Delta J$ | $\Delta\pi$ | $\Delta T$ | Transition | 2023TU02 |
| ---: | ---: | :--- | :---: | :---: | :--- | :--- |
| 0 | 0 | 0 | no | 0 | Allowed Fermi | 3.2, 3.5 |
| 0 | 1 | 0\*, 1 | no | 0, 1 | Allowed Gamow-Teller | |
| 1 | 0 | 1 | yes | 0, 1, (2) | First-forbidden non-unique Fermi | ≥5.9 |
| 1 | 1 | 0, 1 | yes | 0, 1, (2) | First-forbidden non-unique Gamow-Teller | ≥5.9 |
| 1 | 1 | 2 | yes | 0, 1, (2) | First-forbidden unique Gamow-Teller | ≥8.5 |
| 2 | 0 | 2 | no | 0, 1, (2) | Second-forbidden non-unique Fermi | ≥11.0 |
| 2 | 1 | 2,(1) | no | 0, 1, (2) | Second-forbidden non-unique Gamow-Teller | ≥11.0 |
| 2 | 1 | 3 | no | 0, 1, (2) | Second-forbidden unique Gamow-Teller | ≥13.8 |

\*Allowed Gamow-Teller if $\Delta J = 0$, it cannot be a $0^+ \to 0^+$ transition. $0^+ \to 0^+$ cannot be coupled via an $S = 1$ (Gamow-Teller) transition; only $S = 0$ (Fermi) is possible.

#### Policies for Spin and Parity Assignments Based on $\log ft$ Values

1. If $\log f^{a}t < 5.9$, assign $\Delta J = 0, 1$ with $\Delta\pi = \text{no}$: allowed transition.
2. If $\log f^{a}t \geq 5.9$ and $\log f^{1u}t < 8.5$, assign $\Delta J = 0, 1$ with $\Delta\pi = \text{yes or no}$: allowed or 1st-forbidden non-unique transition.
3. If $\log f^{1u}t \geq 8.5$ and $\log f^{1u}t < 11.0$, assign $\Delta J = 0, 1$ with $\Delta\pi = \text{yes or no}$ or $\Delta J = 2$ with $\Delta\pi = \text{yes}$: allowed or 1st-forbidden transition.
4. If $\log f^{1u}t \geq 11.0$ and $\log f^{2u}t < 13.8$, assign $\Delta J = 0, 1, 2$ with $\Delta\pi = \text{yes or no}$: allowed, 1st-forbidden, or 2nd-forbidden non-unique transition.

For a parent $J^\pi = 5/2^+$, applying the policies above:
1. If $\log f^{a}t < 5.9$, the possible daughter levels' $J^\pi$ values are $3/2^+,5/2^+,7/2^+$: allowed transition.
2. If $\log f^{a}t \geq 5.9$ and $\log f^{1u}t < 8.5$, the possible daughter $J^\pi$ values are $3/2^\pm,5/2^\pm,7/2^\pm$: allowed or 1st-forbidden non-unique transition.
3. If $\log f^{1u}t \geq 8.5$ and $\log f^{1u}t < 11.0$, the possible daughter $J^\pi$ values are $1/2^-,3/2^\pm,5/2^\pm,7/2^\pm,9/2^-$: allowed or 1st-forbidden transition.
4. If $\log f^{1u}t \geq 11.0$ and $\log f^{2u}t < 13.8$, the possible daughter $J^\pi$ values are $1/2^\pm,3/2^\pm,5/2^\pm,7/2^\pm,9/2^\pm$: allowed, 1st-forbidden, or 2nd-forbidden non-unique transition.

#### Applying the Policies to measured $\log ft$ with uncertainties

1. $\log f^{a}t < 5.9$ means its upper bound needs to be $< 5.9$, then $\beta$ transition must be `allowed`. For a $5/2^+$ parent, the $J^\pi$ values must be `3/2+,5/2+,7/2+`.
2. If a $\log f^{a}t$ value is $< 5.9$ but its upper bound is $\geq 5.9$, such as $\log f^{a}t = 5.82^{+0.13}_{-0.11}$, the transition is `possible allowed`. The $J^\pi$ argument is weak and should be put in parentheses: `(3/2+,5/2+,7/2+)`.
3. $\log f^{a}t \geq 5.9$ and $\log f^{1u}t < 8.5$, means the lower bound needs to be $\geq 5.9$ and the upper bound needs to be $< 8.5$, such as $\log f^{a}t = 6.29 \pm 0.11$ and $\log f^{1u}t = 8.10 \pm 0.12$, the transition cannot be `1st-forbidden unique`. Combining the two possible options: `allowed` and `1st-forbidden non-unique` transitions, the $J^\pi$ assignment is `3/2,5/2,7/2`, with both `+/-` paritites possible.
4. When use $\log f^{1u}t < 8.5$ to rule out `1st-forbidden unique`, it should be calculated as $\log f_{1u}t$. Avoid comparing $\log f^{a}t$ with 8.5.
5. If the $\log ft$ is a lower limit, $J^\pi$ cannot be assigned solely from $\beta$ decay without other supporting evidence, such as gamma multipolarity or transferred angular momentum other measurements. Otherwise, omit $J^\pi$.
7. The above thresholds apply to $Z < 80$ nuclei and only if the decay scheme is considered complete.
8. The lower threshold of $13.8$ for `2nd-forbidden unique` transitions was $12.8$ in NDS Policies.

#### Notes
-  All allowed and forbidden unique $\beta$ transitions are calculated correctly regarding their shapes. 1st-forbidden non-unique transitions are calculated as allowed; 2nd-forbidden non-unique transitions as 1st-forbidden unique; 3rd-forbidden non-unique transitions as 2nd-forbidden unique; etc.
- A unique first-forbidden transition has the maximum angular momentum change for first-forbidden decay, $\Delta J = 2$. This requires $S = 1$, so unique first-forbidden transitions are purely Gamow-Teller, not Fermi.
- The table follows the requested $\Delta T$ classification. For standard one-body beta decay, the Fermi and Gamow-Teller isospin operator has rank 1, so the nuclear transition generally satisfies $\Delta T = 0$ or $1$, subject to the usual triangle-rule and endpoint restrictions. A transition with $\Delta T = 2$ requires a higher-rank or nonstandard charge-exchange operator and is shown in parentheses rather than as a standard beta-decay selection rule.

The `angular_momentum_coupling.py` utility models reaction-channel coupling; it does not implement weak-decay Fermi/Gamow-Teller operators or forbiddenness. Do not model beta decay by entering an effective `Particle` spin-parity in that utility.

## 3. Interpreting the Output

When you run the code:

```bash
python .github/scripts/angular_momentum_coupling.py
```

then enter prompted values, for example:

```text
Target J^π [3/2-]: 3/2-
Particle s^π [1/2+]: 1/2+
```

You receive output like:

```text
Target: J=3/2 π=- | Particle: s=1/2 π=+
Channel Spins S: 1, 2: from |3/2 - 1/2| to 3/2 + 1/2
----------------------------------------------------------------------
Wave   L    S      Final Jπ
----------------------------------------------------------------------
s      0    1      1-
s      0    2      2-
----------------------------------------------------------------------
p      1    1      0+, 1+, 2+
p      1    2      1+, 2+, 3+
----------------------------------------------------------------------
d      2    1      1-, 2-, 3-
d      2    2      0-, 1-, 2-, 3-, 4-
----------------------------------------------------------------------
```

* **Wave**: The orbital angular momentum ($\ell$) between target and particle, expressed as spectroscopic notation (s, p, d, f, g, h, i for $\ell = 0, 1, 2, 3, 4, 5, 6$).
* **L**: Numeric value of orbital angular momentum ($\ell$).
* **S**: Channel Spin value ($S = \vec{J}_{target} + \vec{s}_{particle}$). For $3/2^-$ target and $1/2^+$ particle: $S$ ranges from $|3/2 - 1/2| = 1$ to $3/2 + 1/2 = 2$.
* **Final Jπ**: All allowed final spin-parity combinations for each $(L, S)$ pair. Values are calculated from $|\ell - S| \le J_{final} \le \ell + S$. Parity is determined by $\pi_{final} = \pi_{target} \times \pi_{particle} \times (-1)^{\ell}$.

### Example Analysis: $^{59}\text{Cu}(p, \gamma)^{60}\text{Zn}$

* **Target**: $^{59}\text{Cu}$ ($3/2^-$)
* **Particle**: Proton ($1/2^+$)
* **Channel Spins**: $S = 1, 2$ (from $|3/2 - 1/2|$ to $3/2 + 1/2$)
* **Results**:
  * **s-wave capture** ($L=0$): Parity = $(-) \times (+) \times (-1)^0 = -$
    * $S=1$: $J^\pi = 1^-$
    * $S=2$: $J^\pi = 2^-$
  * **p-wave capture** ($L=1$): Parity = $(-) \times (+) \times (-1)^1 = +$
    * $S=1$: $J^\pi = 0^+, 1^+, 2^+$ (from $|1-1|$ to $1+1$)
    * $S=2$: $J^\pi = 1^+, 2^+, 3^+$ (from $|2-1|$ to $2+1$)
  * **d-wave capture** ($L=2$): Parity = $-$
    * $S=1$: $J^\pi = 1^-, 2^-, 3^-$
    * $S=2$: $J^\pi = 0^-, 1^-, 2^-, 3^-, 4^-$

## 4. Isospin Coupling

For transfer reactions, isospin ($T$) provides additional selection rules.

* **Single Nucleon Transfer**: Transferring one nucleon ($n$ or $p$) has $T_{particle} = 1/2$.
* **Identical Nucleon Pair (2n/2p)**: In a relative $L=0$ state, the Pauli Principle requires $s_{particle}=0$ (spin singlet for the transferred pair) and $T_{particle}=1$ (isospin triplet).
* **Neutron-Proton Pair (np)**:
  * Deuteron-like ($s_{particle}=1, T_{particle}=0$)
  * Singlet ($s_{particle}=0, T_{particle}=1$)

**Selection Rule**: The final isospin is determined by vector addition:

$$
\vec{T}_{final} = \vec{T}_{target} + \vec{T}_{particle}
$$

*Note: This tool calculates angular momentum ($J^\pi$) only. Isospin selection rules must be applied separately.*

## 5. Caveats and Limitations

* This utility is a selection-rule filter, not a full reaction-model calculation. The treatment assumes a single dominant transferred-particle configuration and a single dominant orbital angular-momentum transfer $\ell$. In actual nuclear reactions, multistep processes, configuration mixing or isospin mixing in the nuclear wave functions, and competing reaction paths can populate the same final state through more than one $\ell$ value.
* The utility does not account for finite experimental resolution or level-density effects. Consequently, unresolved doublets or multiplets, ambiguous level placements, and tentative $J^\pi$ assignments can produce apparent inconsistencies with the calculated selection rules.

## 6. Summary of Transferred Particle Properties

| Reaction Mechanism | Common Examples | Physical Process | $s_{particle}$ | $T_{particle}$ |
| :--- | :--- | :--- | :--- | :--- |
| Radiative Capture | $(p,\gamma), (n,\gamma), (p,p'\gamma)$:resonances | Projectile capture | $1/2$ | $1/2$ |
| | $(\alpha,\gamma)$ | Projectile capture | $0$ | $0$ |
| Inelastic Scattering | $(\alpha,\alpha')$ | Excitation (natural parity) | $0$ | $0$ |
| | $(p,p')$ | Excitation (non-flip; spin-flip) | $0$; $1$ | $0$; $1$ |
| One Neutron Transfer | $(d,p), (p,d), (t,d), (d,t), (\alpha,^3\text{He}), (^3\text{He},\alpha)$ | Transfer of $n$ | $1/2$ | $1/2$ |
| One Proton Transfer | $(d,n), (n,d), (^3\text{He},d), (d,^3\text{He}), (\alpha,t), (t,\alpha)$ | Transfer of $p$ | $1/2$ | $1/2$ |
| Two-Nucleon Transfer | $(p,t), (t,p), (^3\text{He},n)$ | Transfer of $2n$ or $2p$ ($L_{rel}=0$) | $0$ | $1$ |
| | $(\alpha,d), (d,\alpha)$ | Transfer of $np$ (deuteron-like) | $1$ | $0$ |
| | $(^3\text{He},p), (p,^3\text{He})$ | Transfer of np (mixed) | $0$; $1$ | $1$; $0$ |
| Cluster Transfer | $(^6\text{Li},d)$ | Transfer of $\alpha$-cluster | $0$ | $0$ |
| Charge Exchange | $(p,n), (n,p), (^3\text{He},t), (t,^3\text{He})$ | Fermi; GT | $0$; $1$ | $0$; $0,1$ |
| | $(^6\text{Li},^6\text{He})$ | Pure GT ($1^+ \to 0^+$) | $1$ | $0,1$ |
