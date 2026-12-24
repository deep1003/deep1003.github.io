(async()=>{'use strict';
const $=s=>document.querySelector(s),esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
let D;try{const r=await fetch('data/taxonomy.json?v=4');if(!r.ok)throw 0;D=await r.json()}catch(e){$('#cat-tiles').textContent='The taxonomy data could not be loaded. Please reload the page.';return}
const C=D.cards,L=D.l3,K=D.hooks,ORDER=D.cats.map(c=>c.k),CAT=Object.fromEntries(D.cats.map(c=>[c.k,c]));
CAT.N={k:'N',en:'Unclassified',basis:'No category',d:'Cards that the panel did not place in any of the four categories, with the reason. This is not a fifth category.'};
const B={U:'Unacceptable risk',Hu:'High risk: use or product',Hr:'High risk: requirement, conditional',T:'Transparency risk',M:'Minimal or no risk'},GP={systemic:'Systemic risk (Article 55)',general:'All GPAI models (Article 53)'};
C.forEach((c,i)=>{c.i=i;c.k=ORDER.filter(k=>c.h.some(h=>h[0]===k));if(!c.k.length)c.k=['N']});
const inCat=(c,k)=>!k||c.k.includes(k),num=n=>n.toLocaleString('en-GB');
const day=s=>new Date(s+'T00:00:00Z').toLocaleDateString('en-GB',{day:'numeric',month:'long',year:'numeric',timeZone:'UTC'});
const dot=k=>`<i class="dot" style="--c:var(--${k})"></i>`;
const when=f=>f.length?'From '+f.map(day).join(' (Annex III) or ')+(f.length>1?' (Annex I)':''):'Voluntary';
const panel=c=>c.s==='R'?'Kept from the earlier draft after a sample check; not judged by the panel.':'Final votes of the five LLM agents: '+[...ORDER.filter(k=>c.v[k]).map(k=>`${CAT[k].en} ${c.v[k]}`),...(c.nv?[`no category ${c.nv}`]:[])].join(', ')+'.';
const detail=c=>`<div class="detail"><h4 id="dlg-t">${esc(c.t)}</h4><p class="id">${esc(L[c.l3].en)} · ${c.id}</p><p>${esc(c.d)}</p><ul>${c.u?`<li style="--c:var(--N)"><b>Unclassified: ${esc(D.reasons[c.u].n)}</b><small>${esc(D.reasons[c.u].d)}</small></li>`:c.h.map(h=>`<li style="--c:var(--${h[0]})"><b>${esc(B[K[h].b])}</b>${esc(K[h].a)} · ${esc(K[h].n)}<small>Applies when ${esc(K[h].c)}.</small><small>${when(K[h].from_)}</small></li>`).join('')}${c.g?`<li style="--c:var(--ink)"><b>GPAI axis: ${esc(GP[c.g[0]])}</b>${esc(c.g[1])}<small>Duty of the model provider. Separate from the four categories.</small></li>`:''}</ul><p class="small">${esc(panel(c))}</p></div>`;
const dlg=$('#dlg'),open=i=>{$('#dlg-b').innerHTML=detail(C[i]);dlg.showModal()};
dlg.querySelector('.close').onclick=()=>dlg.close();dlg.onclick=e=>{if(e.target===dlg)dlg.close()};
document.addEventListener('click',e=>{const b=e.target.closest('[data-card]');if(b)open(+b.dataset.card)});
function chips(el,get,set,withN=true){const ks=['',...ORDER,...(withN?['N']:[])];const draw=()=>{$(el).innerHTML=ks.map(k=>`<button class="chip" data-k="${k}" aria-pressed="${get()===k}">${k?dot(k)+esc(CAT[k].en):'All'}</button>`).join('')};$(el).onclick=e=>{const b=e.target.closest('.chip');if(b){set(b.dataset.k);draw()}};draw();return draw}
/* overview */
const has=(c,b)=>c.h.some(h=>K[h].b===b),cnt=f=>C.filter(f).length;
$('#cat-tiles').innerHTML=ORDER.map(k=>{const cs=C.filter(c=>c.k.includes(k));return`<button class="tile" data-cat="${k}" style="--c:var(--${k})"><b>${esc(CAT[k].en)}</b><small>${esc(CAT[k].basis)}</small><strong>${cs.length}</strong><small>cards across ${new Set(cs.map(c=>c.l3)).size} risk types</small>${k==='H'?`<small>${cnt(c=>has(c,'Hu'))} by use or product, ${cnt(c=>has(c,'Hr'))} by requirement, ${cnt(c=>has(c,'Hu')&&has(c,'Hr'))} by both</small>`:''}<small>${esc(CAT[k].d)}</small></button>`}).join('');
const un=C.filter(c=>c.u),matched=C.length-un.length,multi=cnt(c=>c.k.length>1);
$('#sum-table').innerHTML=`<thead><tr><th>Where the cards stand</th><th>Cards</th></tr></thead><tbody><tr><td>In at least one category (${multi} of them in more than one)</td><td class="n">${matched}</td></tr>${Object.entries(D.reasons).map(([r,v])=>`<tr><td><button class="link" data-reason="${r}">Unclassified: ${esc(v.n[0].toLowerCase()+v.n.slice(1))}</button><br><small>${esc(v.d)}</small></td><td class="n">${cnt(c=>c.u===r)}</td></tr>`).join('')}<tr><td><b>Total</b></td><td class="n"><b>${C.length}</b></td></tr></tbody>`;
const gp=C.filter(c=>c.g);
$('#gpai-note').innerHTML=`Unclassified does not mean unregulated or harmless. ${gp.filter(c=>c.u).length} unclassified cards are covered by duties for general-purpose AI models, which are <a href="#taxonomy">shown on a separate axis</a> with ${gp.length} cards in total.`;
/* taxonomy */
let tk='';const redraw=chips('#tax-chips',()=>tk,k=>{tk=k;tree()});
const l3opts=L.map((l,i)=>[l.en,i]).sort((a,b)=>a[0].localeCompare(b[0])).map(([n,i])=>`<option value="${i}">${esc(n)}</option>`).join('');
$('#f-l3').insertAdjacentHTML('beforeend',l3opts);$('#s-l3').insertAdjacentHTML('beforeend',l3opts);
const art=h=>K[h].b==='Hr'?'Hr:'+K[h].a.match(/Art\. \d+/)[0]:h;
const meta=a=>K[a]||{...K[Object.keys(K).find(h=>art(h)===a)],a:a.slice(3)};
$('#f-hook').insertAdjacentHTML('beforeend',Object.entries(B).map(([b,n])=>`<optgroup label="${esc(n)}">${[...new Set(Object.keys(K).filter(h=>K[h].b===b).map(art))].map(h=>`<option value="${K[h]?h:'a:'+h}">${esc(meta(h).a)} ${esc(meta(h).n)}</option>`).join('')}</optgroup>`).join('')+`<optgroup label="Unclassified">${Object.entries(D.reasons).map(([r,v])=>`<option value="r:${r}">${esc(v.n)}</option>`).join('')}</optgroup>`);
const byHook=(c,h)=>!h||(h.startsWith('r:')?c.u===h.slice(2):h.startsWith('a:')?c.h.some(x=>art(x)===h.slice(2)):c.h.includes(h));
function tree(){const q=$('#q').value.trim().toLowerCase(),l=$('#f-l3').value,h=$('#f-hook').value;
 const hit=C.filter(c=>inCat(c,tk)&&(l===''||c.l3==l)&&byHook(c,h)&&(!q||(c.id+' '+c.t+' '+c.d+' '+L[c.l3].en).toLowerCase().includes(q)));
 const narrow=!!(q||l!==''||h),ks=(tk?[tk]:h?[h.startsWith('r:')?'N':h.replace('a:','')[0]]:[...ORDER,'N']);
 $('#tax-status').textContent=`${num(hit.length)} of ${C.length} cards. A card is listed under every category it belongs to.`;
 $('#tree').innerHTML=ks.map(k=>{const cs=hit.filter(c=>c.k.includes(k));if(!cs.length)return'';const g=new Map;cs.forEach(c=>{g.has(c.l3)||g.set(c.l3,[]);g.get(c.l3).push(c)});
  return`<details class="cat" style="--c:var(--${k})" ${tk||narrow?'open':''}><summary>${esc(CAT[k].en)}<span>${esc(CAT[k].basis)} · ${g.size} risk types · ${cs.length} cards</span></summary><p>${esc(CAT[k].d)}</p>${[...g].map(([i,a])=>`<details class="l3" data-l="${i}" data-c="${k}" ${narrow&&hit.length<=60?'open':''}><summary>${esc(L[i].en)} <span>${a.length} of ${L[i].n} cards</span></summary><p>${esc(L[i].d)}</p><div class="cards">${a.map(c=>`<button class="card" data-card="${c.i}">${esc(c.t)}<small>${c.u?esc(D.reasons[c.u].n):c.h.filter(x=>x[0]===k).map(x=>esc(K[x].a)+(K[x].b==='Hr'?' (requirement)':'')).join(', ')}</small></button>`).join('')}</div></details>`).join('')}</details>`}).join('')||'<p>No cards match these filters. Try a broader search.</p>'}
['#q','#f-l3','#f-hook'].forEach(s=>$(s).addEventListener('input',tree));tree();
$('#gpai').innerHTML=Object.entries(GP).map(([g,n])=>{const cs=gp.filter(c=>c.g[0]===g);return`<details class="cat" style="--c:var(--ink)"><summary>${esc(n)}<span>${cs.length} cards</span></summary><p>${g==='systemic'?'Risks specific to the most capable models, addressed by evaluation, risk mitigation, incident reporting or cybersecurity duties.':'Risks addressed by documentation, information or copyright duties of every GPAI model provider, subject to the exceptions in Article 53(2).'}</p><div class="cards" style="padding:0 18px 14px">${cs.map(c=>`<button class="card" data-card="${c.i}">${esc(c.t)}<small>${esc(c.g[1])} · ${c.k.map(k=>esc(CAT[k].en)).join(', ')}</small></button>`).join('')}</div></details>`}).join('');
const goHook=h=>{tk='';$('#q').value='';$('#f-l3').value='';$('#f-hook').value=h;redraw();tree();location.hash='taxonomy'};
document.addEventListener('click',e=>{const b=e.target.closest('[data-reason]');if(b)goHook('r:'+b.dataset.reason)});
document.addEventListener('click',e=>{const b=e.target.closest('[data-cat]');if(b){tk=b.dataset.cat;$('#q').value='';$('#f-l3').value='';$('#f-hook').value='';redraw();tree();location.hash='taxonomy'}});
/* risk space */
let sk='',V={x:0,y:0,w:900,h:620},spaceReady=false;const svg=$('#plot');
function space(){if(spaceReady)return;spaceReady=true;const xs=C.map(c=>c.x),ys=C.map(c=>c.y),x0=Math.min(...xs),x1=Math.max(...xs),y0=Math.min(...ys),y1=Math.max(...ys),s=Math.min(850/(x1-x0),570/(y1-y0)),ox=(900-s*(x1-x0))/2,oy=(620-s*(y1-y0))/2;
 svg.innerHTML=C.map(c=>{const X=(ox+(c.x-x0)*s).toFixed(1),Y=(oy+(y1-c.y)*s).toFixed(1),r=5.5,n=c.k.length;const body=n===1?`<circle r="${r}" fill="var(--${c.k[0]})"/>`:c.k.map((k,i)=>{const a=2*Math.PI*i/n-Math.PI/2,b=2*Math.PI*(i+1)/n-Math.PI/2;return`<path d="M0 0L${(r*Math.cos(a)).toFixed(2)} ${(r*Math.sin(a)).toFixed(2)}A${r} ${r} 0 0 1 ${(r*Math.cos(b)).toFixed(2)} ${(r*Math.sin(b)).toFixed(2)}Z" fill="var(--${k})"/>`}).join('');return`<g class="p" data-i="${c.i}" tabindex="0" role="button" aria-label="${esc(c.t)}" transform="translate(${X} ${Y})"><circle r="10" fill="transparent"/>${body}<circle class="ring" r="6.3" fill="none" stroke="var(--bg-card)" stroke-width="1.4"/></g>`}).join('');
 const pick=g=>{svg.querySelectorAll('.sel').forEach(x=>x.classList.remove('sel'));g.classList.add('sel');$('#space-detail').innerHTML=detail(C[+g.dataset.i]).replace(' id="dlg-t"','')};
 let drag=null,moved=false;svg.onclick=e=>{const g=e.target.closest('g.p');if(g&&!moved)pick(g)};svg.onkeydown=e=>{const g=e.target.closest('g.p');if(g&&(e.key==='Enter'||e.key===' ')){e.preventDefault();pick(g)}};
 const tip=$('#tip');svg.onpointerdown=e=>{drag={x:e.clientX,y:e.clientY,v:{...V}};moved=false};
 window.addEventListener('pointerup',()=>drag=null);svg.onpointermove=e=>{const b=svg.getBoundingClientRect();if(drag){const dx=e.clientX-drag.x,dy=e.clientY-drag.y;if(Math.hypot(dx,dy)>4)moved=true;if(moved){V.x=drag.v.x-dx*V.w/b.width;V.y=drag.v.y-dy*V.h/b.height;view()}}
  const g=e.target.closest('g.p');if(g&&!moved){tip.hidden=false;tip.textContent=C[+g.dataset.i].t;tip.style.left=Math.max(4,Math.min(e.clientX-b.left+12,b.width-265))+'px';tip.style.top=Math.min(e.clientY-b.top+14,b.height-60)+'px'}else tip.hidden=true};svg.onpointerleave=()=>tip.hidden=true;
 svg.addEventListener('wheel',e=>{if(!e.ctrlKey&&!e.metaKey)return;e.preventDefault();zoom(e.deltaY>0?1.15:1/1.15)},{passive:false});
 const paint=()=>{const l=$('#s-l3').value,g=$('#s-gpai').value;let n=0;svg.querySelectorAll('g.p').forEach(p=>{const c=C[+p.dataset.i],on=inCat(c,sk)&&(l===''||c.l3==l)&&(!g||(c.g&&(g==='any'||c.g[0]===g)));n+=!!on;p.classList.toggle('off',!on);p.tabIndex=on?0:-1});$('#space-status').textContent=`${n} of ${C.length} cards shown.`};
 chips('#space-chips',()=>sk,k=>{sk=k;paint()});['#s-l3','#s-gpai'].forEach(s=>$(s).onchange=paint);paint()}
const view=()=>svg.setAttribute('viewBox',`${V.x} ${V.y} ${V.w} ${V.h}`),zoom=f=>{const w=Math.min(900,Math.max(110,V.w*f)),h=w*620/900;V.x+=(V.w-w)/2;V.y+=(V.h-h)/2;V.w=w;V.h=h;if(w===900)V.x=V.y=0;view()};
$('#z-in').onclick=()=>zoom(1/1.4);$('#z-out').onclick=()=>zoom(1.4);$('#z-reset').onclick=()=>{V={x:0,y:0,w:900,h:620};view()};
/* obligations by year */
const E=[['2025-02-02','Prohibited practices','Providers and deployers','Prohibitions in Article 5 start to apply, except the two added in 2026. AI literacy measures under Article 4 also start.'],
['2025-08-02','General-purpose AI models','Providers of general-purpose AI models','Articles 51–55 apply to new models. These duties concern models and sit outside the four categories, so no card is added here.'],
['2026-08-02','Transparency','Providers (Art. 50(1)–(2)); deployers (Art. 50(3)–(4))','People must be told when they interact with AI, and AI-generated content must be marked or disclosed.'],
['2026-12-02','New prohibitions','Providers and deployers','Bans on non-consensual intimate imagery and child sexual abuse material apply. Generative systems on the market before 2 August 2026 must also meet Article 50(2).'],
['2027-08-02','Existing AI models','Providers of general-purpose AI models','Models placed on the market before 2 August 2025 must comply. No card is added here.'],
['2027-12-02','High-risk uses','Providers; deployers (Arts. 26 and 27)','Requirements apply to the uses listed in Annex III, such as employment, education and essential services.'],
['2028-08-02','High-risk products','Product manufacturers, providers and deployers','Requirements reach AI in products covered by Annex I. The requirement cards first shown under 2 December 2027 also apply to these products. For machinery, including many robots, equivalent requirements arrive through delegated acts that must apply by this date.'],
['2030-08-02','Existing public-sector systems','Providers and deployers of high-risk systems used by public authorities','High-risk systems already in use by public authorities must comply. No new card is added. Components of the large-scale IT systems in Annex X follow by 31 December 2030.']];
const first=c=>c.h.map(h=>K[h].from_[0]).filter(Boolean).sort()[0],today=new Date().toISOString().slice(0,10);
const stat=d=>({nw:C.filter(c=>first(c)===d),up:C.filter(c=>first(c)&&first(c)<=d),hooks:[]});
let sel=(E.find(e=>e[0]>today&&stat(e[0]).nw.length)||E[E.length-1])[0];
function dates(){$('#dates').innerHTML=E.map(e=>`<button data-d="${e[0]}" aria-pressed="${e[0]===sel}"><b>${day(e[0])}</b><small>${esc(e[1])}</small><small>${e[0]<=today?'In application':'Upcoming'}</small></button>`).join('');
 const e=E.find(x=>x[0]===sel),s=stat(sel),g=new Map;C.forEach(c=>new Set(c.h.filter(h=>K[h].from_[0]===sel).map(art)).forEach(a=>{g.has(a)||g.set(a,[]);g.get(a).push(c)}));const ord=a=>K[a]?Object.keys(K).indexOf(a):Object.keys(K).findIndex(h=>art(h)===a);
 $('#date-body').innerHTML=`<p><b>${day(sel)}: ${esc(e[1])}.</b> ${esc(e[3])}</p><p><b>Who must act:</b> ${esc(e[2])}</p>${s.nw.length?`<p>${s.nw.length} cards come under a dated duty for the first time, making ${s.up.length} in total.</p>`:''}${g.size?`<div class="scroll"><table class="eu-table"><thead><tr><th>Category</th><th>Provision</th><th>Applies when</th><th>Cards</th><th>Main risk types</th></tr></thead><tbody>${[...g].sort((a,b)=>ord(a[0])-ord(b[0])).map(([h,cs])=>{const t={};cs.forEach(c=>t[c.l3]=(t[c.l3]||0)+1);return`<tr><td style="white-space:nowrap">${dot(h[0])}${esc(CAT[h[0]].en)}${meta(h).b==='Hr'?'<br><small>by requirement</small>':meta(h).b==='Hu'?'<br><small>by use or product</small>':''}</td><td><button class="link" data-hook="${K[h]?h:'a:'+h}">${esc(meta(h).a)}</button><br>${esc(meta(h).n)}</td><td>${esc(meta(h).c)}</td><td class="n">${cs.length}</td><td>${Object.entries(t).sort((a,b)=>b[1]-a[1]).slice(0,3).map(x=>esc(L[x[0]].en)).join('; ')}</td></tr>`}).join('')}</tbody></table></div>`:''}`}
$('#dates').onclick=e=>{const b=e.target.closest('[data-d]');if(b){sel=b.dataset.d;dates()}};dates();
$('#date-body').onclick=e=>{const b=e.target.closest('[data-hook]');if(b)goHook(b.dataset.hook)};
$('#date-table').innerHTML='<thead><tr><th>Date</th><th>What applies</th><th>Who must act</th><th>New cards</th><th>Total cards</th></tr></thead><tbody>'+E.map(e=>{const s=stat(e[0]);return`<tr><td>${day(e[0])}</td><td>${esc(e[1])}</td><td>${esc(e[2])}</td><td class="n">${s.nw.length}</td><td class="n">${s.up.length}</td></tr>`}).join('')+'</tbody>';
/* tabs */
const tabs=[...document.querySelectorAll('[role=tab]')];
function show(){let id=location.hash.slice(1);if(!tabs.some(t=>t.getAttribute('aria-controls')==='s-'+id))id='overview';tabs.forEach(t=>{const on=t.getAttribute('aria-controls')==='s-'+id;t.setAttribute('aria-selected',on);t.tabIndex=on?0:-1;document.getElementById(t.getAttribute('aria-controls')).hidden=!on});const nav=$('.tabs'),cur=nav.querySelector('[aria-selected=true]');nav.scrollLeft=cur.offsetLeft-nav.offsetLeft-20;if(id==='space')space();window.scrollTo(0,0)}
tabs.forEach((t,i)=>{t.onclick=()=>location.hash=t.getAttribute('aria-controls').slice(2);t.onkeydown=e=>{const d=e.key==='ArrowRight'?1:e.key==='ArrowLeft'?-1:0;if(d){const n=tabs[(i+d+tabs.length)%tabs.length];n.focus();n.click()}}});
window.addEventListener('hashchange',show);show();
})();
