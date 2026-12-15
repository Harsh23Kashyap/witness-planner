'use strict';
const $=id=>document.getElementById(id),fmt=n=>new Intl.NumberFormat('en-US').format(n),count=n=>n.toString(2).replace(/0/g,'').length;
const names={source_guided:'Released search',exact_one_step_greedy:'One-step greedy',lookahead:'Look-ahead'};
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const store={get(k){try{return localStorage.getItem('witness-planner-'+k);}catch{return null;}},set(k,v){try{localStorage.setItem('witness-planner-'+k,v);return true;}catch{return false;}},remove(k){try{localStorage.removeItem('witness-planner-'+k);}catch{}}};
let data,current,strategy='source_guided',state=0,history=[],noneFit=false,step=0,timer=null,undoClear=null;
document.body.classList.toggle('dark',store.get('theme')==='dark');$('theme').addEventListener('click',()=>{const dark=document.body.classList.toggle('dark');store.set('theme',dark?'dark':'light');});
function stop(){if(timer)clearInterval(timer);timer=null;$('play').textContent='Play trace';}
function node(){return current[strategy].states[String(state)];}
function witness(){const n=node();if(n.query===null)return null;return n.witness||current.patterns.find(p=>p.mask===n.query).witness;}
function diagram(){
 const w=witness();if(!w){$('trace-empty').hidden=false;$('trace-empty').textContent='One candidate remains in this saved set. Review it against your intended requirement; a leaf is not a safety certificate.';$('trace-visual').hidden=true;$('step-status').textContent='No further distinguishing question in this review.';for(const id of ['play','next-step','reset-step'])$(id).disabled=true;return;}
 $('trace-empty').hidden=true;$('trace-visual').hidden=false;const steps=w.prefix.concat(w.cycle),aps=current.atomic_propositions;step=Math.min(step,steps.length-1);const width=Math.max(500,110+steps.length*75),spacing=(width-110)/steps.length,cycleStart=70+w.prefix.length*spacing;
 let s=`<svg viewBox="0 0 ${width} 150" role="img" aria-label="Trace timeline with ${w.prefix.length} prefix steps and a ${w.cycle.length}-step repeating cycle"><text class="trace-muted" x="20" y="24">Time</text>`;
 steps.forEach((values,i)=>{const x=70+i*spacing;s+=`<rect x="${x}" y="40" width="${spacing-12}" height="57" rx="3" class="trace-cell ${i===step?'active':''}"/><text class="trace-label" x="${x+(spacing-12)/2}" y="73" text-anchor="middle">${i}</text>`;});
 const right=70+(steps.length-1)*spacing+(spacing-12)/2;s+=`<path class="trace-arrow" d="M${right} 104V124H${cycleStart+10}V104M${cycleStart+4} 113L${cycleStart+10} 103L${cycleStart+16} 113"/><text class="trace-muted" x="70" y="145">Cycle repeats from step ${w.prefix.length}</text></svg>`;$('trace-diagram').innerHTML=s;
 $('valuation-head').innerHTML='<tr><th>Proposition</th>'+steps.map((_,i)=>`<th>${i}${i===w.prefix.length?' ↶':''}</th>`).join('')+'</tr>';
 $('valuation-body').innerHTML=aps.map(ap=>'<tr><th>'+esc(ap)+'</th>'+steps.map((values,i)=>`<td${i===step?' aria-current="step"':''}>${values[ap]?'True':'False'}</td>`).join('')+'</tr>').join('');
 $('step-status').textContent=`Step ${step}: ${aps.map(ap=>ap+' is '+(steps[step][ap]?'true':'false')).join('; ')}. ${step<w.prefix.length?'Prefix.':'Repeating cycle.'}`;
 $('next-step').disabled=false;$('reset-step').disabled=false;$('play').disabled=matchMedia('(prefers-reduced-motion: reduce)').matches||step===steps.length-1;
}
function renderReview(message){
 stop();const n=node();$('survivor-count').textContent=`${count(state)} of ${current.case.candidate_count} candidates remain`;$('path-status').textContent=`${history.filter(h=>h.action==='accept'||h.action==='reject').length} answered · ${history.filter(h=>h.action==='unsure').length} unsure`;
 for(const id of ['accept','reject','unsure'])$(id).disabled=n.query===null||noneFit;$('none-fit').disabled=noneFit;$('undo-decision').disabled=history.length===0;
 $('remaining-label').textContent='Remaining candidates are highlighted';$('candidates').innerHTML=current.case.formulas.map((f,i)=>`<li class="${state&(1<<i)?'surviving':'eliminated'}"><code>${esc(f)}</code><span>${state&(1<<i)?'Still possible':'Eliminated by this review path'}</span></li>`).join('');
 $('source-ref').textContent=`results/${current.case.id}/raw.json · ${strategy} · survivor mask ${state} · source ${data.upstream_commit.slice(0,12)} · frozen preparation ${data.freeze}`;
 $('review-status').textContent=message||'Accepting or rejecting prunes only this saved candidate set. It does not certify the intended requirement.';diagram();
}
function resetReview(){stop();state=(1<<current.case.candidate_count)-1;history=[];noneFit=false;step=0;renderReview('Review reset. All saved candidates are possible.');}
function apply(action){
 stop();const n=node();const before=state;if((action==='accept'||action==='reject'||action==='unsure')&&(n.query===null||noneFit))return;
 const q=n.query;if(action==='accept')state &=q;else if(action==='reject')state ^=state&q;else if(action==='none')noneFit=true;
 history.push({action,from:before,query:q,to:state});step=0;
 renderReview(action==='unsure'?'Recorded uncertainty. No candidate was removed.':action==='none'?'Marked that none match your intent. Evidence is retained; undo or reset to continue.':`${action==='accept'?'Accepted':'Rejected'} the trace. ${count(before)-count(state)} candidates removed from this saved set.`);
}
function chooseCase(id){
 stop();current=data.cases.find(x=>x.case.id===id);state=(1<<current.case.candidate_count)-1;history=[];noneFit=false;step=0;
 let saved=null;try{saved=JSON.parse(store.get('review-'+id)||'null');}catch{}$('note').value=saved&&typeof saved.note==='string'?saved.note:'';
 if(saved&&Object.keys(names).includes(saved.strategy))strategy=saved.strategy;
 if(saved&&Array.isArray(saved.history)){
  try{for(const event of saved.history){const n=current[strategy].states[String(state)];if(event.from!==state||event.query!==n.query||noneFit)throw Error('Invalid saved path');if(event.action==='accept')state&=n.query;else if(event.action==='reject')state^=state&n.query;else if(event.action==='none')noneFit=true;else if(event.action!=='unsure')throw Error('Invalid saved action');if(state!==event.to||!state)throw Error('Invalid survivor state');history.push(event);}}
  catch{state=(1<<current.case.candidate_count)-1;history=[];noneFit=false;}
 }
 $('case-kind').textContent=current.case.primary?'Primary authored set':'Declared analytic example · excluded from primary';$('case-title').textContent=`${current.case.family} · ${current.case.candidate_count} candidates`;$('case-id').textContent=id;
 $('comparison').textContent=`Worst-case saved-tree depths: released search ${current.source_guided.depth}; one-step greedy ${current.exact_one_step_greedy.depth}; look-ahead ${current.lookahead.depth}.`;
 $('cost-note').textContent=`Complete offline universe: ${fmt(current.summary.universe_oracle_calls)} LTL truth-pattern checks, ${fmt(current.summary.feasible_patterns)} feasible patterns. Source tree: ${fmt(current.summary.source_callback_calls)} callback queries. Different workloads; not a runtime comparison.`;
 document.querySelectorAll('[data-case]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.case===id)));document.querySelectorAll('[data-strategy]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.strategy===strategy)));undoClear=null;$('undo-clear').disabled=true;$('note-status').textContent=saved?'Loaded your local review.':'Notes and decisions stay in this browser.';store.set('case',id);renderReview();
}
function record(){return {project:'Witness Planner',case:current.case,strategy,state,history,note:$('note').value,none_match_intent:noneFit,current_witness:witness(),surviving_formulas:current.case.formulas.filter((_,i)=>state&(1<<i)),source:`results/${current.case.id}/raw.json`,freeze:data.freeze,upstream:data.upstream_commit,limits:['Small authored sets; primary ties and declared analytic example are separate.','Planning exactness depends on Spot SAT/UNSAT and complete saved pattern coverage.','Original source search uses an explicit Spot facade; no nuXmv fallback or length20 reproduction.','No live LLM, translation accuracy result, measured human effort or safety certificate.','All2^npatterns acquired offline; fewer review questions is not a free performance gain.']};}
function download(ext,body,type){const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([body],{type}));a.download=`witness-review-${current.case.id}.${ext}`;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);}
function memo(){const r=record();return `${r.project}\n${r.case.id}\n${r.case.primary?'Primary authored case':'Declared analytic example, excluded from primary'}\nStrategy: ${names[r.strategy]}\nSurvivors: ${r.surviving_formulas.join('; ')}\nNo candidate fits intent: ${r.none_match_intent}\nNote: ${r.note}\n\nReview history:\n${r.history.map(h=>`${h.action}: mask ${h.from} -> ${h.to}, trace mask ${h.query}`).join('\n')}\n\nCurrent witness:\n${JSON.stringify(r.current_witness,null,2)}\n\nSource: ${r.source}\nFreeze: ${r.freeze}\nUpstream: ${r.upstream}\n\nLimits:\n${r.limits.join('\n')}`;}
$('accept').addEventListener('click',()=>apply('accept'));$('reject').addEventListener('click',()=>apply('reject'));$('unsure').addEventListener('click',()=>apply('unsure'));$('none-fit').addEventListener('click',()=>apply('none'));
$('undo-decision').addEventListener('click',()=>{if(!history.length)return;const event=history.pop();state=event.from;noneFit=false;step=0;renderReview('Undid the last review action.');});$('reset-review').addEventListener('click',resetReview);
for(const button of document.querySelectorAll('[data-strategy]'))button.addEventListener('click',()=>{strategy=button.dataset.strategy;document.querySelectorAll('[data-strategy]').forEach(b=>b.setAttribute('aria-pressed',String(b===button)));resetReview();});
$('save').addEventListener('click',()=>{$('note-status').textContent=store.set('review-'+current.case.id,JSON.stringify(record()))?'Saved in this browser.':'Storage unavailable. Export the review instead.';});
$('clear').addEventListener('click',()=>{undoClear=record();store.remove('review-'+current.case.id);$('note').value='';resetReview();$('undo-clear').disabled=false;$('note-status').textContent='Cleared this local review. Undo is available.';});
$('undo-clear').addEventListener('click',()=>{if(!undoClear)return;store.set('review-'+current.case.id,JSON.stringify(undoClear));chooseCase(current.case.id);$('note-status').textContent='Restored the local review.';});
$('export-json').addEventListener('click',()=>download('json',JSON.stringify(record(),null,2),'application/json'));$('export').addEventListener('click',()=>download('txt',memo(),'text/plain'));$('export-html').addEventListener('click',()=>download('html','<!doctype html><html lang="en"><meta charset="utf-8"><title>Witness review</title><body><h1>Witness review</h1><pre style="white-space:pre-wrap;max-width:85ch">'+esc(memo())+'</pre></body></html>','text/html'));
$('next-step').addEventListener('click',()=>{stop();const w=witness();if(!w)return;step=step+1<w.prefix.length+w.cycle.length?step+1:w.prefix.length;diagram();});$('reset-step').addEventListener('click',()=>{stop();step=0;diagram();});
$('play').addEventListener('click',()=>{if(timer){stop();return;}if(matchMedia('(prefers-reduced-motion: reduce)').matches)return;const w=witness();if(!w)return;const total=w.prefix.length+w.cycle.length;timer=setInterval(()=>{if(step>=total-1){stop();return;}++step;diagram();if(step===total-1)stop();},850);$('play').textContent='Stop trace';});
new IntersectionObserver(entries=>{if(!entries[0].isIntersecting)stop();}).observe($('trace-diagram'));document.addEventListener('visibilitychange',()=>{if(document.hidden)stop();});matchMedia('(prefers-reduced-motion: reduce)').addEventListener('change',()=>{stop();if(current)diagram();});
async function load(){try{
 $('data-status').textContent='Checking saved evidence…';const response=await fetch('study.json',{cache:'no-store'});if(!response.ok)throw Error('Evidence unavailable');const bytes=await response.arrayBuffer(),digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))).map(x=>x.toString(16).padStart(2,'0')).join('');if(digest!==document.querySelector('meta[name="study-sha256"]').content)throw Error('Evidence changed');data=JSON.parse(new TextDecoder().decode(bytes));if(data.cases.length!==16)throw Error('Incomplete evidence');
 $('case-list').innerHTML='<h4>Primary cases</h4>'+data.cases.filter(c=>c.case.primary).map(c=>`<button data-case="${c.case.id}">${esc(c.case.family)} · ${c.case.candidate_count}</button>`).join('')+'<h4>Constructed example</h4>'+data.cases.filter(c=>!c.case.primary).map(c=>`<button data-case="${c.case.id}">Local / global · ${c.case.candidate_count}</button>`).join('');document.querySelectorAll('[data-case]').forEach(b=>b.addEventListener('click',()=>chooseCase(b.dataset.case)));
 const saved=store.get('case');chooseCase(data.cases.some(c=>c.case.id===saved)?saved:'temporal-8');$('desk').hidden=false;$('load-error').hidden=true;$('data-status').textContent='16 sets / evidence verified';
 }catch(error){stop();$('desk').hidden=true;$('load-error').hidden=false;$('data-status').textContent='Evidence unavailable';}}
$('retry').addEventListener('click',load);load();
