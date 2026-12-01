# Robot resources

This directory connects to one SO-101 arm through `connection.json`.
On Windows the command is `py robot.py`; on the Pi it is `python robot.py`.
`py robot.py --help` lists the interface on Windows.
Commands execute on the Pi using
its recording relay and active motor calibration. Camera files download here.
The interface has no task loop, detector, saved object location or grasp routine.

| Command | Result |
| --- | --- |
| `python robot.py snapshot` | Current state and both fresh camera images in one call. Returns unique image paths and capture ages. |
| `python robot.py status` | Current joints, live limits, faults, goals, torque limits and nominal tool pose. Read only. |
| `python robot.py approach-to X Y Z --approach DX DY DZ --clearance LENGTH --tilts DEGREES ... --roll DEGREES --offset DX DY DZ` | Plan and execute a caller-selected approach in one call. Searches the supplied tool tilts over the entire path, checks the installed collision model, preserves every checked path sample, monitors execution, and returns fresh images. Requires reviewed station collision geometry and an enforced writer lease. No object selection, jaw closure, lift, or task sequence. |
| `python robot.py plan-to X Y Z --approach DX DY DZ --clearance LENGTH` | Read-only counterpart to `approach-to`; accepts the same optional tilts/roll/offset. Returns diagnostics and a one-use execution handle valid for at most120seconds. |
| `python robot.py execute-plan --file plan.json` | Execute a previously returned plan result or handle. Rejects changed resources/lease, expired/reused handle, or mismatched measured start. |
| `python robot.py geometry-status` | Available camera transforms, tool-reference provenance and calibration limitations. No motor connection. |
| `python robot.py aperture-midpoint OPENING_PERCENT` | Opening-dependent measured offset from fixed fingertip to aperture midpoint, when supplied by the station. Reports unavailable when measurements are absent; does not infer a physical opening from motor percent. No motion. |
| `python robot.py align-features --file query.json` | Bounded Cartesian correction from caller-matched image features and a supplied image Jacobian. Returns observability/conditioning and correction only; does not move or select a target. |
| `python robot.py camera-jacobian --file query.json` | Derive a local image Jacobian for an explicitly identified pixel and height, using the station's measured camera transform. Query fields: `pixel_uv`, `plane_z_m`, `axis_names` (subset of `x`, `y`, `z`). Returns pixels/metre in those base axes, conditioning and uncertainty limits; no motion or feature selection. |
| `python robot.py grip` | Explicit effort-regulated jaw closure using the station's existing controller, followed by a stable contact hold (up to 35 seconds). Returns state and fresh images. No object localization, arm motion, lift or automatic fault reset. |
| `python robot.py camera top` | Fresh overhead image; returns the unique image filename and capture metadata. |
| `python robot.py camera wrist` | Fresh wrist image; returns the unique image filename and capture metadata. |
| `python robot.py view IMAGE --crop LEFT TOP RIGHT BOTTOM --scale 4 --grid 10` | Inspect any saved image locally. Produces both a plain enlargement and a grid labeled in original-image U,V pixels, ready for geometry commands. No new capture or robot connection. |
| `python robot.py move-to X Y Z --tilt DEGREES --roll DEGREES --offset DX DY DZ --seconds SECONDS` | Resolve and execute an explicit Cartesian target in one call, with bounded encoder settling and fresh images returned first. Tilt is from downward toward radial-horizontal; `--axis AX AY AZ` is also accepted. Omitted orientation preserves the current direction; omitted roll preserves roll. No automatic grasp or target selection. |
| `python robot.py shift DX DY DZ --frame base --seconds SECONDS` | Explicit relative translation, preserving current tool direction and roll. Frame can be `base` or `tool`. Maximum translation is 0.1 m per call. Returns fresh images and measured state. |
| `python robot.py move JOINT=VALUE ... --seconds SECONDS --precision` | Explicit joint targets with encoder settling. Returns measured state and both fresh images. Omitted joints keep their goals. |
| `python robot.py ik-options X Y Z --offset DX DY DZ` | Feasible orientations at a chosen tool point, from downward to horizontal in 10-degree steps. Returns a `solutions` list with `joints`, `axis` and `tilt_from_down_deg`; does not move or select a task strategy. |
| `python robot.py ik X Y Z --axis AX AY AZ --roll DEGREES --offset DX DY DZ` | Joint solution for a chosen tool point and optional direction/roll. Does not move. Reports residual and whether tolerances were met. |
| `python robot.py ik-many --file queries.json` | Batch of up to 24 IK queries using one live state read. The local JSON file is a list of objects with `xyz`, optional `axis`, optional `roll`, optional `offset`. Inline JSON is also accepted. |
| `python robot.py project U V --height Z` | Raw overhead pixel to a horizontal plane at caller-supplied height Z. Reports calibration quality. Does not move. |
| `python robot.py measure-height BASE_U BASE_V TOP_U TOP_V --base-height Z` | Height from the two ends of a visible vertical edge. The lower end must lie on the supplied height plane, and both ends must have the same base X,Y. Returns height, endpoints and alignment residual; no object detection or movement. |

