"""Generate the profile PNGs, fetching public GitHub statistics when needed."""
import argparse
import json
import os
from collections import Counter
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from profile_art import activity_card, generate_static, save_png

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
OUT = ASSETS / 'github-activity-v3.png'
USER = 'danofra'


def request(path):
    headers = {
        'Accept': 'application/vnd.github+json',
        'User-Agent': 'danofra-profile-card',
        'X-GitHub-Api-Version': '2022-11-28',
    }
    if token := os.environ.get('GITHUB_TOKEN'):
        headers['Authorization'] = f'Bearer {token}'
    try:
        with urlopen(Request('https://api.github.com' + path, headers=headers), timeout=30) as response:
            return json.load(response)
    except HTTPError as exc:
        raise RuntimeError(f'GitHub API returned HTTP {exc.code} for {path}') from exc
    except (URLError, TimeoutError, ValueError) as exc:
        raise RuntimeError(f'Could not read the GitHub API response for {path}: {exc}') from exc

def render(profile, repos):
    owned = [repo for repo in repos if not repo['private'] and not repo['fork']]
    counts = Counter(repo['language'] for repo in owned if repo['language'])
    languages = sorted(counts.items(), key=lambda item: (-item[1], item[0]))[:5]
    remaining = sum(counts.values()) - sum(count for _, count in languages)
    if remaining:
        languages.append(('Other', remaining))
    metrics = [
        ('Public repositories', profile['public_repos'], 'repo'),
        ('Stars on own repositories', sum(repo['stargazers_count'] for repo in owned), 'star'),
        ('Followers', profile['followers'], 'about'),
    ]
    return activity_card(USER, metrics, languages)


def refresh_activity():
    profile = request(f'/users/{USER}')
    if not isinstance(profile, dict) or not all(
        type(profile.get(field)) is int and profile[field] >= 0
        for field in ('public_repos', 'followers')
    ):
        raise RuntimeError('Unexpected GitHub profile response')

    repos = []
    page = 1
    while True:
        batch = request(f'/users/{USER}/repos?type=owner&per_page=100&page={page}')
        if not isinstance(batch, list) or not all(
            isinstance(repo, dict)
            and isinstance(repo.get('private'), bool)
            and isinstance(repo.get('fork'), bool)
            and 'language' in repo
            and (repo['language'] is None or isinstance(repo['language'], str))
            and type(repo.get('stargazers_count')) is int
            and repo['stargazers_count'] >= 0
            for repo in batch
        ):
            raise RuntimeError(f'Unexpected GitHub repository response on page {page}')
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1

    save_png(render(profile, repos), OUT)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--static', action='store_true', help='render the design assets offline')
    mode.add_argument('--activity', action='store_true', help='refresh only the GitHub activity card')
    args = parser.parse_args()
    if not args.static:
        refresh_activity()
    if not args.activity:
        generate_static(ASSETS)


if __name__ == '__main__':
    try:
        main()
    except (RuntimeError, OSError) as exc:
        raise SystemExit(f'Could not update the profile card: {exc}') from exc
