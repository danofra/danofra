"""Generate a local GitHub profile card from public GitHub REST API data."""
import json
import os
from collections import Counter
from pathlib import Path
from urllib.request import Request, urlopen
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets' / 'github-activity-v3.svg'
USER = 'danofra'

def request(path):
    headers = {'Accept': 'application/vnd.github+json', 'User-Agent': 'danofra-profile-card', 'X-GitHub-Api-Version': '2022-11-28'}
    if os.environ.get('GITHUB_TOKEN'):
        headers['Authorization'] = 'Bearer ' + os.environ['GITHUB_TOKEN']
    with urlopen(Request('https://api.github.com' + path, headers=headers), timeout=30) as response:
        return json.load(response)

def base(content, height=338):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{height}" viewBox="0 0 1200 {height}" role="img"><title>GitHub public activity for danofra</title><defs><linearGradient id="bg" x2="1" y2="1"><stop stop-color="#172943"/><stop offset="1" stop-color="#132C3E"/></linearGradient><linearGradient id="glass" x2="1" y2="1"><stop stop-color="#A1BDE4" stop-opacity=".17"/><stop offset="1" stop-color="#7CA7E0" stop-opacity=".055"/></linearGradient><linearGradient id="edge" x2="1" y2="1"><stop stop-color="#BFD6FF" stop-opacity=".42"/><stop offset="1" stop-color="#8DA7C8" stop-opacity=".16"/></linearGradient></defs><rect width="1200" height="{height}" rx="26" fill="url(#bg)"/><g font-family="DejaVu Sans, Arial, sans-serif">{content}</g></svg>'''

def text(x,y,value,size=20,color='#C5E5FF',weight=400):
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}">{escape(str(value))}</text>'

def glyph(key):
    return {'repo':'<path d="M5 4H24V28H5Q2 28 2 25V7Q2 4 5 4ZM5 21H24M9 10H19M9 15H17"/>',
            'star':'<path d="m16 2 4.3 9 10 .8-7.5 6.7L25 29l-9-5-9 5 2.2-10.5-7.5-6.7 10-.8Z"/>',
            'people':'<circle cx="12" cy="9" r="5"/><path d="M2 28v-4q0-8 10-8t10 8v4ZM23 4a5 5 0 0 1 0 10M23 18q7 1 7 9"/>',
            'activity':'<path d="M2 27V4M2 27H30M5 21l8-10 7 6 10-13"/>'}[key]

def heading(title, sub):
    return '<rect x="25" y="24" width="48" height="48" rx="14" fill="#294567" stroke="#7BA6D0" stroke-opacity=".35"/><g transform="translate(33 32)" fill="none" stroke="#ACDEFF" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'+glyph('activity')+'</g>'+text(89,45,title,24,weight=700)+text(89,67,sub,15,'#ACC5DD')

def fallback():
    return base(heading('GitHub overview','@danofra · public profile')+
        '<rect x="25" y="92" width="1150" height="116" rx="18" fill="url(#glass)" stroke="url(#edge)"/>'+
        text(49,135,'Explore my public repositories and contributions',27,'#F1F6FF',700)+
        text(49,168,'Repository statistics will appear here after the first GitHub Actions update.',17,'#B8D1E6')+
        '<path d="M1110 131h23v23M1133 131l-23 23" stroke="#ACDEFF" fill="none" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>',232)

def format_count(n):
    return f'{n:,}'

def render(profile,repos):
    owned=[r for r in repos if not r.get('private') and not r.get('fork')]
    counts=Counter(r['language'] for r in owned if r.get('language'))
    top=counts.most_common(5)
    body=heading('GitHub overview','@danofra · public profile')
    metrics=[('Public repositories',profile['public_repos'],'repo'),('Stars on own repositories',sum(r.get('stargazers_count',0) for r in owned),'star'),('Followers',profile['followers'],'people')]
    for i,(label,n,icon) in enumerate(metrics):
        x=25+i*388
        body+=f'<g transform="translate({x} 93)"><rect width="374" height="105" rx="16" fill="url(#glass)" stroke="url(#edge)"/><rect x="15" y="17" width="43" height="43" rx="11" fill="#294567"/><g transform="translate(21 23) scale(.96)" fill="none" stroke="#ACDEFF" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{glyph(icon)}</g>'+text(73,48,format_count(n),33,'#F1F6FF',700)+text(73,76,label,16,'#B8D1E6')+'</g>'
    body+=text(26,230,'Primary languages in own public repositories',18,weight=600)
    if top:
        colors=['#79B7FA','#B49AE9','#47C9BD','#E6C46F','#E2889C']
        total=sum(counts.values())
        x=25
        # The remaining languages get their own neutral segment.
        groups=top+([('Other', total-sum(v for _,v in top))] if total>sum(v for _,v in top) else [])
        for i,(lang,n) in enumerate(groups):
            w=1150*n/total
            color=colors[i] if i<len(colors) else '#62758C'
            body+=f'<rect x="{x:.2f}" y="245" width="{w:.2f}" height="15" fill="{color}"/>'
            x+=w
        for i,(lang,n) in enumerate(groups):
            x=25+(i%3)*388; y=283+(i//3)*28
            color=colors[i] if i<len(colors) else '#62758C'
            short=lang if len(lang)<=24 else lang[:21]+'…'
            body+=f'<circle cx="{x+6}" cy="{y-5}" r="5" fill="{color}"/>'+text(x+20,y,f'{short} · {n}',16,'#DBE8F7')
    else:
        body+=text(26,270,'No primary language data available.',16,'#B8D1E6')
    return base(body,338)

def main():
    profile=request(f'/users/{USER}')
    repos=[]
    page=1
    while True:
        batch=request(f'/users/{USER}/repos?type=owner&per_page=100&page={page}')
        if not isinstance(batch,list): raise RuntimeError('Unexpected GitHub repository response')
        repos.extend(batch)
        if len(batch)<100: break
        page+=1
    OUT.write_text(render(profile,repos),encoding='utf-8')

if __name__=='__main__':
    main()
