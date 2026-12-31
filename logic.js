'use strict';
const Road=(()=>{
const escape=x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function readData(p,g,r,scenic={mode:'unverified',verifiedScenic:false}){if(!p?.points?.length||g?.question!=='travel-attractions-best-general'||g.N!==6)throw Error('dataset');const points=Object.fromEntries(p.points.map(x=>[x.id,x]));const mentions=Object.fromEntries(g.rows.map(x=>[x.name,x]));if(scenic.verifiedScenic===true&&scenic.mode==='actual_osrm_scenic'&&scenic.path?.length===5){const names={geumjin:'금진항 통과',heonhwa:'헌화로 통과',simgok:'심곡항 통과'};for(let i=1;i<4;i++){const id=scenic.path[i],snap=scenic.snaps[i];if(!names[id]||snap.distance>50||!Array.isArray(snap.location))throw Error('invalid scenic proof');points[id]={id,name:names[id],lat:snap.location[1],lng:snap.location[0],kind:'pass',stay:0,source:'https://korean.visitkorea.or.kr/detail/rem_detail.do?cotid=ffff1046-c005-4dc1-8b71-3dcf1a2e3cbe'}}}return {p,g,r,scenic,points,mentions}}
const mins=x=>Number.isFinite(x)?Math.ceil(x/60):null,km=x=>Number.isFinite(x)?(x/1000).toFixed(1):'미확인';
function metric(d,path){
 if(d.r.mode!=='actual_osrm'||!d.r.distances||!d.r.durations)return null;
 const exact=d.r.routes?.find(x=>x.path.join()===path.join());if(exact)return {meters:exact.distance,seconds:exact.duration,exact:true};
 let meters=0,seconds=0;for(let i=1;i<path.length;i++){if(path[i-1]===path[i])continue;const a=d.r.ids.indexOf(path[i-1]),b=d.r.ids.indexOf(path[i]);const m=d.r.distances?.[a]?.[b],s=d.r.durations?.[a]?.[b];if(!Number.isFinite(m)||!Number.isFinite(s)||m<0||s<0)return null;meters+=m;seconds+=s}return {meters,seconds,exact:false};
}
function permute(a){let ret=[[]];for(let i=0;i<a.length;i++)for(const l of permute(a.filter((_,j)=>j!==i)))ret.push([a[i],...l]);return ret}
function calculate(d,input){
 const start=d.points[input.start]?.kind==='station'?input.start:'wonju',end=input.loop?start:d.points[input.end]?.kind==='station'?input.end:null;
 if(!end||(!input.loop&&start===end))return {error:'서로 다른 출발지·도착지를 고르거나 순환 코스를 선택하세요.'};
 const slack=Math.max(0,Math.min(240,Number(input.slack)||0))*60,tags=({view:['view'],food:['food'],tour:['tour'],night:['night'],all:['view','food','tour','night'],fast:[]})[input.mode]||[];
 const base=metric(d,[start,end]);const options=d.p.points.filter(x=>x.entity&&d.mentions[x.entity]?.count>0&&x.tags?.some(t=>tags.includes(t))).filter(x=>!input.exclude?.includes(x.id));
 const extra=input.manual?input.manual.filter(id=>d.points[id]?.entity&&!input.exclude?.includes(id)):null;
 const routes=[];
 for(const list of extra?[extra]:permute(options.map(x=>x.id))){
  if(new Set(list).size!==list.length||(input.loop&&!list.length))continue;
  const path=[start,...list,end],m=metric(d,path),stay=list.reduce((v,id)=>v+d.points[id].stay*60,0),delta=m&&base?Math.max(0,m.seconds+stay-base.seconds):null;
  const score=list.reduce((v,id)=>v+(d.mentions[d.points[id].entity]?.count||0),0);
  if(!m||!base)continue;
  if(delta<=slack||extra)routes.push({path,m,stay,delta,score,within:delta<=slack});
 }
 routes.sort((a,b)=>b.score-a.score||b.path.length-a.path.length||Number(b.m.exact)-Number(a.m.exact)||a.delta-b.delta||a.path.join().localeCompare(b.path.join()));
 const best=routes[0]||null;if(input.loop&&!best&&base)return {error:'현재 여유시간으로 등록된 순환 경유지를 선택할 수 없습니다. 출발지를 바꾸거나 시간을 늘려보세요.'};return {start,end,base,options,best,slack,notVerified:!base,alternatives:routes.slice(1,4),manual:!!extra};
}
function scenicPlan(d,slack){const q=d.scenic;if(!q?.verifiedScenic||q.mode!=='actual_osrm_scenic')return null;const base=metric(d,['wonju','gangneung']);if(!base)return null;const delta=Math.max(0,q.duration-base.seconds);return {start:'wonju',end:'gangneung',base,best:{path:q.path,m:{meters:q.distance,seconds:q.duration,exact:true},stay:0,delta,score:0,within:delta<=slack*60,scenic:true}}}
function decisionOptions(d,slack=90){
 const i={start:'wonju',end:'gangneung',slack,mode:'view'};
 const fast=calculate(d,{...i,mode:'fast'}).best;
 const anmok=d.mentions['안목해변']?.count>0?calculate(d,{...i,manual:['anmok']}).best:null;
 const coast=d.mentions['정동심곡 바다부채길']?.count>0?scenicPlan(d,slack)?.best:null;
 const both=calculate(d,{...i,manual:['gyeongpo','anmok']}).best;
 return [{id:'fast',label:'직행',r:fast,why:'정차 없음'},{id:'anmok',label:'안목해변',r:anmok,why:'AI '+(d.mentions['안목해변']?.count??0)+'/6 · 정차 25분'},{id:'scenic',label:'헌화로',r:coast,why:'해안도로 1.84km · 인접 명소 AI '+(d.mentions['정동심곡 바다부채길']?.count??0)+'/6'},{id:'both',label:'경포·안목',r:both,why:'직접 선택 · 정차 45분'}].filter(x=>x.r).map(x=>({...x,threshold:mins(x.r.delta),available:x.r.delta<=slack*60}));
}
function recommendPolicy(d,slack,goal){
 const opts=decisionOptions(d,slack).filter(x=>x.available), fast=opts.find(x=>x.id==='fast')||null, anmok=opts.find(x=>x.id==='anmok')||null, scenic=opts.find(x=>x.id==='scenic')||null;
 // Manual 경포·안목 intentionally not auto-ranked because GenRank exact-name match for 경포대 is zero.
 const selected=goal==='fast'?fast:goal==='tour'?anmok||fast:scenic||anmok||fast;
 if(!selected)return {choice:null,reason:'저장 경로 계산 결과가 없습니다.'};
 let reason=selected.id==='scenic'?'풍경 우선: 공식 해안도로 1.84km 실제 통과 · 인접 관광지 AI '+(d.mentions['정동심곡 바다부채길']?.count??0)+'/6.':selected.id==='anmok'?'관광지 우선: 안목해변 정확명 AI '+(d.mentions['안목해변']?.count??0)+'/6 · 정차 25분.':goal==='fast'?'빠른 도착 우선: 경유 없는 저장 직행 노선.':'예산 내 자동 추천 관광지/풍경길이 없어 직행을 안내합니다.';
 if(goal==='view'&&selected.id==='anmok')reason='풍경길 시간 부족: 예산 내 안목해변 AI '+(d.mentions['안목해변']?.count??0)+'/6를 대신 추천합니다.';
 if(goal==='tour'&&selected.id==='fast')reason='예산 내 확인된 관광지 후보가 없어 직행을 안내합니다.';
 return {choice:selected,reason}
}
function chunks(path,maxVia){if(!Array.isArray(path)||path.length<2)return [];const out=[];let i=0;while(i<path.length-1){let n=Math.min(path.length-1,i+maxVia+1);out.push(path.slice(i,n+1));i=n}return out}
function coord(p){if(!p||!Number.isFinite(p.lat)||!Number.isFinite(p.lng)||p.lat<31.43||p.lat>44.35||p.lng<122.37||p.lng>132)throw Error('coordinate');return p}
function handoff(d,path,provider,appname='https://doragagil.example.invalid'){
 const max=provider==='tmap'?0:5;return chunks(path,max).map(segment=>{
 let pp=segment.map(id=>coord(d.points[id])),a=pp[0],z=pp.at(-1),v=pp.slice(1,-1),u;
 if(provider==='naver'){const q=new URLSearchParams({slat:a.lat,slng:a.lng,sname:a.name,dlat:z.lat,dlng:z.lng,dname:z.name,appname});v.forEach((p,i)=>{q.set('v'+(i+1)+'lat',p.lat);q.set('v'+(i+1)+'lng',p.lng);q.set('v'+(i+1)+'name',p.name)});u='nmap://navigation?'+q}
 else if(provider==='kakaomap'){const q=new URLSearchParams({sp:a.lat+','+a.lng,ep:z.lat+','+z.lng,by:'car'});v.forEach((p,i)=>q.set(i?'vp'+(i+1):'vp',p.lat+','+p.lng));u='https://m.map.kakao.com/scheme/route?'+q}
 else if(provider==='tmap'){const q=new URLSearchParams({rGoName:z.name,rGoX:z.lng,rGoY:z.lat});u='tmap://route?'+q}
 else throw Error('provider');
 return {path:segment,url:u,names:pp.map(p=>p.name).join(' → ')};
 })
}
return {escape,readData,metric,calculate,scenicPlan,decisionOptions,recommendPolicy,chunks,handoff,mins,km};
})();if(typeof module!=='undefined')module.exports=Road;
