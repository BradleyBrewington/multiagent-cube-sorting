import robot_resources as r
with r.hardware() as bus:
 s=r.state(bus);print(s['joints']);print(s['tip_xyz_m']);print(s['tip_axis_base']);print(s['aperture_axis_base'])