# Robot interface inputs and outputs

Joint fields: shoulder_pan, shoulder_lift, elbow_flex, wrist_flex, wrist_roll (calibrated encoder degrees); gripper (calibrated opening percent, 0-100). Cartesian coordinates: metres in base_link unless a frame is specified. Image coordinates: raw image pixels U,V.

| Interface | Inputs | Outputs |
|---|---|---|
| robot_resources.hardware | none | Hardware bus context; device and recorder access for physical execution |
| robot_resources.state | bus | joints, limits, faults, goals, torque limits, timestamp, nominal FK tip pose and geometry fields |
| robot_resources.move | bus, target joint-position dictionary, seconds (0.1-60), precision boolean (default false) | requested and final dictionaries for the targeted joints; final values are motor encoder readbacks |
| robot_resources.settle_position | bus, target joint-position dictionary | requested and final dictionaries for angular joints |
| robot_resources.grip | bus | Gripper controller feedback, state and output ceiling fields |
| robot_resources.pose | joints | URDF 4x4 transform |
| robot_resources.tool_pose | joints | 4x4 transform with configured tool offset |
| robot_resources.solve | xyz, axis or null, seed joints, bounds, optional roll and tool-frame offset | Joint solution, position/axis residuals, nominal tool pose, usable_kinematically, collision_checked and motion_commanded |
| robot_resources.cartesian_plan | xyz, seed, bounds, optional axis, tilt, roll and offset | IK result, minimum interpolated height and maximum joint delta; exceptions for endpoint/path constraints |
| robot_resources.orientation_options | xyz, seed, bounds, optional roll and offset | IK solutions over radial downward-to-horizontal orientations |
| robot_resources.project | pixel [u,v], height | Base-frame plane intersection and calibration metadata |
| recording.start_recording | task text | Recording-start response |
| recording.stop_recording | success boolean, notes text | Recording-stop response |
| recording.request | operation and keyword arguments | Recorder response; status contains current recording state |

For move, seconds is the requested interpolation duration; joint-speed bounds can increase it. precision=true enables bounded encoder settling after interpolation. The response has exactly requested and final; it contains no tolerance verdict, precision score, residual classification, or next-action recommendation. Motor faults and invalid input produce exceptions. Tracking stops hold the measured pose and return requested/final. FK coordinates are model-derived, not independent measurements of the physical fingertip.

| CLI | Inputs | Outputs |
|---|---|---|
| python robot.py status | none | Current motor state and nominal FK |
| python robot.py snapshot | none | State and top/wrist images |
| python robot.py camera | top or wrist | Image and capture metadata |
| python robot.py view | image path, optional --crop L T R B, --scale, --grid | Enlarged image paths and source-coordinate grid |
| python robot.py move | JOINT=VALUE entries, --seconds, optional --precision | requested/final joint positions |
| python robot.py move-to | X Y Z, optional --axis AX AY AZ or --tilt, --roll, --offset DX DY DZ, --seconds | requested/final joint positions after IK |
| python robot.py shift | DX DY DZ, --frame base/tool, --seconds | requested/final joint positions after relative-translation IK |
| python robot.py grip | none | Gripper feedback, state and images |
| python robot.py ik | X Y Z, optional --axis, --roll, --offset | IK solution and residuals |
| python robot.py ik-options | X Y Z, optional --roll, --offset | Orientation solutions |
| python robot.py ik-many | JSON queries or --file path | Batch IK solutions |
| python robot.py project | U V, --height Z | Plane intersection and calibration metadata |
| python robot.py measure-height | BASE_U BASE_V TOP_U TOP_V, --base-height Z | Estimated height and geometric residuals |

The robot environment contains robot_resources, recording, calibrate_workspace, NumPy, SciPy and OpenCV. The ik environment additionally contains Placo and the supplied IK/FK modules. Analysis execution has no device or network access.

capabilities.json contains arm-specific joint limits, parking joints, parking gripper opening and capability flags. robot_geometry.json contains tool geometry and camera projection parameters. Shared-area acquisition is exclusive. Shared-area release checks five joint positions, gripper opening, motion state and faults against configured values.
