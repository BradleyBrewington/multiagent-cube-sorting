import robot_resources as r,recording
recording.start_recording('Position closed jaw above far side for guarded cube2 inward push')
with r.hardware() as bus:
 for xyz in [[.16,.38,.13],[.16,.414,.12],[.16,.414,.055]]:
  s=r.state(bus);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=70,roll=16.25);print(r.move(bus,p['joints'],6,precision=True));print('tip',r.state(bus)['tip_xyz_m'])
recording.stop_recording(success=False,notes='Far-side positioning only; inspect before push')