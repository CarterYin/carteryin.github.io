"""Render project cards in index.html. No JavaScript or API key is needed to view them."""
from html import escape
from pathlib import Path
from projects import OWNER, fetch, replace_list


def card(repo):
    name = escape(repo['name'])
    href = f'https://github.com/{OWNER}/{name}'
    template = Path(f".github/cards/{repo['id']}.html")
    if template.exists():
        return (template.read_text(encoding='utf-8').rstrip()
                .replace('__REPO_URL__', href).replace('__REPO_NAME__', name))

    description = escape(' '.join((repo.get('description') or '').split()))
    summary = f'<p>{description}</p>' if description else (
        '<p data-en="View this repository on GitHub.">在 GitHub 上查看此仓库。</p>')
    tags = [repo.get('language'), 'Fork' if repo.get('fork') else None,
            'Archived' if repo.get('archived') else None]
    labels = ''.join(f'<span>{escape(tag)}</span>' for tag in tags if tag)
    if labels:
        labels = f'<div class="tags" lang="en">{labels}</div>'
    return f'''        <a class="project" href="{href}" target="_blank" rel="noopener noreferrer">
          <div class="project-top">
            <svg class="art-icon paper" viewBox="0 0 60 56" aria-hidden="true">
              <path fill="var(--tone)" d="M5 15q0-4 4-4h13l6 6h22q4 0 4 4v23H5Z"/>
              <path fill="var(--front)" d="M5 44 9 24h47l-4 20Z"/>
              <path fill="none" d="m24 29-5 5 4 4m13-9 4 5-5 4m-7 1 4-11"/>
            </svg>
            <svg class="line out" aria-hidden="true"><use href="#external"/></svg>
          </div>
          <h3>{name}</h3>
          {summary}
          {labels}
        </a>'''


def render(repos):
    body = '\n'.join(card(repo) for repo in repos)
    replace_list('index.html', body, len(repos))


if __name__ == '__main__':
    render(fetch())
