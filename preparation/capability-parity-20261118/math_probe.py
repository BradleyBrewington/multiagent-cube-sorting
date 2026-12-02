import json,sys,time,math
from pathlib import Path
sys.dont_write_bytecode=True
root=Path(sys.argv[1]);sys.path[:0]=[str(root),str(root/'tools')]
out={'root':str(root),'tests':{}}
def test(name,fn):
    start=time.monotonic()
    try:out['tests'][name]={'ok':True,'result':fn(),'seconds':time.monotonic()-start}
    except Exception as e:out['tests'][name]={'ok':False,'error':str(e),'seconds':time.monotonic()-start}
q=dict(zip(['shoulder_pan','shoulder_lift','elbow_flex','wrist_flex','wrist_roll'],[10,-30,45,45,0]))
if sys.argv[2]=='placo':
    def check():
        import fk,ik,numpy as np
        target=fk.forward(q);sol=ik.solve(*target.values());actual=fk.forward(sol)
        error=math.sqrt(sum((actual[k]-target[k])**2 for k in target))
        assert error<=.001,error
        return {'target_m':target,'joints':sol,'fk_residual_m':error}
    test('placo_ik_fk_roundtrip',check)
else:
    def check():
        import robot_resources as r,numpy as np
        bounds={j:[-90,90] for j in q};targetq={**q,'elbow_flex':48,'shoulder_pan':12};T=r.tool_pose(targetq)
        sol=r.solve(T[:3,3],T[:3,2],q,bounds)
        assert sol['usable_kinematically'],sol
        return {k:sol[k] for k in ['position_error_m','axis_error_deg','usable_kinematically','motion_commanded','collision_checked']}
    test('position_and_axis_ik',check)
    def capabilities():
        import robot_resources as r,robot_geometry as g
        p=json.loads((root/'robot_geometry.json').read_text())
        return {'geometry':r.geometry_capabilities(p),'planning':r.planning_capabilities(),'aperture_midpoint':g.aperture_midpoint(p,30),'operating_limits':r.operating_limits()}
    test('geometry_and_planning_capabilities',capabilities)
    def project():
        import robot_geometry as g
        p=json.loads((root/'robot_geometry.json').read_text());uv=[p['image_size'][0]/2,p['image_size'][1]/2]
        return g.project_pixel(p,uv,p.get('surface_reference',{}).get('approximate_base_z_m',0))
    test('pixel_projection',project)
print(json.dumps(out))
