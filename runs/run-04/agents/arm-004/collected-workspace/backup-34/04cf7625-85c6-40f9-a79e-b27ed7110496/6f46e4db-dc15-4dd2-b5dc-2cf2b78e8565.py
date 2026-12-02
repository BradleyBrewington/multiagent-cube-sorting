import robot_resources as r,recording
recording.start_recording('Cube2 closure at visually observed side height without further descent')
with r.hardware() as bus:
 g=r.grip(bus);print(g['feedback']);print(g['state']['joints']);print(g['state']['tip_xyz_m'])
recording.stop_recording(success=False,notes='Contact candidate only; visual check before lift')