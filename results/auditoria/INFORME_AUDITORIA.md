# Adversarial audit of the Atlántico AI-use gap (2026-12-15)

Scope: `docs/plan_investigacion.md` §8 (spec), `src/brecha.py`, `results/brecha_entic.csv`,
`results/aei_colombia.csv`, `results/resumen.json`, raw data under `data/raw`. Nothing in the repo was
edited; all audit code is in `src/auditoria/`, all outputs in `results/auditoria/`.

## 1. Verdicts

| Claim | Verdict |
|---|---|
| 15–64: observed 23.9 %, expected 18.3 %, gap +5.7 pp (95 % CI 3.2–8.1) | **Holds with caveat.** Reproduced exactly from independent code; robust to functional form, reference pool and added controls. The CI covers sampling error only; department-level measurement effects of this size exist in the same survey and cannot be ruled out. |
| Rank 3 of 33 | **Holds with caveat.** 90 % rank interval 2–6; Atlántico sits 1.55 predictive SD above the other departments (p = 0.12): high, not an outlier. |
| Work-type use among the employed +3.8 pp (0.8–6.7), rank 2 | **Number holds; the "work-type" reading fails.** The item mixes academic and work tasks, 93 % of student AI users and 77 % of worker AI users tick it, and the gap is the general-use gap carried through. Conditional on using AI, Atlántico's employed are *less* likely than expected to use it for these tasks (−3.5 ± 3.7 pp). Rank interval 1–8; lower bound 0.65 once model error is added. |
| Claude usage index below 1 | **Holds with caveat.** 0.80, 0.87, 0.89, 0.91 in the four periods, but only because Bogotá holds 39–46 % of Colombian usage (index 2.4–2.8). Without Bogotá, Atlántico's index is 1.10–1.37. |
| Claude: above what GDP per capita predicts | **Fails as a statistical claim.** Point ratios 1.35–1.74, but 90 % prediction intervals span 1 in every period (t = 0.65–1.04; 9–23 points, R² 0.50–0.61). |
| Claude: around or below what education predicts | **"Around" holds; "below" fails.** Ratios 0.77–0.98, 90 % PIs roughly 0.3–2.6, t between −0.55 and −0.03. |

## 2. Reproduced numbers beside the repo's

Independent code: own loader, codes read from the printed questionnaire, a Newton–Raphson logit with an
unpenalised intercept and an L2 term of 1e-4 (checked against sklearn and statsmodels GLM: expected value
18.2522 % in all three).

| Quantity (Atlántico) | Repo | Audit |
|---|---|---|
| Observed, 15–64 | 23.931 | 23.931 |
| Expected, variant A | 18.252 | 18.252 |
| Gap A / SE / CI | 5.679 / 1.248 / 3.232–8.126 | 5.679 / 1.248 / 3.232–8.126 |
| Gap B (+ internet use) | 5.460 (3.03–7.89) | 5.460 (3.03–7.89) |
| Work gap A / CI / rank | 3.776 / 0.81–6.74 / 2 | 3.776 / 0.81–6.74 / 2 |
| Work gap B | 3.690 | 3.690 |
| Ratio DANE/household SE | 1.4482 | 1.4482 (rounding bounds 1.424–1.472) |
| All 33 departments × 4 specifications | — | max abs gap difference 0.0008 pp, ranks identical, SD of gaps 4.85 (A) |
| AEI index (Nov, Feb, Apr, May) | 0.804, 0.871, 0.894, 0.914 | 0.804, 0.871, 0.894, 0.914 |
| AEI ratio to GDP line | 1.346, 1.735, 1.588, 1.558 | same; 90 % PI 0.61–2.96, 0.69–4.36, 0.62–4.09, 0.73–3.32 |
| AEI ratio to education line | 0.765, 0.982, 0.786, 0.950 | same; 90 % PI 0.33–1.76, 0.36–2.64, 0.27–2.29, 0.45–2.00 |
| AEI work-share rank | 15, 19, 6, 8 | same; Nov 90 % interval 8–17 of 20, Feb 15–19 of 19 |

Published DANE figures reproduced from the microdata (`reproduccion_anexo.csv`): all 108 AI-use cells in
Mod. 4-7 (nation, 2 areas, 33 departments × total/men/women) within 0.05 pp (rounding), counts of internet
users within 0.01 %, and all 432 AI task-type cells in Mod. 4-10 within 0.005 pp. Questionnaire check:
`ii4r1c1` = II.2 income, `iii4r1c1` = III.4 sex, `iii7r1c1` = III.5 age, `iii10r1c1` = III.7 education
(17 codes), `iii14r1c1` = III.11 main activity, `iii15r1c1` = III.12 position (only if working),
`iv5r1c1` = IV.4 internet frequency (5 = no use; its complement equals non-missing `iv10r30c1` exactly),
`iv10r30c1` = IV.10 option 30 AI tools, `iv11ar2c1` = IV.11A option 2. The annex does **not** publish AI
use by education or activity, so those two variables are validated only through the questionnaire.

