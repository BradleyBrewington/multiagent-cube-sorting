import datetime,html,json,re
from pathlib import Path
OUT=Path(__file__).parent
tests=json.loads((OUT/'software-tests.json').read_text())
trial=json.loads((OUT/'observation-status.json').read_text())
final=json.loads((OUT/'final-software-check.json').read_text())
receipt=json.loads((OUT/'observation-run.json').read_text())
count=re.search(r'Ran (\d+) tests',tests['output']).group(1)
rows=[]
notes={'arm-003':'Measure gripper aperture axis; enable wrist/gripper and verify empty parking. Wrist roll: −45° to +12°.',
       'arm-004':'Arm is away from parking with torque off; inspect and validate a clear return path. Wrist roll: 0° to 80°.',
       'arm-008':'Resolve the earlier shoulder-pan overcurrent hold through a bounded physical check. Torque is off.',
       'arm-009':'Verify empty parking, wrist viewing pose and usable motion envelope. Torque is on.'}
for arm,v in final['arms'].items():
    rows.append('<tr><td>'+arm+'</td><td>Reached; both cameras and joint feedback read</td><td>Numerical IK/FK passed</td><td>'+notes[arm]+'</td></tr>')
results=[]
for aid,kind,data in trial['evidence']:
    if kind=='provider.event':
        arm=next(a['arms'][0] for a in receipt['config']['agents'] if a['id']==aid)
        results.append('<details><summary>'+arm+' agent report (agent claims)</summary><pre>'+html.escape(data['record'].get('result',''))+'</pre></details>')
report=f'''<!doctype html><html lang="en"><meta charset="utf-8"><title>Four-arm software readiness</title>
<style>body{{font:16px/1.5 system-ui;max-width:1100px;margin:40px auto;padding:0 24px;color:#17252d}}h1{{line-height:1.15}}.hold{{background:#fff2cc;border-left:5px solid #b96a00;padding:18px}}table{{border-collapse:collapse;width:100%}}td,th{{padding:12px;text-align:left;vertical-align:top;border-bottom:1px solid #cbd5dc}}th{{background:#edf3f6}}pre{{white-space:pre-wrap;overflow-wrap:anywhere}}details{{margin:18px 0}}code{{overflow-wrap:anywhere}}</style>
<h1>Arms 3, 4, 8 and 9: software prepared; physical acceptance pending</h1>
<p>Updated {datetime.datetime.now().astimezone().isoformat(timespec='seconds')}.</p>
<p class="hold"><strong>Not cleared for autonomous sorting.</strong> The operator asked to continue software setup while clearing the working areas. No motor movement or torque change was commanded in this preparation. Physical acceptance remains false on all four stations.</p>
<h2>Verified software</h2><ul>
<li>Same supplied IK/FK, geometry and vision capabilities in clean per-arm workspaces; individual hardware calibration and limits preserved.</li>
<li>Pens connects over pinned reverse SSH tunnels and supports all four selected arms.</li>
<li>{count} targeted software tests passed. Numerical position/axis IK, Placo FK/IK and isolated analysis were tested on all four Pis.</li>
<li>Four-agent observation run {html.escape(receipt['run_id'])}: {html.escape(trial['state'])}. Each agent read its package, viewed both cameras, calculated IK, wrote a shared observation and sent a peer message. No physical execution tools were called.</li>
<li>Concurrent stale shared-state writes were rejected; agents reread and successfully retried.</li>
<li>Exclusive shared-area ownership persists across calls and restarts. Release requires fresh feedback at an accepted empty parking pose. This prevents simultaneous agents from entering the overlapping workspace; it does not replace obstacle geometry.</li>
<li>Fixed preflight timing so slow audit/configuration work does not make received feedback appear stale. Provisioned shared-state permissions for the service account.</li>
</ul>
<h2>Per-arm physical work remaining</h2><table><tr><th>Arm</th><th>Access and sensing</th><th>Software</th><th>Remaining checks</th></tr>{''.join(rows)}</table>
<h2>Common acceptance requirements</h2><ul>
<li>Operator confirmation that all workspaces are clear, followed by bounded, individually supervised parking and movement checks.</li>
<li>Current table/camera registration, an actual measured reference-marker size and validated shared coordinates.</li>
<li>Arm 3 aperture-axis measurement; per-arm gripper/contact validation. Opening-dependent midpoint models are not commissioned.</li>
<li>Commissioned collision geometry is absent. The supplied planning helpers must not be represented as ready until the station model is configured and tested.</li>
<li>Verify all five parking joints plus empty gripper opening, then bind physical acceptance to the validated configuration hashes.</li>
</ul>
<h2>Intermittent feedback finding</h2><p>One final read-only check rejected stale or incomplete motor feedback. Its original error lacked station identity. A subsequent check reached all four stations, and ten direct samples per arm were fresh (about 2–34 ms) with no missing motors or fault bits. This does not establish the transient's root cause. Freshness limits remain unchanged; rejection diagnostics now include station, sample age and missing IDs.</p>
<h2>Evidence</h2><p>All raw checks, scripts, guide and receipts are stored in <code>{html.escape(str(OUT.resolve()))}</code>. Key evidence: software-tests.json, integration-check.json, observation-status.json, guide-deployment.json, final-software-check.json and feedback-recheck.json.</p>
<h2>Agent reports</h2>{''.join(results)}
</html>'''
(OUT/'software-readiness.html').write_text(report,encoding='utf-8')
print(OUT/'software-readiness.html')
