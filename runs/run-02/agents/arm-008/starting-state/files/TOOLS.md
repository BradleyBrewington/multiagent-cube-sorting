# Supplied sorting interfaces

Read SORTING_TOOLS.md, capabilities.json and ROBOT_RESOURCES.md before physical operations.
Use arm_status, arm_observe, arm_analyze, claim_arm, arm_execute and release_arm through the Pen.
The runtime supplies the robot environment with robot_resources, recording, calibrate_workspace,
NumPy, SciPy and OpenCV. The separate ik environment supplies Placo and the existing IK/FK modules.
Do not rebuild IK or install packages already supplied.

Within arm_execute, import robot_resources as r and use `with r.hardware() as bus:`.
The context manages recorder access and the hardware lock. `r.state(bus)` reads current state;
`r.move(bus, explicit_joint_targets, seconds, precision=True)` makes bounded joint movement.
Inspect returned precision.reached, residuals, current feedback and cameras. Kinematic success
does not prove collision clearance. Do not reset motor faults, expand joint limits or change gains.
Do not use automatic-recovery calibration routines during sorting.

The five-joint parking pose and empty gripper opening are in capabilities.json.
home_pose.json constrains only four joints and is insufficient for shared-area release.
The table reference is a nominal prior: final alignment and descents require current images.

`import recording` supplies start_recording(task), stop_recording(success, notes),
and request('status'). Declare arm_execute purpose accurately. Mark success only for the
declared task, not merely because a command returned. Diagnostic recordings are not grasp wins.
Use supplied geometry and projection helpers from ROBOT_RESOURCES.md in arm_analyze.
Private files belong to this run; do not assume an automatic fleet-wide publication process.