## 3. Findings ranked by severity

1. **High: the work measure does not measure work use** (`src/brecha.py:41`, `:175`; plan §4.3 and §8).
   `ia_tareas` = AI use × "tareas académicas, profesionales o laborales básicas". The employed general-use
   gap is +5.4 pp. The "work" gap (+3.8) is about 0.7 of it, and it correlates 0.89 with the general gap
   across departments. Among employed AI users the conditional share is 75.6 % observed vs 79.0 % expected.
   AEI points the same way: Atlántico's work share is below Colombia's in all four periods (35.2 vs 40.5,
   39.4 vs 50.4, 45.2 vs 48.5, 43.6 vs 45.4; z = −2.2 and −4.1 where counts exist). H3 cannot be supported
   with this item, and "work-type use" should not appear as a label (`ataque_laboral.csv`).
2. **High: department-level non-sampling effects** (`ataque_campo.csv`, `ataque_ruido.csv`). The true
   between-department SD of gaps is τ = 4.4 pp, against a median sampling SE of 0.9. Neighbours with
   similar profiles differ by 14 pp: Huila −9.5 vs Tolima +4.4, Risaralda −5.2 vs Quindío +8.7. Across
   departments the AI gap tracks the mean gap on the other 30 internet activities (r = 0.74). Atlántico
   breaks that pattern: it is below expectation on most other activities (median rank 20, positive on
   8 of 31, top-5 only on AI). That gives the largest AI-specific residual of the 33 (+1.62 SD), mirroring
   Huila's (−1.40 SD). The pattern rules out a general "yes-saying" field team. It does not rule out an
   item-specific interviewer effect, and the file has no interviewer, team or date fields to test one. The
   CI 3.2–8.1 does not cover this.
3. **Medium: rank and standing are overstated without intervals.** Rank 90 % interval 2–6 (general) and
   1–8 (work); P(top 3) = 0.72. Against the spread of the other departments, z = 1.55 (p = 0.12).
   Empirical-Bayes shrunken gaps: +5.2 (general), +2.6 (work). If the work gap is framed as standing out
   among 33, Bonferroni p = 0.41.
4. **Medium: the AEI regressions cannot carry the "above GDP / below education" claims**
   (`src/brecha.py:150-157`). There are no prediction intervals, n = 9–23 (8 points after leave-one-out in
   April), and the samples are truncated on the outcome (suppressed regions are the low-usage ones). See
   `aei_atlantico.csv`.
5. **Medium: "Claude index below 1" is a Bogotá effect.** Atlántico's index rises to 1.10–1.37 once Bogotá
   is excluded. IP geolocation, VPN exits or corporate gateways may inflate Bogotá; this cannot be checked.
   There is no sign of Barranquilla absorbing neighbours' traffic: Claude share per ENTIC AI user is
   0.59–0.67 for Atlántico against 0.80–1.19 for Magdalena. Atlántico's AI users use Claude less than the
   average Colombian AI user, so the two sources do not "confirm" each other in level.
6. **Medium: heterogeneity hidden by one department number** (`ataque_omitidas.csv`). The gap is
   Barranquilla +8.7 vs the rest of the department +3.1; ages 15–24 +9.5 vs 25–64 +4.3; +3.9 excluding
   people whose main activity is studying. ENTIC has no school-attendance item; "estudiando" as main
   activity is the only proxy. AEI coursework shares are at or above national (38 vs 36, 25 vs 19, 30 vs
   27, 30 vs 30). Together this suggests study-led use.
7. **Low: uncertainty method** (`src/brecha.py:91`, `:102`, `:172`; `incertidumbre_atlantico.csv`).
   - Atlántico's ratio of 1.448 is the 4th highest of 33 (median 1.09, p90 1.445), so it is conservative.
   - The rounded margin is accurate enough: IC rounding gives 1.424–1.472 and the CVE route gives 1.430–1.452.
   - Applying a raw-proportion ratio to a residual is likely conservative. At municipality level the
     inflation is 3.39× for the proportion but 1.98× for the residual.
   - Model (expected-value) uncertainty is omitted: +0.30 pp SD, CI 3.09–8.27 (work 0.65–6.90).
   - Municipality clustering (11 clusters, Barranquilla 46 % and Soledad 25 % of weight, t with 10 df)
     gives CI 1.87–9.49. This is an upper bound, because large municipalities are probably
     self-representing strata.
   - Dwelling vs household clusters makes no difference.
   - The sign of the gap survives every method.
8. **Low: work-rank denominators** (`src/brecha.py:149`, `:158`). `n_dep` counts regions without a work
   share, so "15 of 23" (Nov) and "19 of 21" (Feb) are really 15 of 20 and 19 of 19 with valid data (my
   count; see `aei_atlantico.csv`).
