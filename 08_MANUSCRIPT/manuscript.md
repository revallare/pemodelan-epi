# Mathematical Modelling of Measles Transmission Dynamics and Vaccination Coverage Gaps in Indonesia: A Seasonally Forced Compartmental Analysis with Observation Uncertainty

## Abstract

**Background:** Measles remains endemic in Indonesia, driven by persistent sub-national immunity gaps and suboptimal two-dose measles-containing vaccine (MCV1 and MCV2) coverage. Previous mathematical modelling studies in Indonesia have largely focused on single municipalities or omitted explicit observation models accounting for surveillance under-reporting and clinical suspected-case misclassification.

**Methods:** We compiled and audited a 60-month provincial surveillance time series of suspected measles cases (January 2017–December 2021; 38,665 total cases across 34 provinces) from official Ministry of Health reports, linked with BPS-Statistics Indonesia population denominators and WHO/UNICEF (WUENIC, 2025 revision) MCV1/MCV2 estimates. Because COVID-19 surveillance diversion caused an artificial 79.86% drop in reported cases from April 2020 onward, parameter calibration was restricted to the 39-month pre-pandemic regime (January 2017–March 2020), censoring a documented December 2018 right-truncation reporting artifact ($n = 16$). We compared three nested seasonally forced compartmental models—SIR (`M1`), SEIR (`M2`), and two-dose vaccination-structured $SV_1V_2EIR$ (`M3`)—coupled with a Negative Binomial monthly incidence observation model ($\rho, \kappa$) via multi-start maximum likelihood estimation. Out-of-sample performance was evaluated using temporal holdout validation, parameter uncertainty via parametric bootstrap ($n = 40$), and sensitivity via local normalized indices and global Latin Hypercube Sampling–Partial Rank Correlation Coefficients (LHS-PRCC, $n = 1,000$).

**Results:** The seasonally forced SIR model (`M1`) achieved the lowest AIC (550.97 vs. 551.31 for `M2` and 551.14 for `M3`) and full numerical convergence. At the national level, `M1` yielded an intrinsic basic reproduction number $R_0 = 10.34$ (95% bootstrap CI: 8.05–13.09), a control reproduction number $R_c = 1.91$ (95% CI: 1.49–2.42), and an effective reporting-suspected multiplier $\rho = 0.143$ (95% CI: 0.110–0.179). Temporal holdout validation (2017–2018 training; January 2019–March 2020 testing) achieved 93.33% empirical coverage of the 95% Negative Binomial prediction interval (RMSE = 249.48, sMAPE = 33.11%). Across three contrasting provinces with consistent reporting, $R_c$ remained above unity (Aceh: 2.55; DI Yogyakarta: 2.42; DKI Jakarta: 2.33), despite wide heterogeneity in $\rho$ (0.033–0.818). Global LHS-PRCC identified MCV1 coverage ($\text{PRCC} = -0.959$) and transmission rate $\beta_0$ ($\text{PRCC} = +0.914$) as the dominant drivers of $R_c$, followed by recovery rate $\gamma$ ($-0.860$), MCV2 efficacy ($-0.699$), and MCV2 coverage ($-0.619$). Projecting WUENIC 2017–2025 coverage onto $R_c$ indicated that pandemic-era immunization declines (2020–2021) elevated $R_c$ to 3.11–3.53, while partial recovery through 2025 (MCV1 85%, MCV2 78%) still left $R_c \approx 2.14 > 1$.

**Conclusions:** Pre-pandemic measles transmission in Indonesia operated persistently above the elimination threshold ($R_c > 1$), masked by substantial surveillance under-reporting and clinical misclassification. Achieving $R_c < 1$ requires sustained, equitable restoration of both MCV1 and MCV2 coverage toward the WHO $\ge 95\%$ target alongside strengthened laboratory-confirmed surveillance.

**Keywords:** Measles; Mathematical modelling; Seasonal SIR; Control reproduction number; Vaccination coverage; Indonesia; Negative Binomial; Practical identifiability.

---

## 1. Introduction

