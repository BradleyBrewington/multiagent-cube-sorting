# arm-004 empty gripper reference

Captured 2026-10-21 with empty jaws pointing upward. These images describe hardware only.
The SO-101 has one fixed jaw and one hinged moving jaw.
In the raw 1280 by 720 wrist image, the fixed fingertip is near [505, 300].
The moving jaw opens toward the image's right side.
At large openings it may leave the frame. The camera center is not the fingertip.
Pixel separation is not a physical width; percentages are motor position normalization.

| Commanded opening | Measured opening | Empty wrist image |
| --- | --- | --- |
| 0% | 0.82% | [0-wrist.jpg](0-wrist.jpg) |
| 15% | 14.70% | [15-wrist.jpg](15-wrist.jpg) |
| 30% | 29.60% | [30-wrist.jpg](30-wrist.jpg) |
| 60% | 59.60% | [60-wrist.jpg](60-wrist.jpg) |

The measured lateral aperture axis in tool coordinates is A=[-0.229174399001347, 0.9733853783791758, 0.0].
For caller-supplied parallel contact separation W, the midpoint offset from the fixed
reference is A*W/2. No object dimension or position is stored here.
The moving fingertip also retracts along tool Z as its hinge rotates; this lateral
axis is an approximate direction, not a calibrated width/contact model.
See jaw-axis-evidence.json for fit and held-out observations.
The register torque ceiling was 500/1000 during observations; physical force is uncalibrated.
Reference images do not demonstrate object contact or retention.
