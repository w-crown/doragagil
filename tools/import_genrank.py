"""Import separately verified exact sanitized aggregate; no network."""
import json,sys,os,subprocess
from pathlib import Path
R=Path(__file__).resolve().parents[1]
if len(sys.argv)!=2:raise SystemExit('usage: import_genrank.py sanitized.json')
raw=json.loads(Path(sys.argv[1]).read_text())
assert raw['source']=='GenRank.com' and raw['mode']=='actual_api' and raw['requests']==1 and raw['raw_responses_saved'] is False
assert raw['measurement_week']=='2026-12-27' and raw['methodology']=='7.3'
q=raw['questions'][0];assert len(raw['questions'])==1 and q['slug']=='travel-attractions-best-general' and q['N']==q['panel_total']==6 and len(set(q['model_ids']))==6
assert {x['name'] for x in q['rows']}=={'안목해변','오죽헌','경포대','경포호','정동심곡 바다부채길'}
for x in q['rows']:assert type(x['count']) is int and 0<=x['count']<=6 and len(set(x['models']))==x['count'] and set(x['models'])<=set(q['model_ids'])
g={**{k:v for k,v in raw.items() if k!='questions'},'question':q['slug'],'N':q['N'],'model_ids':q['model_ids'],'rows':q['rows'],'verification':'https://github.com/w-crown/blind-brew-lab/actions/runs/52877600663/job/163698182027#step:2:50','note':'정규화된 대상명/answer role 기준 정확 일치 모델수. 0은 해당 매칭 기준에서 미확인, 답변 본문 전체가 언급하지 않았다는 뜻이 아님. 공개 질문 페이지의 표시명과 실제 aggregate 차이 유지.'}
tmp=R/'data/genrank.tmp';tmp.write_text(json.dumps(g,ensure_ascii=False,separators=(',',':')));os.replace(tmp,R/'data/genrank.json');subprocess.check_call(['node',str(R/'tools/build.js')]);print('verified summarized GenRank source imported; no network')
