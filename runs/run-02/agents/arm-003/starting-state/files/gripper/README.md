# Arm 003 empty gripper reference

[Consolidated empty-wrist silhouette reference](empty-wrist-reference.png) shows the four original observations below with approximate fixed and moving distal-tip labels. The plots retain original pixel coordinates and crop rows 400–720. These are image-space landmarks only; overlap in one view does not establish depth or physical enclosure.

The SO-101 has one fixed jaw and one hinged moving jaw. These original empty-jaw wrist photographs describe hardware only. In the raw 1280 by 720 wrist image the fixed fingertip is near [750, 480]; the moving jaw opens toward image left and can leave the frame at large openings. The camera center is not the fingertip. Pixel separation is not physical width; percentages are normalized motor positions.

| Commanded opening | Measured opening | Empty wrist image |
| --- | --- | --- |
| 0% | 0.35% | [0-wrist.jpg](0-wrist.jpg) |
| 15% | 14.75% | [15-wrist.jpg](15-wrist.jpg) |
| 30% | 29.78% | [30-wrist.jpg](30-wrist.jpg) |
| 60% | 59.64% | [60-wrist.jpg](60-wrist.jpg) |

The camera and fixed fingertip transform use this station's own empty-tool observations and nominal joint kinematics. Material pose-dependent error remains: four original heldouts have 9.591 px RMS and 14.840 px maximum error; two new heldouts have 4.542 px and 6.537 px errors. These are image-consistency errors, not physical accuracy bounds.

No aperture direction, physical opening curve, or contact-center offset is established for this profile. The previous camera-derived aperture direction is not carried forward. The surface Z=0 reference is a provisional base/table prior, not a contact-calibrated plane or clearance guarantee. The independently observed wrist-roll restriction remains [-45, 12] degrees.

The register torque ceiling was 500/1000 during the reference observations; physical force is uncalibrated. These empty photographs do not demonstrate object contact or retention.