Measles is one of the most contagious vaccine-preventable viral diseases, characterized by a high intrinsic basic reproduction number ($R_0$) that demands $\ge 95\%$ population immunity with two doses of measles-containing vaccine (MCV1 and MCV2) to interrupt endemic transmission [16, 17, 26]. In Indonesia, routine MCV1 is administered at 9 months of age—where maternal antibody interference limits field vaccine effectiveness to approximately 84%—making the second dose (MCV2, administered at 18–24 months with $\approx 94.1\%$ two-dose effectiveness) essential for achieving herd immunity [20, 26].

Recent epidemiological assessments have documented persistent challenges in Indonesia's measles elimination trajectory, including sub-national vaccination disparities, MCV1–MCV2 dropout, vaccine hesitancy, and a sharp post-pandemic resurgence in 2022 following COVID-19 disruptions [4, 7, 8]. At the same time, national surveillance evaluations show that routine reports capture clinically *suspected* measles cases (fever and rash) rather than laboratory-confirmed infections, with low laboratory testing rates (16%–37%), substantial rubella co-circulation, and under-reporting from private health facilities [5, 6].

Mathematical compartmental models have been applied to measles in Indonesia [1–3, 25], yet four methodological gaps persist: (i) prior calibrated studies focus predominantly on single municipalities (e.g., Jakarta or Sidoarjo) rather than national dynamics contextualized across contrasting provinces; (ii) most Indonesian ODE studies equate reported cases directly with active infectious prevalence $I(t)$ or fit cumulative curves, practices known to bias parameter estimates and overstate confidence [23]; (iii) formal model selection comparing SIR, SEIR, and two-dose $SV_1V_2EIR$ structures on identical Indonesian surveillance data is lacking; and (iv) parameter uncertainty and practical identifiability [24] are rarely quantified.

To address these gaps, we audited and analyzed 60 months of provincial suspected measles surveillance (2017–2021) alongside BPS population data and WUENIC 2025 revision immunization estimates, and calibrated a seasonally forced compartmental model with an explicit Negative Binomial incidence observation process.

---

## 2. Methods

### 2.1 Data Sources and Quality Audit

Monthly provincial suspected measles case counts and provincial administrative MCV1/MCV2 coverage for 2017–2021 (60 consecutive months across 34 provinces) were extracted from official Ministry of Health *Profil Kesehatan Indonesia* (2017–2021) appendices [28], with 100% cross-verification of provincial row sums and national column totals. Provincial and national population denominators (2017–2026) were obtained from BPS-Statistics Indonesia [29]. National calibrated MCV1 and MCV2 coverage estimates (2014–2025) were extracted from the WHO/UNICEF WUENIC 2025 revision [27].

Data auditing revealed three critical surveillance features: (1) all monthly tables record *suspected* clinical cases, with outbreak serum IgM measles positivity declining from 55.7% (2017) to 29.3% (2019) and 5.5% (2021, when 79.5% of outbreak samples were rubella-positive); (2) December 2018 ($n = 16$) reflects a right-truncation reporting artifact caused by an early data extraction cutoff (10 January 2019); and (3) suspected cases dropped by 79.86% from April 2020 onward due to COVID-19 surveillance diversion. Consequently, dynamic model calibration was restricted to the 39-month pre-pandemic window (January 2017–March 2020), censoring December 2018 in the likelihood ($n_{\text{obs}} = 38$).

### 2.2 Mathematical Models and Next-Generation Matrix

We formulated three nested continuous-time deterministic models (time unit: days, $t$) incorporating annual cosine seasonal forcing $\beta(t) = \beta_0 [1 + \beta_1 \cos(\omega(t - \phi))]$, where $\omega = 2\pi / 365.25\ \text{rad day}^{-1}$, and demographic turnover $\Lambda = \mu N_0$ ($\mu = 1 / (71.5 \times 365.25)\ \text{day}^{-1}$).

