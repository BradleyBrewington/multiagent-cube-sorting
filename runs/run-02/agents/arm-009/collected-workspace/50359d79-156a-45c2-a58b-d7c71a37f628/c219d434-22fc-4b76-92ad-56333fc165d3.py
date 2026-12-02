import robot_resources as r,recording,json
recording.start_recording('Full accepted empty parking after cube 2 push relay')
with r.hardware() as bus:
 v=r.move(bus,{'shoulder_pan':13.05,'shoulder_lift':-92.66,'elbow_flex':80,'wrist_flex':25.23,'wrist_roll':.22,'gripper':50},9,precision=True);print(json.dumps({'precision':v['precision'],'state':v['state']}))
recording.stop_recording(False,'Empty parking')