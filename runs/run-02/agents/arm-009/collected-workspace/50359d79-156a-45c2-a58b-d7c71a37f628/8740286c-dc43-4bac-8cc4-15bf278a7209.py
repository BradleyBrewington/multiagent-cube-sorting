import robot_resources as r,recording,json
recording.start_recording('Cube2 second grasp at visually corrected side engagement')
with r.hardware() as bus:
 print(json.dumps(r.grip(bus)))
recording.stop_recording(False,'Grasp closure only, retention pending visual lift')