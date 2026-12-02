import robot_resources as r,recording,json
print(recording.start_recording('Relay numbered cube 4 from left neighbor toward right neighbor; preserve cube2'))
with r.hardware() as bus:
 s=r.state(bus)
 print(r.move(bus,{'shoulder_pan':58.6},seconds=6,precision=True))
 print('state',r.state(bus)['tip_xyz_m'])
