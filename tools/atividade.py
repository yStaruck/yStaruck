"""Busca os totais do GitHub dos últimos 12 meses e grava em tools/atividade.json. Precisa do gh autenticado.
Só grava somas: nenhum nome de repositório privado sai daqui. Depois rode build_profile.py."""
import json, pathlib, subprocess
from datetime import datetime, timezone, timedelta

Q = '''{viewer{contributionsCollection{totalCommitContributions totalIssueContributions totalPullRequestContributions
totalPullRequestReviewContributions contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}
repositories(first:100,ownerAffiliations:OWNER){totalCount nodes{stargazerCount}} pullRequests(states:MERGED){totalCount}}}'''
v = json.loads(subprocess.run(['gh', 'api', 'graphql', '-f', 'query=' + Q], capture_output=True, check=True, encoding='utf-8').stdout)['data']['viewer']
c, cal = v['contributionsCollection'], v['contributionsCollection']['contributionCalendar']
hoje = datetime.now(timezone(timedelta(hours=-3))).date().isoformat()
dias = [(d['date'], d['contributionCount']) for w in cal['weeks'] for d in w['contributionDays'] if d['date'] <= hoje]
dados = dict(ate=dias[-1][0], total=cal['totalContributions'], commits=c['totalCommitContributions'], prs=c['totalPullRequestContributions'],
             issues=c['totalIssueContributions'], reviews=c['totalPullRequestReviewContributions'],
             estrelas=sum(r['stargazerCount'] for r in v['repositories']['nodes']), repos=v['repositories']['totalCount'],
             mesclados=v['pullRequests']['totalCount'], ativos=sum(n > 0 for _d, n in dias), dias=dias[-30:])
p = pathlib.Path(__file__).with_name('atividade.json')
p.write_text(json.dumps(dados, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
print(p.name, {k: x for k, x in dados.items() if k != 'dias'})
