import robot_resources as r,json,recording
recording.start_recording('Cube2 visually checked approach to 100mm midpoint; grasp pending')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.2624,-.0226,.10],s['joints'],s['limits'],tilt=30,roll=-13,offset=[0,-.0225,0]); m=r.move(bus,p['joints'],3,precision=True);print(json.dumps({k:m[k] for k in ['precision','tracking_error_deg_or_percent','state']}))
recording.stop_recording(False,'Approach substep only; no grasp attempted yet')