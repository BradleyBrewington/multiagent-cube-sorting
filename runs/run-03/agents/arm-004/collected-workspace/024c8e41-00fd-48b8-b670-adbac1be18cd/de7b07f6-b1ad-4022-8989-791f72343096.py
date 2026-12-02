import robot_resources as r,recording
recording.start_recording('Align cube4 between both open jaw tips')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.190,-.327,.04],s['joints'],s['limits'],tilt=40,roll=39.43,offset=[-.005729,.024335,0]);print(r.move(bus,p['joints'],seconds=4,precision=True))
print(recording.stop_recording(success=True,notes='Lateral visual correction before closing'))