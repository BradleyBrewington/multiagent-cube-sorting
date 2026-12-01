# Starting state

`preflight.jsonl` records measured motor state, calibration, readiness and hashes. `configuration.json` in the parent folder records the agent settings. `files/` contains only bytes matched to a launch-time hash; `recovery.json` lists coverage and missing files. Public credential redaction can change a recovered file; original hashes remain in the manifest.

No complete launch filesystem inventory was found for run 1. Only preflight-hash-matched files are recovered here. The collected workspace in the release is a later snapshot, not a proven pristine start.
