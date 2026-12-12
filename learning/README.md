# Eligibility gate · offline prototype

Run from the project root with Python 3.9+:

```sh
python learning/gate.py learning/fixtures/candidates.json learning/fixtures/holdouts.json
python -B -m unittest discover -s learning -p 'test_*.py' -v
```

The fixtures are synthetic. This gate has no network client and does not open source links, read contribution bodies, configure training, spend money, or start a schedule. It only emits counts, fixed rejection codes, and a deterministic fingerprint of the accepted metadata and held-out registry. Counts per reason can overlap. Nonzero exit means malformed files or invalid/missing holdouts; quarantine rather than disregarding the error.

Candidate schema: opaque lowercase `id`, curator-managed lowercase `group` (paper, related study or topic family), canonical HTTPS `source`, lowercase hex `payload_sha256`, explicit JSON booleans `reviewed` and `training_opt_in`, and a `license` enum. Holdout entries contain `group` and `source`. Batch duplicates by ID, normalized source, or payload digest are rejected, not resolved arbitrarily. Matching a held-out group or its source is disqualifying even if a candidate ID differs.

Allowed enum values: `CC0-1.0`, `CC-BY-4.0` (attribution still required for reuse), and `PROJECT-CONSENTED` (record actual grant and rights in the reviewed intake ledger). This is not a legal determination and does not recognize `public domain` or other free text as authorization. Metadata must come from a trusted review ledger; flags self-asserted by contributors are not approval. URLs are validated by form only: no live public-access, ownership, license, alias or DNS proof. Dataset curation must map alternate publication URLs or paraphrases to the same held-out group; the dry run cannot infer that relation. Freeze a genuinely independent holdout set before intake, retain attestations privately, and check actual manifests and source licenses before any training pilot.
