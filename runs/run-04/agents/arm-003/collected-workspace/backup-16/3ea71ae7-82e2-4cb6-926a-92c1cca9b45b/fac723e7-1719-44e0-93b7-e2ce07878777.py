import robot_resources as r,recording
recording.start_recording('Grasp cube1 at neighbor handoff')
with r.hardware() as bus:
 g=r.grip(bus);print(g)
print(recording.stop_recording(success=False,notes='Grip controller completed; visual retention not yet assessed'))