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

## Additional function interfaces

| Function | Inputs | Output fields / type |
|---|---|---|
| robot_geometry.rigid_transform | matrix, source, target | matrix, source, target, units |
| robot_geometry.invert_transform | transform | Return value; exceptions for invalid input or execution errors |
| robot_geometry.compose_transforms | outer, inner | Return value; exceptions for invalid input or execution errors |
| robot_geometry.transform_point | transform, xyz_m, frame | frame, xyz_m |
| robot_geometry.profile_frames | profile, T_base_urdf=None | Return value; exceptions for invalid input or execution errors |
| robot_geometry.capability_report | profile | Return value; exceptions for invalid input or execution errors |
| robot_geometry.aperture_midpoint | profile, opening_percent | absolute_position_uncertainty_m, available, frame, method, motion_commanded, offset_from_reference_tool_m, opening_percent, provenance, reason |
| robot_geometry.parallel_contact_offset | profile, separation_m | contact_or_reachability_verified, contact_span_m, frame, jaw_opening_percent, motion_commanded, note, offset_tool_m, reference, span_is_caller_supplied |
| robot_geometry.project_pixel | profile, pixel_uv, plane_z_m, pixel_sigma_px=0.0 | absolute_position_uncertainty_m, frame, height_is_caller_supplied, motion_commanded, pixel_noise_covariance_m2, plane_z_m, uncertainty_excludes, xyz_m |
| robot_geometry.feature_alignment | observed_uv, target_uv, jacobian_px_per_m, max_step_m, *, axis_names, frame, damping=0.0, max_condition=1000.0 | delta_m, error_before_px, predicted_error_after_px, reason, requires_fresh_observation_and_path_validation, step_clipped, usable |
| robot_geometry.fit_tool_point | profile, views, *, max_condition=1000.0, max_error_px=5.0, max_offset_m=0.2 | available, offset_from_reference_tool_m, reason |
| robot_camera.camera_jacobian | profile, pixel_uv, plane_z_m, *, axis_names, frame='base_link', pixel_sigma_px=0.0, height_sigma_m=0.0, max_condition=1000.0 | absolute_position_uncertainty_m, assumptions, axis_names, collision_checked, condition, frame, height_sigma_m, jacobian_px_per_m, max_condition, motion_commanded, pixel_sigma_px, pixel_uv, plane_height_is_caller_supplied, plane_z_m, point_covariance_m2, point_height_derivative_m_per_m, point_xyz_m, rank, reason, reprojection_error_px, requires_fresh_observation_and_path_validation, singular_values_px_per_m, uncertainty_excludes, usable |
| robot_planning.plan_approach | start_joints, waypoints_xyz_m, axes, bounds, *, solver, pose, collision_check=None, collision_model=None, position_tolerance_m=0.003, axis_tolerance_deg=5.0, max_joint_step_deg=1.0, max_cartesian_step_m=0.005, max_joint_segment_deg=15.0, max_samples=10000, link_sweep_bound=None, max_link_sweep_m=0.005, timeout_s=10.0, execution_tolerance_deg=None, joint_space_transit=False, max_transit_joint_delta_deg=180.0 | Return value; exceptions for invalid input or execution errors |
| robot_planning.resource_callbacks | resources | axis, point |
| robot_planning.plan_target | start_joints, target_xyz_m, approach_direction, clearance_m, axes, bounds, **options | Return value; exceptions for invalid input or execution errors |
| robot_motion.plan_to | resources, state, target_xyz_m, approach_direction, clearance_m, *, collision_config, axes=None, tilts_deg=None, roll_deg=None, offset_m=None | axis, missing_review, point, reason |
| trajectory_execution.validate_trajectory | waypoints, bounds, max_speed | Return value; exceptions for invalid input or execution errors |
| trajectory_execution.time_parameterize | joint_path, max_speed, minimum_segment_s=0.05 | Return value; exceptions for invalid input or execution errors |
| trajectory_execution.identity | value | Return value; exceptions for invalid input or execution errors |
| trajectory_execution.bounded_transport | bus, *, io_timeout_s=0.1, clock=time.monotonic, sleep=time.sleep | Return value; exceptions for invalid input or execution errors |
| trajectory_execution.prepare_execution | plan, profile_sha256, *, max_speed, bounds | payload, sha256 |
| trajectory_execution.execute_prepared | bus, envelope, *, current_profile_sha256, authorize, **kwargs | Return value; exceptions for invalid input or execution errors |
| trajectory_execution.execute_station_plan | bus, envelope, *, lease_valid, profile_path, tracking_tolerance, final_tolerance, timeout_s, feedback=None | Return value; exceptions for invalid input or execution errors |
| trajectory_execution.validate_execution_budget | plan, tracking_tolerance, final_tolerance | maximum_modeled_surface_deviation_m, reserved_tracking_margin_m |
| trajectory_execution.execute_trajectory | bus, waypoints, bounds, *, max_speed, tracking_tolerance, final_tolerance, timeout_s, read_faults, authorize, period_s=0.05, settle_s=0.5, feedback=None, clock=time.monotonic, sleep=time.sleep | Return value; exceptions for invalid input or execution errors |
| trajectory_execution.classify_contact | samples, *, closed_position, closed_tolerance, contact_effort, stable_samples=3, stationary_tolerance=None | outcome, reason |
| trajectory_execution.controller_contact_outcome | controller, error=None | Return value; exceptions for invalid input or execution errors |
| robot_collision.segment_distance | a, b, c, d | Return value; exceptions for invalid input or execution errors |
| robot_collision.resource_capsules | resources, radii_m, tool_capsules | Return value; exceptions for invalid input or execution errors |
| robot_collision.resource_sweep_bound | resources, radii_m, tool_capsules | Return value; exceptions for invalid input or execution errors |
| robot_collision.cad_model | resources, geometry, *, table_z_m, uncertainty_margin_m, tracking_margin_m, spheres=(), scope='full', gripper_phase_deg=0.0, gripper_phase_uncertainty_deg=0.0, jaw_angle_range_rad=None, joint_tracking_tolerance_deg=None | Return value; exceptions for invalid input or execution errors |
| robot_plan_store.save_plan | root, envelope, *, resource_hashes, lease_identity, ttl_s=120.0, now=None | expires_in_s, plan_id, record_sha256 |
| robot_plan_store.consume_plan | root, handle, *, resource_hashes, lease_identity, now=None | Return value; exceptions for invalid input or execution errors |
