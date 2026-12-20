# V12.1 / Exp15 — Contextual Word-Boundary Arbiter: Live BECDA vs. Open Deterministic Reference Engine

- **Preregistration:** [H12.1-becda-boundary-arbiter.md](../../hypotheses/H12.1-becda-boundary-arbiter.md) (Commit `050c251`, SHA-256 `07aef97d6d12d6a7767ec81b299d32b0f259ead443e5c9f0a540f3b082c9ff62`, untouched in Commit 2)
- **Branch:** `v12.1-becda-boundary-arbiter` (from `main` `3f68ea2`, tag `v12.0.0`)
- **Fixed seed & decision date:** `20261225` (`199` within-line edge-MI permutations and `199` matched-count random-merge permutations, `p_min = 0.005`)
- **Data isolation:** Two-stage byte-level parsing (`HoldoutGuard` + `ivtff.permitted_lines`). Stage 1 decoded only `Development` (`31` physical groups, `2,646` `P`-layer lines) and froze all PMI tables, V12.0 `R1_pmi17` rules, `T1`/`T2` training datasets, and `OpenContextualArbiter` weights (`freeze_sha256 = 837da2abda75e57f5dd4cf74cb7322d30f037c98766d8bfa087cca093b20562a`) while leaving `926` `Validation`, `1,126` `Prospective Hold-out`, and `1` `f116v` loci undecoded. Stage 2 decoded only `Validation` (`10` physical groups, `622` `P`-layer lines, `4,705` real adjacent pairs and `4,705` within-line shuffled pairs). `holdout_access = []`.
- **Published artifacts:** [summary.json](../../results/v12_1_becda_boundary/summary.json), [metrics.csv](../../results/v12_1_becda_boundary/metrics.csv) (clean-clone offline mode), and [live_becda_summary.json](../../results/v12_1_becda_boundary/live_becda_summary.json) (sanitized live pure-deterministic BECDA mode with Record–Replay digests; local JSONL ledgers and keys remain strictly outside the repository).

## Executive Summary

1. **Task T1 (`T1_internal_split` — Are Voynich Spaces Random Word-Internal Cuts?):**
   - **Verdict (both engines agree):** **`T1_SPACES_DISTINCT_FROM_RANDOM_SPLITS`**.
   - Trained on `8,000` balanced Development examples (`4,000` real word-internal splits `len >= 4`, `k in [2..len-2]` vs. `4,000` independent word pairs across distinct lines) with `12` pure phonotactic/context features (no `mseen` leakage), **both** `OpenContextualArbiter` (`3.97%` real merge rate at `B_full`, `15.65%` `Delta_I_edge` reduction) and **Live BECDA** (`4.17%` real merge rate at `B_full`, `12.71%` reduction) rejected `~96%` of real Validation word boundaries as `SEPARATE`. Voynich spaces are **not** generic random mid-word cuts.
2. **Task T2 (`T2_contextual_bond` — Contextual Selective Abstention on High-Contrast Edge Bonds):**
   - Trained strictly on Development's `4,629` high-contrast adjacent pairs (`1,519` strong-bond `MERGE`, `3,110` repulsion/neutral `SEPARATE`; `15,221` ambiguous pairs omitted):
   - **Open Deterministic Reference Engine (`OpenContextualArbiter`, `--mode offline`):** **`PARTIAL_CONTEXTUAL_PASS`**.
     - Exceeded V12.0 `R1_pmi17` (`43.07%` reduction) in raw `Delta_I_edge` elimination at all three gates: `52.32%` (`B_strict`), `55.02%` (`B_balanced`), and `56.40%` (`B_full`), all `reduction_perm_p = 0.005` (`C2` and `C3` PASS).
     - However, its `B_strict` real-to-shuffled selectivity reached **`2.08x`** (`411` real vs. `198` shuffled), falling short of both the `3.0x` preregistered strict target (`C1 = False`) and `R1_pmi17`'s `2.34x` selectivity (`unit_efficiency = 5.99` vs. `R1_pmi17`'s `6.62`).
   - **Live Pure-Deterministic BECDA (`becda-http-v2`, `allow_semantic=False`, `--mode live-becda`, Record–Replay verified `100%`, `0` errors):** **`H0_RETAINED`** (under preregistered numeric confidence thresholds).
     - At `B_full`, Live BECDA achieved the largest `Delta_I_edge` reduction of any model tested: **`62.77%`** (`+0.1459` -> `+0.0543` bits, `480` applied merges vs. `8.80%` matched-count random mean, `reduction_perm_p = 0.005`, selectivity `1.50x`, `unit_efficiency = 5.24`; `C2` and `C3` PASS).
     - At `B_strict >= 0.90` and `B_balanced >= 0.75`, pure-deterministic BECDA (`allow_semantic=False`, semantic layer switched off) returned a conservative flat numeric `confidence = 0.50` across all `9,410` Validation records (`gate_abstention_rate = 100.0%`, `0` merges), failing `C1` and producing the formal preregistered verdict `H0_RETAINED`.
     - **Non-confirmatory diagnostic finding (native BECDA routing):** Pure-deterministic BECDA expressed its selective abstention through its native `route` (`known_pattern` vs. `ask_human`), abstaining natively on **`96.47%`** of real Validation pairs (`4,539 / 4,705`) and **`97.34%`** of shuffled pairs (`4,580 / 4,705`). Among non-abstaining `known_pattern` decisions, Live BECDA proposed **`86` real merges vs. `24` shuffled merges** — a **`3.58x`** native real-to-shuffled selectivity (`16` vs. `5` = `3.20x` on T1 at `0.34%` rate), outperforming both `R1_pmi17` (`2.34x`) and `OpenContextualArbiter` (`2.08x`). Because this metric uses BECDA's native route rather than the preregistered numeric `>= 0.90` threshold, it is reported strictly as a diagnostic finding without altering the formal `H0_RETAINED` verdict.