In the two-dose $SV_1V_2EIR$ model (`M3`), cohort recruitment is partitioned into unvaccinated susceptibles $S$ ($1 - p_1$), single-dose MCV1 recipients $V_1$ ($p_1 - p_2$, residual susceptibility $1 - \varepsilon_1$), and two-dose MCV2 recipients $V_2$ ($p_2$, residual susceptibility $1 - \varepsilon_2$), with latent progression $\sigma = 1/9\ \text{day}^{-1}$ [18, 19] and recovery $\gamma = 1/8\ \text{day}^{-1}$ [19]. Collapsing $V_1, V_2$ via effective immunization $p_{\text{eff}} = \varepsilon_1 p_1 + (\varepsilon_2 - \varepsilon_1)p_2$ yields the seasonal SEIR model (`M2`), and further omitting $E$ yields the seasonal SIR model (`M1`):
$$\frac{dS}{dt} = \mu N_0 (1 - p_{\text{eff}}) - \beta(t)\frac{S I}{N_0} - \mu S, \qquad \frac{dI}{dt} = \beta(t)\frac{S I}{N_0} - (\gamma + \mu)I, \qquad \frac{dR}{dt} = \mu N_0 p_{\text{eff}} + \gamma I - \mu R$$
Using the Next-Generation Matrix at the autonomous ($\bar{\beta} = \beta_0$) Disease-Free Equilibrium, the intrinsic and control reproduction numbers are:
$$R_0^{\text{SIR}} = \frac{\beta_0}{\gamma + \mu}, \qquad R_c = R_0^{\text{SIR}}\Big[1 - \varepsilon_1 p_1 - (\varepsilon_2 - \varepsilon_1)p_2\Big]$$
(with $R_0^{\text{SEIR}} = \frac{\beta_0 \sigma}{(\sigma+\mu)(\gamma+\mu)}$ for `M2`/`M3`). Biological and vaccine parameters were anchored from literature ($\varepsilon_1 = 0.840$, $\varepsilon_2 = 0.941$ [20]; national 2017–2019 WUENIC means $p_1 = 0.890$, $p_2 = 0.670$ [27]).

### 2.3 Observation Model, Calibration, Validation, and Sensitivity Analysis

Monthly expected reported cases over calendar interval $[t_{k-1}, t_k]$ were modelled as $\mu_{\text{obs}}(t_k) = \rho \int_{t_{k-1}}^{t_k} \text{incidence}(t)\,dt$, where $\rho \in (0, 1]$ is the effective reporting-suspected multiplier, coupled with a Negative Binomial count likelihood $C_{\text{obs}}(t_k) \sim \text{NegBin}(\mu_{\text{obs}}(t_k), \kappa)$. Seven free parameters $(\beta_0, \beta_1, \phi, \rho, \kappa, I(0), s_{\text{init\_mult}})$ were estimated via multi-start `L-BFGS-B` optimization, and models were compared via AIC and BIC.

For the selected primary model (`M1`), we conducted: (i) provincial sensitivity calibrations across three contrasting consistently reporting provinces (Aceh, DI Yogyakarta, DKI Jakarta); (ii) temporal holdout validation (training: January 2017–December 2018; testing: January 2019–March 2020) evaluated by RMSE, MAE, sMAPE, and 95% prediction interval (PI) coverage; (iii) Pearson residual diagnostics (lag-1 ACF and Ljung-Box tests); (iv) sensitivity to December 2018 censoring; (v) parametric bootstrap ($n = 40$) for 95% confidence intervals and parameter collinearity; and (vi) local normalized sensitivity indices, global LHS-PRCC ($n = 1,000$), and $R_c$ projections across 2017–2025 WUENIC coverage.

---

## 3. Results

### 3.1 Epidemiological Patterns and Immunization Gaps

Between January 2017 and December 2021, 38,665 suspected measles cases were reported nationally. Pre-COVID monthly incidence averaged 915.21 cases/month (excluding the December 2018 artifact), peaking in January–April (seasonal index 1.24–1.59) and reaching a trough in June (0.63), before collapsing by 79.86% to 184.33 cases/month during April 2020–December 2021 (**Figure 1**). Population standardization revealed high per-capita burdens in DI Yogyakarta (mean IR 21.34/100,000), Aceh (13.23/100,000), and North Kalimantan (10.03/100,000) (**Figure 2**). Nationally, WUENIC MCV1 (72%–92%) and MCV2 (53%–82%) remained consistently below the 95% WHO threshold throughout 2014–2025, with a mean 2017–2021 MCV1–MCV2 dropout gap of 20.2 percentage points (**Figure 3**).