Joint names: `shoulder_pan`, `shoulder_lift`, `elbow_flex`, `wrist_flex`,
`wrist_roll`, `gripper`. Angles are calibrated degrees; gripper is percent,
0 closed and 100 open. Values are rejected outside live motor limits and any
narrower measured operating envelope in the station profile. `status.limits`
and IK use their intersection. This envelope does not certify obstacle clearance.
Increasing shoulder_pan rotates the nominal tool toward negative base Y.
Physical stops, especially wrist roll, can be narrower than encoder limits.

For planned approaches, `--approach` is a base-frame vector pointing toward the
target; `--clearance` is the length of the final straight approach segment in
metres, not a guarantee of obstacle clearance. The planner checks transit to
the start of that segment and its completion before execution. `--tilts`
supplies allowed radial tool directions in degrees from down; omitted tilts
permit the installed planner's radial search. Omitted roll preserves current
roll. `--offset` retains the same tool-frame reference convention as IK.
Collision results apply to the installed model and explicit scene geometry;
unmodeled objects and carried objects are not automatically detected. A failed
plan never executes a partial approach. Returned diagnostics distinguish a
failed local search from proof that no possible path exists.

Geometry uses metres in URDF `base_link`; +Z is up. The tool point is
`gripper_frame_link` plus a fitted `tool_reference` translation when supplied;
without that profile entry it remains the nominal URDF point, not a measured fingertip.
`align-features` accepts `observed_uv` and `target_uv` as matching N-by-2
pixel arrays, `jacobian_px_per_m` as 2N-by-K derivatives, `axis_names` as K
unique Cartesian axes, `frame`, and positive `max_step_m`. The Jacobian must
describe those axes in that frame. For one caller-identified feature,
`camera-jacobian` supplies `jacobian_px_per_m`, `axis_names`, and `frame`
directly when `usable` is true. Its derivative describes movement of that
observed feature with a fixed camera; it is not a wrist-camera motion model.
The supplied height is an assumption, not a depth measurement. Optional
`pixel_sigma_px` and `height_sigma_m` propagate independent noise and exclude
calibration bias. The returned correction requires a fresh
observation and path validation before execution; a single image cannot
constrain an arbitrary three-dimensional displacement. Projection covariance
describes pixel noise only, not total calibration or positioning uncertainty.
Its +Z axis points outward along the fingers. An axis
vector describes this direction in base coordinates.
Camera image axes are different from these world axes: an edge running upward
in the image may lie entirely in the tabletop plane. `measure-height` returns
a `world_vertical_ruler`: the image pixels of a fixed base X,Y at several
known heights. This is a geometric reference, not an estimate of an object's
dimensions. A rejected vertical-edge measurement returns null height and upper
coordinates, with its reason, residual and input pixels retained for diagnosis.
`camera-coordinate-reference.png`, when present, is a projected world grid
with 50 mm X/Y/Z arrows in the overhead camera's pixel frame. It contains no
scene observations or object locations.
IK preserves the measured wrist roll unless `--roll` explicitly specifies another
angle; direction alone does not determine roll.
When a fitted fixed-fingertip reference is supplied, the tool origin represents
that reference, not the center of the changing aperture. The optional profile
`tool_reference.aperture_axis_tool` unit vector
points across the aperture from the fixed jaw toward the movable jaw.
`status` reports it in both tool and base coordinates, or null when absent. Its direction is measured
per arm; wrist assembly orientation can reverse it. Camera left/right and CAD
jaw-body axes are not substitutes for this measured tool-frame direction.
`ik --offset DX DY DZ` targets a point offset from the tool origin in tool-frame
metres; `ik-many` accepts the same vector in `offset`. This allows any chosen
tool/contact point to be represented without changing the robot model.
For two parallel contact surfaces separated by width W along aperture unit
vector A, their midpoint is at tool-frame offset `A * W/2` relative to the
fixed surface. For example A=`[0,-1,0]` gives `[0,-W/2,0]`, whereas
A=`[0,1,0]` gives `[0,W/2,0]`.
The fixed fingertip and the aperture midpoint are different Cartesian points.
W is a caller-supplied geometric dimension; there is no preset object width.
`--contact-span W` computes this reference from the station's measured aperture
axis on `ik`, `ik-options`, `move-to`, `plan-to`, and `approach-to`. It replaces
`--offset`; the two options cannot be combined. It does not infer jaw opening,
contact, or reachability, and does not model axial jaw-hinge retraction.
The arm has five positioning joints. A position and arbitrary direction are
not always simultaneously reachable. `ik-options` enumerates reachable radial
directions; `ik-many` returns the `solutions` list in query order, including
unreachable entries marked `usable_kinematically: false`.
Every IK result includes the solved `tip_transform`, `tip_axis_base`,
`reference_offset_base_m`, and `aperture_axis_base` (null when unmeasured).
These express the reference and orientation in base coordinates before motion;
the aperture axis can have a vertical component even at a requested wrist roll.
They do not establish actual contact surfaces or opening-dependent jaw geometry.
IK reports nominal
geometry, not measured Cartesian accuracy or a collision-free path.
Joint interpolation is not a straight Cartesian path. Motion is bounded to
12 degrees/second peak (40 percent/second gripper), stops on motor faults or
large arm tracking errors, and leaves torque enabled on disconnect.
Gripper position commands are position targets, not force commands. A closing
target beyond contact can overload the motor. `grip` regulates closing effort
using the station's existing generic controller and its configured volatile output
ceiling (reported in the result). It leaves that ceiling
and the stable contact target active after returning. It does not change EEPROM,
calibration or protection thresholds, or reset faults. `move gripper=VALUE`
remains an explicit position command, including for opening the jaws.
Contact and motor effort alone do not establish that an object is held;
camera observations must verify retention.
Movement results include measured joint tracking errors and the resulting
nominal tool-position error. The joint settling tolerance is not a guarantee
of millimetre Cartesian accuracy.
`--precision` adds bounded encoder feedback to reach the requested arm angles
within 0.4 degrees, compensating static servo error. It takes up to seven
additional seconds and never offsets a goal more than four degrees. At its
bound it holds the last bounded goal and reports `precision.reached: false`
alongside measured state and errors. It excludes the gripper and does
not change motor configuration. Without this flag, joint tolerance is five
degrees; on this arm that has produced centimetres of tool-position error.
Settling error is not a contact sensor: static servo error and friction also
cause it. Motor faults and large tracking gaps still stop motion.
`move-to` and `shift` reject unreachable endpoints before movement and reject
joint paths that dip more than 5 mm below both endpoint heights. This is a
kinematic check, not obstacle detection. Relative shifts requiring over 30 degrees
at any joint are rejected. IK prefers nearby feasible joint solutions.

