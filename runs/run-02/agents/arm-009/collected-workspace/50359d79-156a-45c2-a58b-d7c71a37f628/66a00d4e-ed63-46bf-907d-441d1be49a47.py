import robot_resources as r,recording,json
recording.start_recording('Cube2 third closure with measured central sidecontact after visualcheck')
with r.hardware() as bus:
 print(json.dumps(r.grip(bus)))
recording.stop_recording(False,'Closure only; retainedobjectnotyetverified')