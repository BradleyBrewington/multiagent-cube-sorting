import robot_resources as r
with r.hardware() as b:
 s=r.state(b);print({k:s[k] for k in ['joints','tip_xyz_m','faults']})