# Exp02 · V5.3

From research/ with Python 3.12 and the private sibling archive/legacy-v1-v5, run

```sh
python -B experiments/exp02_v5_3_alphabet_audit/run.py
```

The command verifies private inputs against manifest.sha256 and reconstructs the split in memory against the committed CSV and pin. It writes only aggregate results to results/v5_3_alphabet/. No network, PDF parser or randomness is needed. The PDF comparison in audit.py is a manual review of pages 3–5, not an automated glyph recognition result. The common-sign reference is transcribed from the frequency flags linked in the reports.

For the full suite run `python -B -m unittest discover -s tests -v`. V5.2 replay requires the private inputs. Check for a clean results diff after rerunning. Observe [ADR-001](../../docs/decisions/ADR-001-scientific-governance-and-data-splits.md) access limits after activation.

Depo kökünden yukarıdaki komutla çalıştırın. Özel arşiv gereklidir. Kilit bellekte tekrar kurulur ve karşılaştırılır. Yalnız toplu ölçümler yazılır. PDF karşılaştırması elle yapılmıştır. Etkinleştirme sonrasında ADR-001 erişim sınırları geçerlidir.