---

## Validation Results (`10` Groups, `622` `P`-Layer Lines, `4,705` Adjacent Pairs)

### Baselines (`R0_raw` and V12.0 `R1_pmi17`)

| Representation | Real Proposed | Shuf Proposed | Applied | Real Rate | Selectivity | `Delta_I_edge` (bits) | Reduction | Rand Mean Red | `unit_eff` | `red_perm_p` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `R0_raw` | 0 | 0 | 0 | 0.00% | — | +0.1459 | +0.00% | +0.00% | 0.00 | 0.0050\* |
| `R1_pmi17` (17 rules) | 306 | 131 | 276 | 6.50% | 2.34x | +0.0831 | +43.07% | +7.64% | 6.62 | 0.0050 |

\* *`R0_raw` reports `edge_mi_perm_p = 0.0050` (`I_obs = 0.1887`, `I_shuf = 0.0428` bits; slight `0.0003`-bit difference from V12.0's `+0.1462` reflects independent seed `20261225` shuffle draws on identical `I_obs = 0.188700`).*

### Open Deterministic Reference Engine (`OpenContextualArbiter`, `--mode offline`)

| Task | Gate | Thresh | Real Proposed | Shuf Proposed | Applied | Real Rate | Selectivity | Gate Abst. | `Delta_I_edge` (bits) | Reduction | Rand Mean Red | `unit_eff` | `red_perm_p` | Verdict |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `T1_internal_split` | `B_strict` | 0.90 | 30 | 20 | 30 | 0.64% | 1.50x | 14.50% | +0.1414 | +3.07% | +0.33% | 4.81 | 0.0050 | `T1_SPACES_DISTINCT_FROM_RANDOM_SPLITS` |
| `T1_internal_split` | `B_balanced` | 0.75 | 78 | 45 | 75 | 1.66% | 1.73x | 6.50% | +0.1365 | +6.42% | +0.49% | 3.87 | 0.0050 | `T1_SPACES_DISTINCT_FROM_RANDOM_SPLITS` |
| `T1_internal_split` | `B_full` | 0.00 | 187 | 112 | 171 | 3.97% | 1.67x | 0.00% | +0.1231 | +15.65% | +1.38% | 3.94 | 0.0050 | `T1_SPACES_DISTINCT_FROM_RANDOM_SPLITS` |
| `T2_contextual_bond` | `B_strict` | 0.90 | 411 | 198 | 368 | 8.74% | 2.08x | 8.69% | +0.0696 | +52.32% | +8.20% | 5.99 | 0.0050 | `PARTIAL_CONTEXTUAL_PASS` |
| `T2_contextual_bond` | `B_balanced` | 0.75 | 503 | 283 | 448 | 10.69% | 1.78x | 2.51% | +0.0656 | +55.02% | +9.44% | 5.15 | 0.0050 | `PARTIAL_CONTEXTUAL_PASS` |
| `T2_contextual_bond` | `B_full` | 0.00 | 551 | 359 | 487 | 11.71% | 1.53x | 0.00% | +0.0636 | +56.40% | +9.76% | 4.82 | 0.0050 | `PARTIAL_CONTEXTUAL_PASS` |

### Live Pure-Deterministic BECDA (`becda-http-v2`, `allow_semantic=False`, `--mode live-becda`)

| Task | Gate | Thresh | Real Proposed | Shuf Proposed | Applied | Real Rate | Selectivity | Gate Abst. | `Delta_I_edge` (bits) | Reduction | Rand Mean Red | `unit_eff` | `red_perm_p` | Verdict |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `T1_internal_split` | `B_strict` | 0.90 | 0 | 0 | 0 | 0.00% | — | 100.00% | +0.1463 | -0.27% | +0.00% | 0.00 | 1.0000 | `T1_SPACES_DISTINCT_FROM_RANDOM_SPLITS` |
| `T1_internal_split` | `B_balanced` | 0.75 | 0 | 0 | 0 | 0.00% | — | 100.00% | +0.1460 | -0.06% | +0.00% | 0.00 | 1.0000 | `T1_SPACES_DISTINCT_FROM_RANDOM_SPLITS` |
| `T1_internal_split` | `B_full` | 0.00 | 196 | 118 | 183 | 4.17% | 1.66x | 0.00% | +0.1274 | +12.71% | +1.74% | 3.05 | 0.0050 | `T1_SPACES_DISTINCT_FROM_RANDOM_SPLITS` |
| `T2_contextual_bond` | `B_strict` | 0.90 | 0 | 0 | 0 | 0.00% | — | 100.00% | +0.1457 | +0.11% | +0.00% | 0.00 | 1.0000 | `H0_RETAINED` |
| `T2_contextual_bond` | `B_balanced` | 0.75 | 0 | 0 | 0 | 0.00% | — | 100.00% | +0.1459 | -0.02% | +0.00% | 0.00 | 1.0000 | `H0_RETAINED` |
| `T2_contextual_bond` | `B_full` | 0.00 | 564 | 376 | 480 | 11.99% | 1.50x | 0.00% | +0.0543 | +62.77% | +8.80% | 5.24 | 0.0050 | `H0_RETAINED` |

### Diagnostic Native BECDA Routing Summary (Non-Confirmatory)

| Task | Clean Tenant | Train Obs | Val Records | Real `ask_human` (Abst.) | Real `known_pattern` (`MERGE` / `SEPARATE`) | Shuf `known_pattern` (`MERGE` / `SEPARATE`) | Native Merge Selectivity | Replay Verified | Ledger SHA-256 |
|---|---|---:|---:|---:|---|---|---:|---|---|
| `T1_internal_split` | `v12-overnight-claude-lab01` | 8,000 | 9,410 | 4,546 (96.62%) | 159 (`16` / `143`) | 127 (`5` / `122`) | 3.20x | Yes (`0` errors) | `3c0609e8f33981e88fea12ea3f688b27cb7de7d5995e9faeff93f5eec53a4d5c` |
| `T2_contextual_bond` | `v12-2-reading-arbiter-live02` | 4,629 | 9,410 | 4,539 (96.47%) | 166 (`86` / `80`) | 125 (`24` / `101`) | **3.58x** | Yes (`0` errors) | `5ab0d1fe53236a8bdbd812d62fdbaef45ff15310124d4a79ccb1f3c2ce42337b` |

---

## Scientific Interpretation & Next Steps

1. **Not generic mid-word cuts:** Both engines confirm on unseen Validation (`T1_SPACES_DISTINCT_FROM_RANDOM_SPLITS`) that ~96% of Voynich spaces do not resemble random word-internal splits (`len >= 4`, `k in [2..len-2]`).
2. **Real contextual edge coupling extends beyond the 17 static PMI rules:** Both contextual engines eliminated substantially more Validation `Delta_I_edge` (`52.32%–56.40%` offline; `62.77%` live BECDA `B_full`, `p = 0.005`) than V12.0 `R1_pmi17` (`43.07%`), beating matched-count random merges (`7.64%–9.76%`) by a wide margin (`p = 0.005`).
3. **Why neither engine cleared full `S2_SELECTIVE_BOND_PASS` under `H12.1`:**
   - The additive logistic reference (`OpenContextualArbiter`) traded selectivity (`2.08x < 3.0x`) for coverage at `B_strict` (`8.74%` merge rate vs. `R1_pmi17`'s `6.50%`), yielding **`PARTIAL_CONTEXTUAL_PASS`**.
   - Live pure-deterministic BECDA abstained natively at `96.47%` and achieved `3.58x` selectivity on its native `known_pattern` route, but because pure-deterministic BECDA caps its numeric `confidence` field at `0.50`, it triggered `100%` abstention on the preregistered `>= 0.90` / `>= 0.75` numeric gates (`H0_RETAINED`). Future BECDA preregistrations (`V12.2+`) should gate directly on BECDA's native routing contract (`confident` / `known_pattern` vs. `ABSTAIN`) rather than logistic probability cutoffs.

## Reproduction

```bash
# Clean-clone deterministic offline reproduction (byte-identical across PYTHONHASHSEED 11 and 99)
python -B experiments/exp15_v12_1_becda_boundary/run.py --mode offline

# Verification suite
python -B -m unittest tests/test_v12_1_becda_boundary.py
```
