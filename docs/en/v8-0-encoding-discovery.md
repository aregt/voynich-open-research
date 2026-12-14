# V8.0 | Exp07 | Which encodings approach v101 structure?

Gate 3.2 awaits independent review. [Preregistration](../../hypotheses/H8.0-encoding-discovery.md)
463afa0 on 22647e2. Four languages and 14 DR-004-inspired mechanisms give 56 cells.
**No cell met every band.** The fixed implementations failed the joint criterion.
Other parameters, historical use and language identity remain open.

## Proximity and information loss

Lower mean distance across languages indicates closer agreement. Development (D)
alone determined rank. Validation (V) did not change the shortlist.

|Mechanism|D|V|D range across languages|
|---|---:|---:|---:|
|M03 consonant skeleton|1.894|2.209|1.493–2.527|
|M12 merger and ending|2.011|2.028|1.791–2.142|
|M05 front/back split|2.108|2.192|1.988–2.376|
|M01 and M02|2.207|2.227|2.097–2.346|
|M08 letter pairs|3.070|3.192|3.048–3.095|
|M06B_hom|3.396|3.552|3.336–3.440|
|H-V8|3.883|4.156|3.865–3.911|

Latin M03 came closest on D (1.493). Latin M12 had the smallest V distance
(1.710), an exploratory observation. Latin M03 still missed spaced entropy
(3.118 vs 2.644), mean length (3.545 vs 4.302) and order violations
(0.256 vs 0.158). M03 ambiguous outputs accounted for 39.60% of Turkish,
41.84% of Latin, 58.42% of Italian and 53.48% of Finnish occurrences.
M12 rates were 0.88%, 7.44%, 17.52% and 1.58% respectively. Given unit
boundaries, eight inverse controls recovered all 198,870 units. M08 recovers
pairs but loses word boundaries. Pooled D+V uniqueness and conditional entropy
cannot establish unrestricted decoding on unseen text.

M08, M06B_hom and H-V8 clustered the languages tightly but far from target.
Turkish had the smallest D distance in each of these three. One sample per
language and different genres preclude attributing small differences to language.
M06B_hom reached 1.998–2.140 bits within tokens on D, near its design goal.
Measured v101 entropy was 2.712. Length SD was 1.112–1.128 against 1.648,
and lag-two MI was 2.431–2.439 bits against 0.713. The template introduced
excess dependence between nonadjacent signs.

## Methods and limitations

[Rights and sources](../../data/manifests/green_corpora.json) document the Turkish
Constitution (statutory free use under Law 5846 art. 31) and Project Gutenberg
public-domain texts by Caesar, Manzoni and Kivi. NFC, Turkish I handling,
lowercase, alphabetic runs. Split the first 5,000 words per language into
4,000/1,000 before encoding. Latin and Italian are related. The design does
not assume four independent families. Tables fit D only. A common spelling
proxy treats y as a vowel, each written vowel as a nucleus and the last
intervening consonant as the next onset. The top twelve final bigrams proxy
inflection. These [simulations](../../src/voynich/encodings/catalog.py) simplify
historical systems. Fanqie parts use frequency-ranked base-eight digits with
literal escapes for unseen parts. A fixed position hash selects homophones.
No tuning followed measurement.

The pinned Exp05 v101 reader routed 2,838/686 records and 24,088/6,123 tokens
through HoldoutGuard.permitted_lines. It excluded 962 bodies in 11 groups.
116v is outside the lock and unknown pages abort. All layers in physical
order, artificial lines of ten tokens for recurrence. Output counts and
alphabet sizes vary, affecting finite-sample bias especially for MI.
[Scoring](../../experiments/exp07_v8_0_encodings/metrics.py) divides deviations
by registered half-widths, averages squares within each group then across
seven groups and takes the square root. All twelve bands must hold on both
splits. Order violations use approximate net wins and adjacent improvements.
Bands are practical tolerances. Zero bits with zero pairs means no support.

## Structural discrimination

One tenant for each language and shortlisted mechanism. First 4,000 D and
1,000 V tokens per class. Synthetic partners borrow only the permitted routing
coordinate. A seeded hash orders each pair. Fields encode length, distinct
count, repetition pattern, edge equality, adjacent repeats and edge counts.
Prediction requests omit labels. The same v101 examples recur across 12 tasks.

|Engine|Scored / 24,000|Correct among scored|Abstained|Errors|
|---|---:|---:|---:|---:|
|NullReferenceEngine|2,247|2,142|21,753|0|
|[BECDA](https://becda.com) HTTP v2|1,802|1,606|22,198|0|

BECDA scored 241/12,000 real and 1,561/12,000 synthetic examples. Accuracy
of 89.12% applies only to those selected predictions. No task with either
engine met 80% coverage in both classes. **No hardest candidate can be named.**
Low coverage alone does not demonstrate resemblance.

## Reproduction

Use Python 3.12 and the private ADR-001 archive. The last command is optional.
Provision twelve empty tenants on a deterministic service with neural scoring
disabled and supply BECDA_API_KEY locally. IDs follow vy6-v80-{language}-{profile}-{run}.
Use a fresh ID and a new external ledger directory each time.

~~~sh
python -B scripts/fetch_green_corpora.py
python -B experiments/exp07_v8_0_encodings/run.py
python -B -m unittest discover -s tests
python -B experiments/exp07_v8_0_encodings/run.py --engine becda --becda-url http://127.0.0.1:8085 --run-id audit01 --ledgers ../private-audit01
~~~

The [matrix](../../results/v8_0_encodings/encoding_matrix.csv),
[ranking](../../results/v8_0_encodings/joint_criteria_ranking.csv),
[decoding](../../results/v8_0_encodings/decodability.csv) and
[offline summary](../../results/v8_0_encodings/summary.json) reproduced byte for byte.
[Live A](../../results/v8_0_encodings/live/exp07a.json) and
[live B](../../results/v8_0_encodings/live/exp07b.json) used separate empty
stores on port 8086. Every call replayed exactly. The three CSVs matched.
Only raw tenant IDs differed across 24,000 predictions, so live ledger and
summary hashes differ. Private ledgers stay local. Aggregate hashes alone
cannot provide independent live verification.