`robot_geometry.json` contains the camera geometry and references available for
this arm. `status.geometry_capabilities` distinguishes supplied resources from
missing ones; availability does not certify physical accuracy. Some stations
have camera intrinsics only, without robot-frame projection, fingertip offset,
aperture direction or surface reference. A `projection` entry provides a camera-ray/plane intersection
at any supplied height; it does not estimate the height of the pictured surface.
A nonempty legacy `planes` entry supports only its stored heights. Without
either entry, pixel projection is unavailable: intrinsics alone cannot map
pixels into robot coordinates. `measure-height` requires camera extrinsics.
Height assumptions matter because of parallax. The old checkerboard calibration
did not establish a robot/table transform. Live images, joint feedback, and
observed clearance remain necessary for planning and checking movements.
`measure-height` uses camera geometry and caller-selected edge correspondences;
it does not infer height from an object's name or apparent image width. Its
vertical-edge assumption and the supplied lower-plane height must hold.
When present, `surface_reference` records the tabletop estimate, its source,
and uncertainty. Its absence does not establish a zero-height tabletop.
A provisional estimate is not a contact-calibrated plane or a
guarantee of clearance. Object height is separate from surface height.

`gripper/README.md`, when present, describes the selected station's observed
jaw geometry and includes empty-gripper camera reference images.

All state and geometry queries are read only. `move`, `move-to` and `shift`
command explicit motion.
`robot_resources.py` is the interface entry point; the sibling Python modules
contain geometry, planning, and execution implementations.
