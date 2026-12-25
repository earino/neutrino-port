# Neutrino-2 porting companion

**Edition @VERSION@** · [Publication](@SITE@) · [Source](@REPO@)

Start with `COMPANION.md` in any text editor or attach just that file to your assistant. Ask for a tour, bring a specific question or test a new architecture. The reader chooses the pace and grants permissions separately.

For selective use, `notes/` holds the same chapters as the single file. Start with `01`, use `05` and `06` for a port and `11` to audit sources. `article.md` is the short essay. `evidence/README.md` describes the public-safe tables. `manifest.json` lists paths, byte counts, SHA-256 digests and the pinned project revision. Inspect the scripts before running them. From this directory, with Python 3.10 or later:

```sh
python3 examples/probes.py
python3 examples/recount.py
```

The first demonstrates failure modes on toy inputs. The second recalculates the reported timings and agreement count. Neither downloads data, runs a model or executes generated text. No account or internet access is required. The optional skill is a separate download from the publication. No model files or licenses for third-party inputs are bundled.
