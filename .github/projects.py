"""Read a complete, public-only GitHub snapshot before changing any output."""
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import subprocess
import time

OWNER, OWNER_ID = 'CarterYin', 151550449
ORDER = (966813130, 1024000559, 1086299510, 1507994044, 902418896)
BEGIN = '<!-- public-projects:start -->'
END = '<!-- public-projects:end -->'


def public_repos(pages, user):
    if user.get('id') != OWNER_ID or user.get('login') != OWNER:
        raise ValueError('Account does not match the expected owner')
    if not pages or not all(isinstance(page, list) for page in pages):
        raise ValueError('Incomplete repository pages')
    repos = {}
    for page in pages:
        for repo in page:
            if repo['private'] is not False or repo['visibility'] != 'public':
                continue
            if repo['owner']['id'] != OWNER_ID or repo['owner']['login'] != OWNER:
                continue
            key = repo['id']
            if type(key) is not int or key in repos or not re.fullmatch(r'[A-Za-z0-9_.-]+', repo['name']):
                raise ValueError('Malformed or duplicate repository')
            repos[key] = repo
    if len(repos) != user['public_repos']:
        raise ValueError('Incomplete or changing repository list')
    # Preserve the original cards. New repositories follow in alphabetical order.
    return sorted(repos.values(), key=lambda r: (
        ORDER.index(r['id']) if r['id'] in ORDER else len(ORDER), r['name'].casefold()
    ))


def fetch():
    def api(endpoint, *flags):
        return json.loads(subprocess.check_output(['gh', 'api', endpoint, *flags], timeout=75))

    for attempt in range(3):
        try:
            endpoint = f'users/{OWNER}/repos?type=owner&per_page=100&sort=full_name&direction=asc'
            return public_repos(api(endpoint, '--paginate', '--slurp'), api(f'users/{OWNER}'))
        except (ValueError, KeyError, subprocess.SubprocessError):
            if attempt == 2:
                raise
            time.sleep(5 * (attempt + 1))


def replace_list(path, content, count):
    """Leave everything outside the markers untouched, including manual edits."""
    path = Path(path)
    text = path.read_text(encoding='utf-8')
    if text.count(BEGIN) != 1 or text.count(END) != 1 or text.index(BEGIN) >= text.index(END):
        raise ValueError(f'Check the public-projects markers in {path}')
    prefix = text.split(BEGIN)[0]
    suffix = text.split(END)[1]
    # Record a successful verification once per month, never once per check.
    month = datetime.now(timezone.utc).strftime('%Y-%m')
    stamp = f'<!-- Verified public repositories: {count} | {month} UTC -->'
    result = f'{prefix}{BEGIN}\n{stamp}\n{content}\n{END}{suffix}'
    if text != result:
        path.write_text(result, encoding='utf-8')
    print(f'Validated {count} public repositories. Changed: {result != text}')