9. **Low: undocumented estimation choices** (`src/brecha.py:50`, `:60-61`). `posic.fillna(0)` plus activity
   dummies is exactly collinear, and a ridge of 1e-3 resolves it silently. This is harmless: an
   equivalent non-collinear coding reproduces every gap within 0.001 pp.
10. **Low: AEI comparability.**
    - Product scope changed (Free+Pro vs Free+Pro+Max), and windows changed from one week to one month.
    - Privacy thresholds give 23, 21, 9 and 18 regions; the June release has no counts.
    - National coursework share swings 36 → 19 → 27 → 30 %, so cross-period comparisons of work share and
      ranks are confounded.
    - The binomial SEs (Nov 35.2 % ± 4.8, Feb 39.4 % ± 5.3) treat conversations as independent; clustering
      by user makes them too small.
    - `CO-not_classified` (0.45 % and 0.64 % of usage) is correctly dropped by the regex at
      `src/brecha.py:127`. `usage_pct` is the share of the national count (384/8,841 = 4.343 %).
11. **Info: robustness that holds** (`ataque_forma.csv`, `ataque_pool.csv`, `ataque_omitidas.csv`).
    - Functional form: logit with six interactions 5.64, LPM 5.66, gradient boosting 5.66, propensity
      reweighting 5.71.
    - Reference pools: 5.2–5.8 (8.3 against Caribbean departments only).
    - Adding utility stratum, ethnicity, household size, computer or home internet *raises* the gap to
      6.2–7.0, because Atlántico is poorer on these.

## 4. Deviations from the committed spec (§8)

- Population, predictors, variants A/B, leave-one-out scheme, work subpopulation, SE rule, rank direction,
  "third from bottom" threshold and AEI index all follow the spec. Region codes map correctly.
- Not in the spec but negligible: ridge 1e-3 and rank-deficient coding (finding 9).
- Not in the spec but negligible: the AEI education share uses ages 15–64 for "adultos" (`:120-123`);
  25–64 changes the ratios by under 0.01.
- Planned and silently dropped: plan §4.3 restricted the work measure to "ocupados que no estudian". §8
  only says "actividad principal trabajar"; working students cannot be excluded because ENTIC has no
  attendance item.
- Planned and silently dropped: plan §4.3 contrasted the work measure with Anthropic's published work
  percentage; it is done only by rank (as §8 says), not in level.
- Done but not specified: leave-one-out AEI fits for every department, where the spec asks only to
  exclude Atlántico. Same result for Atlántico.
- Decision rule §5: the result contradicts H1, which §5 says must be stated in the first line.

## 5. Strongest claim the evidence supports

> In ENTIC 2024, 23.9 % of Atlántico residents aged 15–64 reported using AI tools, 5.7 percentage points
> more than people with the same sex, age, education, zone, activity, occupational position and household
> income in the other 32 departments (95 % CI for sampling error 3.2–8.1; third of 33, plausible range
> second to sixth). The excess survives every model, reference group and added control tried. It is
> concentrated in Barranquilla and among 15–24-year-olds, it is specific to the AI item, and departmental
> deviations of this size are common in the survey, so part of it may be measurement. There is no sign
> that the excess is work-specific: among employed AI users, use for academic, professional or work tasks
> is at or below expectation, and Atlántico's Claude conversations are less work-oriented than Colombia's
> in all four periods.

## 6. Files

Code (run from `src/auditoria/` with `uv run --no-project --with pandas --with numpy --with statsmodels
--with openpyxl --with scikit-learn --with scipy python <script>`):

- `src/auditoria/comun.py`: loader and linearised SE.
- `src/auditoria/reproduce.py`: annex checks.
- `src/auditoria/brecha_reimpl.py`: from-scratch gap; chunks `uso_A`, `uso_B`, `uso_laboral_A`,
  `uso_laboral_B`, then `combinar`.
- `src/auditoria/incertidumbre.py`: SE checks.
- `src/auditoria/ataques.py`: sections `ruido`, `campo`, `forma`, `pool`, `omitidas`, `laboral`.
- `src/auditoria/aei_audit.py`: AEI checks.

Outputs in `results/auditoria/`:

- `reproduccion_anexo.csv`, `dane_margenes.csv`
- `brecha_reimpl.csv` (+ 4 chunk files)
- `incertidumbre_razones.csv`, `incertidumbre_atlantico.csv`
- `ataque_ruido.csv`, `ataque_campo.csv`, `ataque_campo_items.csv`, `ataque_forma.csv`,
  `ataque_pool.csv`, `ataque_omitidas.csv`, `ataque_laboral.csv`, `ataque_laboral_por_actividad.csv`
- `aei_atlantico.csv`, `aei_regiones.csv`
- `log_*.txt` (console output of each run)