![National monthly suspected measles time series](figures/fig1_national_monthly_timeseries.png)
*Figure 1. National monthly suspected measles cases in Indonesia (January 2017–December 2021), highlighting the December 2018 right-truncation artifact and COVID-19 surveillance disruption.*

![Provincial incidence rate heatmap](figures/fig2_provincial_ir_heatmap.png)
*Figure 2. Population-standardized suspected measles incidence rates (per 100,000 population) across 34 Indonesian provinces, 2017–2021.*

![National WUENIC vs administrative MCV1 and MCV2 coverage](figures/fig3_mcv1_mcv2_national_wuenic.png)
*Figure 3. National MCV1 and MCV2 coverage in Indonesia (2014–2025): WHO/UNICEF WUENIC 2025 revision versus administrative reports.*

### 3.2 Model Comparison and Parameter Estimates

| Model / Scope | Converged | Log-Lik | AIC | BIC | RMSE | $\rho$ | $R_0$ Intrinsic | $R_c$ Control |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`M1`: Seasonal SIR (National)** | **Yes** | **-268.49** | **550.97** | **562.43** | **240.96** | **0.143** | **10.34** | **1.91** |
| `M2`: Seasonal SEIR (National) | No* | -268.65 | 551.31 | 562.77 | 243.78 | 0.199 | 13.01 | 2.40 |
| `M3`: Seasonal $SV_1V_2EIR$ (National) | No* | -268.57 | 551.14 | 562.61 | 248.82 | 0.585 | 12.97 | 2.40 |
| `M1`: Aceh ($p_1=0.603, p_2=0.219$) | Yes | -202.37 | 418.73 | 430.19 | 48.95 | 0.033 | 5.41 | 2.55 |
| `M1`: DI Yogyakarta ($p_1=0.828, p_2=0.740$) | No* | -192.41 | 398.82 | 410.29 | 33.50 | 0.693 | 10.53 | 2.42 |
| `M1`: DKI Jakarta ($p_1=0.990, p_2=0.947$) | No* | -205.33 | 424.66 | 436.13 | 43.50 | 0.818 | 31.99** | 2.33 |

*\*Reached optimizer boundary/iteration limit. \*\*Inflated $R_0$ due to near-100% administrative coverage shrinking $S_{\text{eff}}$.*

`M1` achieved the lowest AIC and BIC ($\Delta\text{AIC} < 0.35$) and full convergence (**Figure 4**). Across all settings, $R_c$ remained consistently above 1 (`1.91` nationally; `2.33–2.55` provincially).

![National M1, M2, M3 calibration fit](figures/fig4_national_model_fit.png)
*Figure 4. Calibration of `M1` (Seasonal SIR, primary) and benchmark models `M2`/`M3` to pre-COVID national monthly suspected measles cases (January 2017–March 2020).*

### 3.3 Validation, Bootstrap Uncertainty, and Sensitivity Analysis

In temporal holdout validation, `M1` trained on 2017–2018 ($R_c = 1.79$) predicted January 2019–March 2020 with RMSE = 249.48, MAE = 219.59, sMAPE = 33.11%, and **93.33% coverage of the 95% Negative Binomial PI** (**Figure 5**). Pearson residuals showed no significant lag-1 autocorrelation ($\text{ACF}_1 = 0.193$, Ljung-Box $p = 0.231$), though medium-lag autocorrelation remained ($p = 0.010$ at lag 3). Including the uncensored December 2018 artifact halved the dispersion parameter ($\kappa: 8.48 \to 4.19$) while leaving $R_c$ stable (`1.91` vs. `1.99`).

