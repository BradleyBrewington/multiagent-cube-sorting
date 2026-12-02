import robot_resources as r,recording
recording.start_recording('Cube2 side grasp at visually corrected pose')
with r.hardware() as bus:
 g=r.grip(bus);print(g['feedback']);print(g['state']['joints']);print(g['state']['tip_xyz_m'])
recording.stop_recording(success=False,notes='Visual contact check follows')