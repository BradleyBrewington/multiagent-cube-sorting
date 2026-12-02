import robot_resources as r,recording
recording.start_recording('Cube3 second effort-regulated closure deeper on sides')
with r.hardware() as bus:
 a=r.grip(bus);print(a['contact_hold']);print(a['feedback'])
recording.stop_recording(False,'Closure only; lift test needed')