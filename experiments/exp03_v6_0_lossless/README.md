# Exp03 · V6.0 WP-6.2

From research/ with Python 3.12 and the private sibling archive/legacy-v1-v5, run

```sh
python -B experiments/exp03_v6_0_lossless/run.py --replace
```

The command verifies the private inputs against manifest.sha256. It builds the clean A–Z lexicon and writes it to the gitignored `data/dictionaries/clean_az_v6.json`. Then it writes `results/v6_0_lossless/lexicon_profile.json` (counts and hashes only) and runs the four profiles on Development and Validation. Prospective Hold-out records are dropped before tokenisation. One hash-chained ledger is written per profile. Each ledger is replayed, and a second run must be byte-identical. Ledgers are never overwritten: without `--replace` an existing ledger stops the run.

Live BECDA, when the local server runs: `--engine becda --becda-url http://127.0.0.1:8085 [--becda-key-env NAME] [--semantic-env NAME]`. The default run uses the open NullReferenceEngine and needs no network.

`*.jsonl` ledgers stay local (YELLOW sources, ADR-002). Their manifests and the aggregate metrics are public. Report: [EN](../../docs/en/v6-0-lossless-engine.md) · [TR](../../docs/tr/v6-0-lossless-engine.md).

Depo kökünden yukarıdaki komutla çalıştırın. Özel arşiv gereklidir. Kapalı test kayıtları tokenlara ayrılmadan atılır. Her profil için bir defter yazılır, yeniden oynatılır ve ikinci koşuyla bayt düzeyinde karşılaştırılır. Defterler ve sözlük yerelde kalır; manifestler ve toplu ölçütler kamusaldır.
