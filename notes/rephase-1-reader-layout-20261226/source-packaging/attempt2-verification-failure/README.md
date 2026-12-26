# Continuation attempt 2 read-only verification failure (preserved)

- Attempt 2 performed only read-only GEN checks against preserved tree `5f9af9a3610f9cf789794ea34f002fe74e2460a8`; no workspace/packet/runtime mutation had occurred before the operator assertion stopped it.
- Repair pass used operator `git diff --raw` output without `--full-index`; Git abbreviated the raw OIDs to 7 characters, while the checker compared them to full 40-character manifest OIDs.
- Result: operator assertion failed while validating raw diff OIDs. This was a verification-script bug, not a source/GEN/object failure; no restaging, patch apply, or new copy occurred in attempt 2.
- Raw outputs of the failed read-only command are preserved under `raw/`; the original scratch remains `/tmp/opencode/reader-layout-packaging-20261226T082432Z/`.
- Next operation omits the failed raw-diff check entirely; target tree verification (32248 union entries, 782 expected rows, no outside path differs) and path/mode/OID derivation remain authoritative.
