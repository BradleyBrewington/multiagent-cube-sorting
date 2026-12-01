import hashlib
import json
import shutil
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path('C:/dev/ArmFarm_init')
DOWNLOADS = Path('C:/Users/bmbre/Downloads')
OUT = DOWNLOADS / 'ArmFarm-agent-chats-2026-11-18-to-20'
OUT.mkdir(exist_ok=True)
CST = timezone(timedelta(hours=-6))


def read(path):
    data = path.read_bytes()
    return json.loads(data.decode('utf-16') if data[:2] == b'\xff\xfe' else data.decode('utf-8-sig'))


def save_json(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding='utf-8')


index = {'series_dates': ['2026-11-18', '2026-11-20'],
         'main_experiments': [], 'additional_launches': [],
         'server_check': {'date': '2026-12-01', 'result': 'SSH connection to 100.112.9.9 timed out; inventory reconstructed from local records.'}}


def archive_chat(number, date, archive_name, prefix_suffix=''):
    archive = DOWNLOADS / archive_name
    prefix = archive.stem + prefix_suffix
    label = f'run-{number:02d}-{date}' if isinstance(number, int) else number
    with zipfile.ZipFile(archive) as z:
        run = json.loads(z.read(prefix + '/records/run.json'))
        manifest = json.loads(z.read(prefix + '/package_manifest.json'))
        raw = z.read(prefix + '/chat/group-chat.jsonl')
        posts = [json.loads(line) for line in raw.splitlines() if line.strip()]
        assert len(posts) == manifest['group_chat_posts']
        (OUT / (label + '.txt')).write_bytes(z.read(prefix + '/chat/group-chat.txt'))
        (OUT / (label + '.jsonl')).write_bytes(raw)
        save_json(OUT / (label + '-run.json'), run)
    return {'number': number, 'run_id': run['id'], 'posts': len(posts),
            'transcript': str(OUT / (label + '.txt')),
            'raw_posts': str(OUT / (label + '.jsonl')),
            'source_archive': str(archive), 'source_member': prefix + '/chat/group-chat.jsonl'}


def render_chat(number, date, run, posts, source):
    label = f'run-{number:02d}-{date}'
    config = run.get('manifest', {}).get('config') or run['config']
    names = {a['id']: a['name'] for a in config['agents']}
    lines = [f"Run ID: {run.get('id') or run['run_id']}", 'Timestamps: CST (UTC-06:00)', '']
    for post in posts:
        stamp = datetime.fromisoformat(post['occurred_at']).astimezone(CST).isoformat()
        assert post['agent_id'] in names
        lines.extend([f"[{stamp}] {names[post['agent_id']]} -> Everyone", post['data']['text'], ''])
    txt = OUT / (label + '.txt')
    txt.write_text('\n'.join(lines), encoding='utf-8')
    raw = OUT / (label + '.jsonl')
    raw.write_text(''.join(json.dumps(p, ensure_ascii=False) + '\n' for p in posts), encoding='utf-8')
    save_json(OUT / (label + '-run.json'), run)
    return {'number': number, 'run_id': run.get('id') or run['run_id'], 'posts': len(posts),
            'transcript': str(txt), 'raw_posts': str(raw), 'source': str(source)}


for number, date, archive in [
    (1, '2026-11-18', 'ArmFarm-experiment-2026-11-18-raw.zip'),
    (2, '2026-11-19', 'ArmFarm-experiment-2026-11-19-repeat2-raw.zip'),
    (3, '2026-11-19', 'ArmFarm-experiment-2026-11-19-repeat3-raw.zip'),
    (5, '2026-11-20', 'ArmFarm-experiment-2026-11-20-repeat5-raw.zip'),
]:
    index['main_experiments'].append(archive_chat(number, date, archive))

v = ROOT / 'validation'
source4 = v / 'repeat4-sorting-20261119/status.json'
d4 = read(source4)
run4 = read(v / 'repeat4-sorting-20261119/run.json')
index['main_experiments'].append(render_chat(4, '2026-11-19', run4, d4['posts'], source4))

source6 = v / 'repeat6-sorting-20261120/sealed-live-snapshot.json'
d6 = read(source6)
posts6 = [e for e in d6['events'] if e['type'] == 'board.posted']
assert len(posts6) == 203
assert len(d6['messages']) == 3 * len(posts6)
index['main_experiments'].append(render_chat(6, '2026-11-20', d6['run'], posts6, source6))
index['main_experiments'].sort(key=lambda r: r['number'])

extra = archive_chat('extra-repeat5-interrupted-verification', '2026-11-20',
                     'ArmFarm-experiment-2026-11-20-repeat5-raw.zip', '/verification_attempt')
index['additional_launches'].append(extra)

failed = DOWNLOADS / 'ArmFarm-experiment-2026-11-19-repeat3-raw/setup_records/failed-launch-59856e89-aeee-4f8f-b2aa-b0ebb0fb6aac/raw-record.json'
f = read(failed)
assert not [e for e in f['events'] if e['type'] == 'board.posted']
shutil.copyfile(failed, OUT / 'extra-repeat3-failed-launch-raw-record.json')
index['additional_launches'].append({'run_id': f['run']['id'], 'state': f['run']['state'],
    'posts': 0, 'source': str(failed), 'started_at': f['run']['started_at'], 'finished_at': f['run']['finished_at']})

trial = read(v / 'astra-pens-20261118/sorting-run.json')
for name in ['sorting-run.json', 'sorting-status.json']:
    shutil.copyfile(v / 'astra-pens-20261118' / name, OUT / ('extra-preliminary-direct-message-' + name))
index['additional_launches'].append({'run_id': trial['run_id'], 'config': trial['config'],
    'transcript_status': 'Complete transcript not found in local exports; saved status is partial and contains no message bodies. Server retrieval unavailable on 2026-12-01.',
    'source': str(v / 'astra-pens-20261118/sorting-status.json')})

combined = []
for r in index['main_experiments'] + [extra]:
    p = Path(r['transcript'])
    combined += ['=' * 80, f"{r['number']} | {r['run_id']} | {r['posts']} posts", '=' * 80,
                 p.read_text(encoding='utf-8-sig'), '']
(OUT / 'all-available-agent-chats.txt').write_text('\n'.join(combined), encoding='utf-8')
save_json(OUT / 'index.json', index)
hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(OUT.iterdir()) if p.is_file() and p.name != 'SHA256.json'}
save_json(OUT / 'SHA256.json', hashes)
zip_path = DOWNLOADS / (OUT.name + '.zip')
with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as z:
    for p in sorted(OUT.iterdir()):
        if p.is_file():
            z.write(p, OUT.name + '/' + p.name)
with zipfile.ZipFile(zip_path) as z:
    assert z.testzip() is None
    for filename, expected in hashes.items():
        assert hashlib.sha256(z.read(OUT.name + '/' + filename)).hexdigest() == expected
print(json.dumps({'folder': str(OUT), 'zip': str(zip_path), 'runs': [
    {'number': r['number'], 'posts': r['posts']} for r in index['main_experiments']],
    'main_posts': sum(r['posts'] for r in index['main_experiments']),
    'extra_verification_posts': extra['posts'], 'files': len(list(OUT.iterdir()))}, indent=2))
