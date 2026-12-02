# Provenance and limitations

Original local archives are retained unchanged. Public archives are assembled from those archives, local launch/operational records, and read-only retrieval of saved run 4/6 files from the archive server and stations. No robot movement or new experiment was initiated for this publication.

`provenance/source-inventory.json` lists original packages and their hashes. Release inventories list paths, sizes, and SHA-256 values of published files. `provenance/publication-audit.json` records credential screening and omissions. Original embedded archive manifests describe their original packages; newly added files and redactions are covered by the public release inventories.

Reasoning files contain saved provider `reasoning` records, usually short summaries with empty content arrays. They are not a reconstruction of unrecorded private internal reasoning. Provider events are retained so this can be checked. No synthetic reasoning was added.

Camera data consists of saved episodes and observations, not guaranteed continuous coverage. Composite videos hold the last available frame between observations. The reading-paced exploration edits pause the experiment timeline for message reading. These are derived presentations, not original real-time recordings. Source timestamps and frame indexes should be used for timing analyses.

Run 1's initial configuration was manually changed after launch. Run 2 ended incomplete. Run 3 ended with a parking fault on arm-008. Run 5 agreed on moving cubes in numeric temporal sequence rather than sorting their spatial row. Run 6 used the revised sorting prompt. Consult configurations and operational records for other differences (including runtime fixes and duration changes); these are not six identical controlled replicates.

All six principal runs use shared groupchat. Extra preliminary, failed-launch and interrupted-verification records are preserved separately in `data/original-chat-exports` and, where present, raw archives; they are not counted as extra principal runs.

Starting-state recovery uses exact original SHA-256 matches only. The full launch inventory is available for runs 2–6; run 1 recovery is partial. Later workspace snapshots are labeled as collected workspaces, never silently substituted for launch state.

Paths and timestamps inside historical records are preserved for provenance. Credentials and runtime capability configurations are excluded; no provider authentication stores or unrelated user files are included. The repository is a curated public export, not a whole-machine backup.

Run 4 and run 6 soccer-camera packages contain the saved timelapse and frame timestamp indexes; individual soccer-camera JPEGs were not part of those local exports. Per-arm top and wrist recordings were separately retrieved from station archives. The runtime used temporary provider homes; saved provider events are the retained reasoning source, rather than a claim that discarded temporary session files have been recovered.
