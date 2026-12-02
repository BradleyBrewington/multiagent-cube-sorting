import robot_resources as r,recording
recording.start_recording('Cube3 bounded approach to 90mm nominal midpoint; no grasp yet')
with r.hardware() as bus:
 a=r.move(bus,{'shoulder_pan':10.17018,'shoulder_lift':-26.77452,'elbow_flex':44.9565,'wrist_flex':21.82218,'wrist_roll':-43},3,precision=True)
 print({k:a[k] for k in ['precision','tracking_error_deg_or_percent','nominal_tip_error_m']})
recording.stop_recording(False,'Approach only; grasp not attempted yet')