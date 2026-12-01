# Four-arm sorting tools

Use the supplied tools; do not rebuild IK or install duplicate libraries.
The operator has checked empty-gripper movement and parking on all four arms. Live admission still verifies the accepted configuration, fresh cameras, motor health and parking. This acceptance supports one arm moving at a time with visual feedback; it is not a collision-free certificate for arbitrary trajectories.

## Read and observe

Use `arm_files` to read `capabilities.json`, `ROBOT_RESOURCES.md`, and `robot_geometry.json` for your assigned arm. Use `arm_status` for current normalized joints, intersected operating limits, torque and fault flags. Angular joints use degrees; the gripper uses percent. `arm_observe` supplies current top and wrist camera images.

## Calculate without moving

Use `arm_analyze` with environment `robot` for robot_resources, geometry, NumPy, SciPy and OpenCV/ArUco. Use environment `ik` for the supplied Placo IK/FK modules. Analysis has no hardware or network access, and can run while a peer owns the shared area.

For position-and-tool-axis IK, pass the five angular joints and their limits from a fresh `arm_status` result as `q` and `bounds`:

```python
import robot_resources as r
T = r.tool_pose(q)
result = r.solve(T[:3, 3], T[:3, 2], q, bounds)
print(result)
```

The example is a numerical round trip, not a movement. For a real target, replace position with a measured base-frame position in metres and axis with a unit direction. Check `usable_kinematically`, position and axis residuals. A successful solution is not collision clearance. Planning helpers exist, but a commissioned collision model is currently absent.

## Geometry

Each arm has its own calibration and joint limits. Do not copy another arm's hardware profile. All four have supplied aperture directions; arm3's direction was restored from its own jaw observations and checked against the current view. Arm4's camera pose was refitted on November 18. Read each profile's validation and limitations.

Projection is a coarse localization aid. Use current top and wrist images for final alignment; nominal FK, manual image labels and load-dependent joint deflection have visible error. The table heights remain nominal priors, not contact measurements. Do not descend blindly to a nominal table coordinate. Use bounded, visually checked steps and stop on contact, tracking error or faults. No opening-dependent midpoint model or shared table transform is commissioned.

Use the supplied fixed-tip reference and measured aperture axis where available. Consult the tool documentation before converting between tip, contact and jaw midpoint coordinates.

## Coordinate and coordinate with peers

Base frames are distinct: name them `arm-003/base_link`, `arm-004/base_link`, `arm-008/base_link`, or `arm-009/base_link`. A position in one arm's base frame is not a position in another. Only use a common table frame after its transform has been measured and accepted.

Use `shared_scene` to read the current revision before updating an object. Include numbered cube identity, coordinate frame, observation time and image evidence; the ledger records agent claims, not independently verified facts. If the revision changed, reread and reconcile before retrying. Use `send_message` for concise peer handoffs.

## Physical sequence after acceptance

All four arms share the exclusive `sorting-table` area. Claim your arm before a physical sequence. Only one agent may move in the area at a time; other agents can observe and calculate. Keep ownership across all calls until the arm is back at its accepted five-joint parking pose and empty gripper opening. Then release it. A failed operation, timeout or service restart does not automatically release the occupied area.

Use the supplied recording and bounded movement helpers documented in ROBOT_RESOURCES.md. Reobserve the scene and recheck current feedback immediately before movement. Respect operating limits, fault flags and current scene obstacles. If ownership is retained or a physical check fails, stop and report the evidence; do not bypass the hold.

Read `parking_joints_deg` and `parking_gripper_percent` from `capabilities.json`. Use the supplied `robot_resources.move(..., precision=True)` for the final empty parking adjustment after a visually checked return path. Inspect its `precision.reached` result and current feedback. The parked pose uses all five angular joints and an empty gripper at 50 percent. Do not call a home helper that leaves wrist roll unconstrained and assume release will succeed. Arm4 showed greater load-dependent error while fully extended; retract in stages rather than repeatedly pursuing a failing extended target.