Parametric bootstrap ($n = 40$) yielded tight uncertainty bounds for $R_c = 1.92$ (95% CI: 1.49–2.42), $R_0 = 10.41$ (95% CI: 8.05–13.09), and $\rho = 0.141$ (95% CI: 0.110–0.179). Global LHS-PRCC ($n = 1,000$) ranked MCV1 coverage $p_1$ ($\text{PRCC} = -0.959$) and $\beta_0$ ($\text{PRCC} = +0.914$) as the strongest determinants of $R_c$, followed by $\gamma$ ($-0.860$), $\varepsilon_2$ ($-0.699$), and MCV2 coverage $p_2$ ($-0.619$) (**Figure 6**). Projecting WUENIC 2017–2025 coverage showed $R_c$ surging to `3.11` (2020) and `3.53` (2021) during pandemic immunization drops, and remaining at `2.10–2.14` in 2024–2025.

![Temporal holdout validation and Pearson residuals](figures/fig5_holdout_and_residuals.png)
*Figure 5. Out-of-sample temporal holdout forecast with 95% Negative Binomial prediction intervals (left) and Pearson residual diagnostics (right).*

![LHS-PRCC sensitivity and Rc threshold contour](figures/fig6_sensitivity_and_wuenic_rc.png)
*Figure 6. Global LHS-PRCC sensitivity tornado plot for $R_c$ (left) and $R_c < 1$ threshold contour with Indonesia's 2017–2025 WUENIC trajectory (right).*

---

## 4. Discussion

Our findings demonstrate that measles transmission in Indonesia remained persistently above the epidemic threshold ($R_c \approx 1.91$, 95% CI: 1.49–2.42) prior to COVID-19, despite nominal administrative coverage often exceeding 90%. The estimated intrinsic $R_0 \approx 10.34$ (95% CI: 8.05–13.09) aligns with empirical LMIC seroprevalence-calibrated estimates [15, 17] and sits slightly below SEIR estimates (`~13.0`) because omitting the ~9-day latent period compresses the generation time.

The low national observation multiplier ($\rho \approx 0.143$) is consistent with documented under-reporting in Indonesian surveillance, including incomplete private-sector reporting and low laboratory testing rates [5, 6]. Importantly, because monthly data represent clinically suspected cases—and outbreak rubella positivity rose from 26.4% (2017) to 79.5% (2021)—$\rho$ represents a net ratio balancing true measles under-reporting against rubella misclassification. This also explains the lack of negative ecological correlation between provincial administrative coverage and reported suspected incidence: high-capacity provinces (DI Yogyakarta, DKI Jakarta) exhibit high detection ($\rho = 0.69\text{–}0.82$), whereas Aceh combines low immunization coverage driven by vaccine hesitancy [8] with severe under-reporting ($\rho = 0.033$).

Finally, the projected surge of $R_c$ to 3.53 in 2021 under WUENIC coverage declines provides a mechanistic explanation for Indonesia's documented 2022 measles resurgence [4]. Because LHS-PRCC confirms MCV1 and MCV2 coverage as primary levers, closing the 20.2 percentage-point MCV1–MCV2 dropout gap and reaching $\ge 95\%$ two-dose coverage uniformly across provinces are essential to push $R_c < 1$.

### Limitations

Key limitations include reliance on clinically suspected rather than IgM-confirmed monthly counts, homogeneous mixing without age stratification (which precludes explicit modelling of pre-9-month infant susceptibility [14]), residual medium-lag autocorrelation under single-harmonic seasonal forcing, and restriction of calibrated case series to 2017–2021.

---

## 5. Conclusion

A parsimonious seasonally forced SIR model with a Negative Binomial observation process robustly characterizes pre-pandemic measles transmission in Indonesia ($R_c = 1.91$; 95% CI: 1.49–2.42) and achieves 93.3% out-of-sample 95% PI coverage. Persistent immunity gaps below the 95% two-dose threshold sustain $R_c > 1$, underscoring the need to strengthen both MCV1/MCV2 uptake and laboratory-confirmed case-based surveillance.

---

## Data Availability

Processed, audit-verified datasets and reproducible Python scripts are archived in `02_DATA_AUDIT/processed_data/`, `03_EDA/`, `05_COMPUTATIONAL/`, and `06_VALIDATION/` within the project repository, derived strictly read-only from `00_SOURCE_DATA/`.

---

## References

*(See [references.md](references/references.md) for the complete verified bibliography [1–29].)*
