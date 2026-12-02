import robot_resources as r,recording
recording.start_recording('Cube4 regulated grasp after transient feedback error')
with r.hardware() as b:
 s=r.state(b);assert not any(s['faults'].values());print(r.grip(b))
recording.stop_recording(success=False,notes='Controller contact candidate; lift pending')