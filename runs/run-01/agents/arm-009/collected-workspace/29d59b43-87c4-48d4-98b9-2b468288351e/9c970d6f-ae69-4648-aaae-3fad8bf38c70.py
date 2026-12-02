import robot_resources as r, recording
recording.start_recording('Cube2 visually checked descent above cube')
with r.hardware() as bus:
 m=r.move(bus,{'shoulder_pan':-50.59749,'shoulder_lift':-36.96446,'elbow_flex':50.72475,'wrist_flex':31.76955,'wrist_roll':0},4,precision=True)
 print({k:m[k] for k in ['precision','nominal_tip_error_m']});print(m['state'])
recording.stop_recording(False,'Approach only; awaiting near-field visual alignment')