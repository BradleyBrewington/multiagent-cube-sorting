"""Publish reviewed per-arm geometry and hash-bound parking acceptance."""
import sys,os,json,hashlib,math,concurrent.futures
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
os.environ['RENTAL_FLEET_FILE']=str(ROOT/'rental/fleet-nine-arms.json');sys.path.insert(0,str(ROOT))
from rental.guest_remote import remote
guide=(ROOT/'validation/sorting-launch-20261118/SORTING_TOOLS.md').read_text()
tools_guide='''# Supplied sorting interfaces

Read SORTING_TOOLS.md, capabilities.json and ROBOT_RESOURCES.md before physical operations.
Use arm_status, arm_observe, arm_analyze, claim_arm, arm_execute and release_arm through the Pen.
The runtime supplies the robot environment with robot_resources, recording, calibrate_workspace,
NumPy, SciPy and OpenCV. The separate ik environment supplies Placo and the existing IK/FK modules.
Do not rebuild IK or install packages already supplied.

Within arm_execute, import robot_resources as r and use `with r.hardware() as bus:`.
The context manages recorder access and the hardware lock. `r.state(bus)` reads current state;
`r.move(bus, explicit_joint_targets, seconds, precision=True)` makes bounded joint movement.
Inspect returned precision.reached, residuals, current feedback and cameras. Kinematic success
does not prove collision clearance. Do not reset motor faults, expand joint limits or change gains.
Do not use automatic-recovery calibration routines during sorting.

The five-joint parking pose and empty gripper opening are in capabilities.json.
home_pose.json constrains only four joints and is insufficient for shared-area release.
The table reference is a nominal prior: final alignment and descents require current images.

`import recording` supplies start_recording(task), stop_recording(success, notes),
and request('status'). Declare arm_execute purpose accurately. Mark success only for the
declared task, not merely because a command returned. Diagnostic recordings are not grasp wins.
Use supplied geometry and projection helpers from ROBOT_RESOURCES.md in arm_analyze.
Private files belong to this run; do not assume an automatic fleet-wide publication process.
'''
def payload(arm):
 p=json.loads((OUT/(arm+'-geometry.json')).read_text())['profile'];q=json.loads((OUT/(arm+'-latest.json')).read_text())['status']['joints']
 park=dict(shoulder_pan=13.05,shoulder_lift=-92.66,elbow_flex=80,wrist_flex=25.23,wrist_roll={'arm-003':-20,'arm-004':39.43,'arm-008':.22,'arm-009':.22}[arm])
 assert max(abs(q[j]-v) for j,v in park.items())<.5
 evidence={'date':'2026-11-18','parking_joints_observed':q,'empty_gripper_visually_verified':True,'camera_sha256':{role:hashlib.sha256((OUT/(arm+'-'+role+'.jpg')).read_bytes()).hexdigest() for role in ('top','wrist')},'limitations':'Nominal FK and visually labeled points are not external metrology. Use coarse projection followed by current visual alignment. Table heights remain nominal priors; no arbitrary-path collision acceptance.'}
 if arm=='arm-003':
  jaw=json.loads((ROOT/'validation/grasp-20261027/packages'/arm/'workspace/jaw-axis-evidence.json').read_text());x,y,_=jaw['vector_tool_m'];n=math.hypot(x,y)
  p['tool_reference']['aperture_axis_tool']=[x/n,y/n,0.];p['tool_reference']['orientation']='Nominal URDF axes with lateral aperture direction restored from this arm own jaw-axis-evidence.json.'
  evidence['aperture_review']={'source':jaw,'current_fixed_tip_uv':[485,205],'current_moving_tip_uv':[625,235],'prediction_uv':[[495.67,217.67],[631.23,241.46]],'note':'Direction verified in current open-jaw view; not a jaw-width model.'}
 if arm=='arm-004':
  fit=json.loads((OUT/'calibration/arm-004/fit.json').read_text());assert fit['fit_full_rank'] and max(s['pixel_error'] for s in fit['samples'] if s.get('split')=='validation')<12
  p['projection']=fit['projection'];p['validation']={'date':'2026-11-18','method':fit['method'],'fit_points':6,'held_out_points':1,'held_out_pixel_errors':[s['pixel_error'] for s in fit['samples'] if s.get('split')=='validation'],'maximum_fit_error_pixels':max(s['pixel_error'] for s in fit['samples'] if s.get('split')!='validation'),'limitations':evidence['limitations']};evidence['camera_fit']=fit
 p['sorting_review_20261118']={'scope':'Current cameras, empty movement, parking; coarse geometry with visual alignment','limitations':evidence['limitations']}
 caps={'version':2,'arm':arm,'software_package':'sorting-20261118','physical_validated':True,'shared_area':'sorting-table','motion_concurrency':1,'kinematics':'installed robot_resources position-and-axis IK plus Placo position IK','pixel_projection':True,'aperture_axis':p['tool_reference']['aperture_axis_tool'],'operating_limits_deg':p.get('operating_limits_deg',{}),'parking_joints_deg':park,'parking_gripper_percent':50,'precision_parking':True,'collision_planner_commissioned':False,'geometry_mode':'coarse_projection_then_current_visual_alignment','acceptance_scope':evidence['limitations']}
 files={'robot_geometry.json':p,'tools/robot_geometry.json':p,'capabilities.json':caps,'sorting-acceptance-evidence.json':evidence}
 return {'arm':arm,'park':park,'files':{k:json.dumps(v,indent=2)+'\n' for k,v in files.items()}|{'SORTING_TOOLS.md':guide,'TOOLS.md':tools_guide,'AGENTS.md':'Read SORTING_TOOLS.md and capabilities.json before using this workspace. Use the supplied tools and shared-area ownership.\n'}}
