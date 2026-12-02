import robot_resources as r,recording,json
recording.start_recording('Recovery set down cube4 at visibly near-table staging after tracking stop')
with r.hardware() as bus:
 out=r.move(bus,{'gripper':60},2,precision=True)
 print(json.dumps({'precision':out['precision'],'state':out['state']}))
recording.stop_recording(False,'Recovery release only; incomplete sorting, placement verification follows')