"""One durable board post, with independent inbox delivery for each peer."""
import uuid
from pens.model import permitted


def is_group(row):
    return row.get('manifest', {}).get('config', {}).get('communication_mode') == 'group'


def post(row, sender, text):
    if not isinstance(text, str) or not 0 < len(text) <= 8000:
        raise ValueError('Message must be 1-8000 characters')
    if row['state'] != 'running':
        raise PermissionError('Run is not running')
    settings = row['controls']
    if sender is not None and not permitted(settings, sender, 'communication'):
        raise PermissionError('Communication is off')
    recipients = [aid for aid in settings['agents'] if aid != sender]
    # Never silently turn a public post into a private subset of the group.
    if not settings['communication'] or any(not permitted(settings, aid, 'communication') for aid in recipients):
        raise PermissionError('Group chat requires communication enabled for every participant')
    return {'id': str(uuid.uuid4()), 'text': text, 'recipient': 'everyone',
            'deliveries': [{'id': str(uuid.uuid4()), 'recipient': aid} for aid in recipients]}
