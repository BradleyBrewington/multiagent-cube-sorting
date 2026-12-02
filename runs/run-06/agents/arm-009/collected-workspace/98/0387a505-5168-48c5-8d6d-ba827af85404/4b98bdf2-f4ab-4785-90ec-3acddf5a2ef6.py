import robot_resources as r, recording
print(recording.start_recording('Sort cubes: move cube1 left to handoff for arm004'))
with r.hardware() as b:
 print(r.move(b,{'shoulder_pan':13.05},6,precision=True))
 s=r.state(b)
 p=r.cartesian_plan([.270,-.003,.125],s['joints'],s['limits'],tilt=30,roll=0,offset=[0,-.025,0])
 print(p)
 print(r.move(b,p['joints'],12,precision=True))