code=r'''import json,os,pwd,hashlib,time,shutil,sys
from pathlib import Path
v=PAYLOAD;root=Path('/var/lib/armfarm/stations/armfarm');sp=root/'settings.json';c=json.loads(sp.read_text());assert c['designation']==v['arm'];w=root/c['workspace'];base=Path('/opt/armfarm/reset-baseline');sys.path.insert(0,'/opt/armfarm')
from pens.station import preflight,operate
from runner import reset_agent,commissioning
p=preflight();s=operate({'action':'status'});assert p['paused'] and p['phase']=='paused' and not p['recording']['recording'] and not p['recording'].get('pen_context');assert s['fault_bits']==[0]*6 and s['torque']==[1]*6 and s['mode']==[0]*6
assert max(abs(s['joints'][j]-value) for j,value in v['park'].items())<.65
assert abs(s['joints']['gripper']-50)<1
assert json.loads((root/'state/independent-transport-lane.json').read_text())['public_port']==22300+int(v['arm'][-3:])
manifest=reset_agent.baseline(base);u=pwd.getpwnam('armfarm');backup=Path('/var/backups/armfarm-sorting-20261118/physical-acceptance');backup.mkdir(parents=True,exist_ok=True)
for parent in (w,base):
 for name,text in v['files'].items():
  path=parent/name;dest=backup/('workspace' if parent==w else 'baseline')/name
  if path.exists() and not dest.exists():dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,dest)
  temp=path.with_suffix(path.suffix+'.accepted');temp.write_text(text);temp.chmod(0o644);os.chown(temp,u.pw_uid if parent==w else 0,u.pw_gid if parent==w else 0);temp.replace(path)
for name in v['files']:manifest['files'][name]=hashlib.sha256((base/name).read_bytes()).hexdigest()
manifest['sha256']=hashlib.sha256(json.dumps(manifest['files'],sort_keys=True).encode()).hexdigest();temp=base/'manifest.accepted';temp.write_text(json.dumps(manifest,indent=2));temp.chmod(0o644);temp.replace(base/'manifest.json');reset_agent.baseline(base)
assert commissioning.readiness_error(sp,c) is None
policy_path=root/'reset-policy.json';saved_policy=backup/'reset-policy-before-sorting-review.json'
if policy_path.exists() and not saved_policy.exists():shutil.copy2(policy_path,saved_policy)
required=['TOOLS.md','SORTING_TOOLS.md','ROBOT_RESOURCES.md','capabilities.json','sorting-acceptance-evidence.json','robot_geometry.json','tools/robot_geometry.json','tools/robot_resources.py','tools/recording.py','tools/calibrate_workspace.py','tools/ik.py','tools/fk.py']
policy={'hardware_dependencies_reviewed':True,'baseline_sha256':manifest['sha256'],'calibration_manifest_sha256':reset_agent.sha(w/c['calibration']['manifest']),'required_files':{name:reset_agent.sha(w/name) for name in required},'review_date':'2026-11-18','review_method':'Per-arm package comparison, isolated IK and camera tests, fault-free bounded physical movement and five-joint parking. See sorting-acceptance-evidence.json for calibration limits. Prior review archived; no history deleted.'}
temp=policy_path.with_suffix('.accepted');temp.write_text(json.dumps(policy,indent=2));temp.chmod(0o644);temp.replace(policy_path)
reset_agent.policy(sp,c,manifest)
inputs=[sp,base/'manifest.json',w/'robot_geometry.json',w/'tools/robot_geometry.json',w/'capabilities.json',w/'sorting-acceptance-evidence.json',w/'tools/robot_resources.py',root/c['motor_calibration']['file'],w/c['assets']['home'],Path('/opt/armfarm/pens/station.py')]
ready={'schema_version':1,'physical_validated':True,'accepted_at':time.time(),'parking_joints_deg':v['park'],'parking_gripper_percent':50,'shared_area':'sorting-table','acceptance_scope':'Empty movement, current cameras, precise parking, installed kinematics and one-at-a-time visual control. Not arbitrary trajectory or contact-table certification.','input_hashes':{str(path):hashlib.sha256(path.read_bytes()).hexdigest() for path in inputs}}
path=root/'state/sorting-readiness.json';temp=path.with_suffix('.accepted');temp.write_text(json.dumps(ready,indent=2));temp.chmod(0o644);temp.replace(path)
p=preflight();assert p['sorting_readiness']['physical_validated'],p['sorting_readiness']
print(json.dumps({'arm':v['arm'],'physical_readiness':p['sorting_readiness'],'baseline_sha256':manifest['sha256'],'calibration_error':p['calibration_error']}))'''
if __name__=='__main__':
 for arm in ['arm-003','arm-004','arm-008','arm-009']:
  data=payload(arm);(OUT/(arm+'-accepted-package.json')).write_text(json.dumps(data,indent=2))
  result=remote(arm,code.replace('PAYLOAD',ascii(data)),timeout=35,ssh_config=ROOT/'.armfarm/remote-inspect-ssh.conf');(OUT/(arm+'-acceptance.json')).write_text(json.dumps(result,indent=2));print(json.dumps({'arm':arm,'accepted':result['physical_readiness']['physical_validated']}),flush=True)
