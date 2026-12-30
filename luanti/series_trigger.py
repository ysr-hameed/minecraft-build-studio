"""Recognize scheduled episodes and explicit same-day recovery requests only."""
import datetime as dt
import json
import os
from pathlib import Path

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
REPO = 'ysr-hameed/minecraft-build-studio'
REQUEST = Path(__file__).with_name('publish-date.txt')
PREFIX = 'Publish BlockSaaz daily '


def series_event():
    event = os.getenv('GITHUB_EVENT_NAME')
    if event == 'schedule':
        return True
    if (event not in ('push', 'workflow_dispatch') or os.getenv('GITHUB_REPOSITORY') != REPO
            or os.getenv('GITHUB_REF') != 'refs/heads/main'
            or os.getenv('GITHUB_WORKFLOW_REF') != REPO + '/.github/workflows/juniper.yml@refs/heads/main'):
        return False
    payload = json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text())
    today = dt.datetime.now(IST).date().isoformat()
    if event == 'workflow_dispatch':
        fields = payload.get('inputs') or {}
        return fields.get('build') == 'daily' and fields.get('publish_date') == today
    return (payload.get('after') == os.environ['GITHUB_SHA']
            and (payload.get('head_commit') or {}).get('message') == PREFIX + today
            and REQUEST.read_text().strip() == today)


if __name__ == '__main__':
    if not series_event():
        raise SystemExit('Missing or stale BlockSaaz release request. No upload allowed.')
