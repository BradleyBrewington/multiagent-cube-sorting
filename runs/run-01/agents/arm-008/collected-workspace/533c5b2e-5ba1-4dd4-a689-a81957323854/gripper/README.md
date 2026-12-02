# Arm-008 end effector reference

Observed on 2026-10-20 with the empty arm pointing upward. These are camera
reference images of the hardware, not target-object examples. The wrist camera
is attached to the rigid jaw assembly; the fingers occupy approximately the same
image coordinates as the arm changes pose.

The SO-101 has **one fixed jaw and one hinged moving jaw**, not two symmetrically
translating fingers. In the raw 1280×720 wrist image:

- The fixed fingertip is near pixel **(635, 490)** and extends into the image
  from the bottom-left.
- The moving jaw enters from the bottom-right. Increasing gripper percentage
  moves it toward the image's right edge and eventually outside the frame.
- The aperture lies to the **right of the fixed jaw**, between the two fingers.
  Only one visible finger at a large opening is normal for this camera mount.
- The empty closing location is near **(655, 505)**, not the image center.
  These pixels describe the fingers themselves. Perspective makes the image
  location of a point in front of or behind the fingertips depth-dependent.

| Commanded opening | Measured opening | Empty wrist image |
| --- | --- | --- |
| 0% | 1.41% | [0-wrist.jpg](0-wrist.jpg) |
| 15% | 15.25% | [15-wrist.jpg](15-wrist.jpg) |
| 30% | 30.15% | [30-wrist.jpg](30-wrist.jpg) |
| 60% | approximately 60% | [60-wrist.jpg](60-wrist.jpg) |

In the 15% image the moving tip is near (860, 490); at 30% it is near
(1100, 520). At 60% it is outside the right edge. Pixel separation is not a
calibrated physical width. The gripper percentages are motor position
normalization, not millimetres or a fraction of maximum force.

The URDF `gripper_frame_link` origin is fixed to the rigid assembly, close to
the empty closed-tip location; opening the jaw does not move that origin.
Tool **-Y** is the measured opening direction toward the moving jaw; **+Z**
points out along the fingers. The aperture center has an opening-dependent
negative tool-Y offset. `ik --offset` represents arbitrary points in this frame.
For two parallel contact surfaces separated by caller-supplied width W, the
midpoint is `[0, -W/2, 0]`. No object width is stored in this profile.

This direction was fitted from empty moving-fingertip observations at wrist
roll 0 and 90 degrees, then checked at 45 degrees (4.04 pixel held-out error).
At 50% opening the moving tip was approximately `[-0.0028, -0.0795, -0.0267]`
metres relative to the fixed-tip reference: it opens mainly along -Y and
retracts along -Z because the jaw is hinged. This is hardware geometry, not a
calibrated force or object-contact model. Earlier +X and -X descriptions were
incorrect; they confused CAD body axes with the live tool frame. See
`jaw-axis-evidence.json` in the resource root for the measured geometry.

The gripper torque-limit register was 450/1000 for these observations;
the resource tools did not change it. The physical gripping force and compliance
are not calibrated. The pictures show an empty mechanism, and do not establish
contact, object retention, or the accuracy of the arm's nominal XYZ estimate.
