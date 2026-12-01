# Starting state

`preflight.jsonl` records measured motor state, calibration, readiness and hashes. `configuration.json` in the parent folder records the agent settings. `files/` contains only bytes matched to a launch-time hash; `recovery.json` lists coverage and missing files. Public credential redaction can change a recovered file; original hashes remain in the manifest.

The launch filesystem inventory is preserved in `launch-file-manifest.json`.
