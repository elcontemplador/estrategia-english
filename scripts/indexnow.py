from pathlib import Path
import json
import re
import subprocess
import urllib.request
from urllib.error import HTTPError

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://elcontemplador.github.io/estrategia-english/'


def changed_urls(previous, current):
    old = {item['id']: item for item in previous['articles']}
    urls = []
    for item in current['articles']:
        number = item['id']
        if not re.fullmatch(r'[0-9]{3}', number):
            raise ValueError('Unexpected essay identifier')
        url = BASE + 'essays/' + number + '/'
        if item['url'] != url or item['status'] != 'published':
            raise ValueError('Unexpected essay URL or status')
        if item != old.get(number):
            urls.append(url)
    return urls


def send(urls):
    if not urls:
        print('No changed essays.')
        return
    key_file, = (ROOT / 'verification').glob('*.txt')
    key = key_file.stem
    if not re.fullmatch(r'[0-9a-f]{32}', key):
        raise ValueError('Invalid key')
    location = BASE + key_file.name
    with urllib.request.urlopen(location, timeout=20) as response:
        if response.read() != key.encode('ascii'):
            raise ValueError('Public verification file does not match')
    request = urllib.request.Request(
        'https://api.indexnow.org/indexnow',
        data=json.dumps(dict(host='elcontemplador.github.io', key=key,
                             keyLocation=location, urlList=urls)).encode(),
        headers={'Content-Type': 'application/json; charset=utf-8'})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            print('IndexNow response:', response.status, 'URLs:', len(urls))
            if response.status not in (200, 202):
                raise ValueError('Unexpected IndexNow response')
    except HTTPError as error:
        raise SystemExit(f'IndexNow HTTP {error.code}') from None


if __name__ == '__main__':
    previous = json.loads(subprocess.check_output(
        ['git', 'show', 'HEAD^:release/catalog.json'], cwd=ROOT))
    current = json.loads((ROOT / 'release/catalog.json').read_bytes())
    send(changed_urls(previous, current))
