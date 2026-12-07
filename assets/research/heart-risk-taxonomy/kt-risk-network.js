(() => {
'use strict';
const radius = frequency => frequency > 0 ? 4 * Math.sqrt(frequency) : 3;
// Blend the two risks' stable semantic colors, then soften with white.
const edgeColor = (a,b) => {
 const rgb = hex => [1,3,5].map(i=>parseInt(hex.slice(i,i+2),16));
 const first=rgb(a),second=rgb(b);
 return '#'+first.map((v,i)=>Math.round(((v+second[i])/2)*.55+255*.45).toString(16).padStart(2,'0')).join('');
};
const edgeStyle = (p,q) => p.frequency>0||q.frequency>0 ? {color:edgeColor(p.color,q.color),opacity:.45} : {color:'#a8b6c1',opacity:.20};
const project = points => {
 const xs=points.map(p=>p.x),ys=points.map(p=>p.y),minX=Math.min(...xs),maxX=Math.max(...xs),minY=Math.min(...ys),maxY=Math.max(...ys);
 const scale=Math.min(900/(maxX-minX),550/(maxY-minY));
 return points.map(p=>({...p,px:500+(p.x-(minX+maxX)/2)*scale,py:325-(p.y-(minY+maxY)/2)*scale}));
};
if(typeof module!=='undefined')module.exports={radius,project,edgeColor,edgeStyle};
if(typeof document==='undefined')return;
const host=document.getElementById('kt-risk-network');if(!host)return;
const svg=host.querySelector('svg'),status=host.querySelector('[data-network-status]'),detail=host.querySelector('[data-network-detail]');
const NS='http://www.w3.org/2000/svg';let loading=false,loaded=false,zoom=1,pan={x:0,y:0},drag=null,selected=null,layer,labelLayer,allPoints=[];
const make=(tag,attrs={})=>{const e=document.createElementNS(NS,tag);for(const[k,v]of Object.entries(attrs))e.setAttribute(k,v);return e;};
function transform(){if(layer)layer.setAttribute('transform',`translate(${pan.x} ${pan.y}) translate(500 325) scale(${zoom}) translate(-500 -325)`);drawLabels();}
function drawLabels(){
 if(!labelLayer)return;labelLayer.replaceChildren();
 const perCluster=zoom>=4?100:zoom>=2.5?4:zoom>=1.5?2:1,maximum=zoom>=4?90:zoom>=2.5?50:zoom>=1.5?26:14;
 const grouped=new Map(),boxes=[];let shown=0;
 const ranked=[...allPoints].filter(p=>p.frequency>0||p.id===selected?.dataset.riskId).sort((a,b)=>Number(b.id===selected?.dataset.riskId)-Number(a.id===selected?.dataset.riskId)||b.frequency-a.frequency||a.id.localeCompare(b.id));
 for(const p of ranked){
  const used=grouped.get(p.l3)||0;if(used>=perCluster&&p.id!==selected?.dataset.riskId)continue;
  const x=500+(p.px-500)*zoom+pan.x,y=325+(p.py-325)*zoom+pan.y;
  if(x<12||x>988||y<12||y>638)continue;
  const words=p.name.split(/\s+/),fullLines=[];let line='';for(const word of words){const next=(line+' '+word).trim();if(line&&[...next].length>16){fullLines.push(line);line=word;}else line=next;}if(line)fullLines.push(line);const lines=fullLines.slice(0,2);if(fullLines.length>2)lines[1]+='…';
  const width=Math.max(...lines.map(t=>[...t].length))*14.5,height=lines.length*18;
  const offset=radius(p.frequency)*zoom+8;
  const options=[[x+offset,y-height/2],[x-offset-width,y-height/2],[x+offset,y-height-24],[x-offset-width,y-height-24],[x+offset,y+24],[x-offset-width,y+24]];
  const chosen=options.find(([lx,ly])=>lx>=8&&ly>=8&&lx+width<=992&&ly+height<=642&&!boxes.some(b=>lx<b.x+b.w+7&&lx+width+7>b.x&&ly<b.y+b.h+7&&ly+height+7>b.y));
  if(!chosen)continue;const[lx,ly]=chosen;boxes.push({x:lx,y:ly,w:width,h:height});
  const label=make('text',{x:lx,y:ly+14,class:'kt-network-label','data-label-risk':p.id});
  lines.forEach((line,i)=>{const t=make('tspan',{x:lx,dy:i?18:0});t.textContent=line;label.append(t);});labelLayer.append(label);
  shown++;grouped.set(p.l3,used+1);if(shown>=maximum)break;
 }
 labelLayer.dataset.labelCount=shown;
}
function changeZoom(factor){zoom=Math.max(.5,Math.min(6,zoom*factor));transform();}
function renderLegend(data){
 const aside=host.querySelector('[data-network-legend]');aside.replaceChildren();
 for(const domain of data.legend){
  const section=document.createElement('section');section.className='kt-domain-legend';
  const header=document.createElement('div'),title=document.createElement('strong'),count=document.createElement('span');title.textContent=domain.name;count.textContent=`${domain.total} risks`;header.append(title,count);section.append(header);
  const shades=document.createElement('div');shades.className='kt-domain-shades';
  for(const shade of domain.shades){const dot=document.createElement('i');dot.style.background=shade.color;dot.title=`${shade.id} · ${shade.name}`;dot.setAttribute('aria-label',dot.title);shades.append(dot);}section.append(shades);aside.append(section);
 }
 const heading=document.createElement('h3');heading.textContent='NETWORK LEGEND';aside.append(heading);
 const definitions=document.createElement('dl');
 for(const [label,text]of [['색상','L1 도메인과 L3 의미 기반 색상'],['노드 크기','시나리오–L4 연결 빈도 (중복·휴먼 검토 포함)'],['연결선','보존된 의미 유사도 관계'],['비활성 노드','흰색 · 동일한 크기']]){const term=document.createElement('dt'),description=document.createElement('dd');term.textContent=label;description.textContent=text;definitions.append(term,description);}aside.append(definitions);
}
function show(p,data,node){
 if(selected)selected.classList.remove('selected');selected=node;node.classList.add('selected');drawLabels();detail.replaceChildren();
 const title=document.createElement('strong');title.textContent=p.name;detail.append(title);
 const meta=document.createElement('p');meta.textContent=`${p.id} · ${p.l3} · 연결 ${p.frequency}건`;detail.append(meta);
 const definition=document.createElement('p');definition.textContent=p.definition;detail.append(definition);
 if(p.frequency){const services=document.createElement('p');services.textContent=Object.entries(p.by_service).map(([s,n])=>`${data.services[s]} ${n}건`).join(' · ');detail.append(services);}
 const link=document.createElement('a');link.href='#'+p.id;link.textContent='리스크 정의 보기';detail.append(link);detail.hidden=false;
}
async function load(){
 if(loaded||loading)return;loading=true;status.textContent='네트워크를 불러오는 중…';
 try{
  const response=await fetch('kt-risk-network.json?v=20261207-network4');if(!response.ok)throw Error('네트워크 데이터를 불러오지 못했습니다.');
  const data=await response.json(),points=project(data.points),lookup=new Map(points.map(p=>[p.id,p]));renderLegend(data);
  const fragment=document.createDocumentFragment();layer=make('g',{'data-network-layer':''});const edges=make('g',{'class':'kt-network-edges','aria-hidden':'true'});
  for(const[a,b]of data.edges){const p=lookup.get(a),q=lookup.get(b);if(!p||!q)throw Error('연결 ID가 일치하지 않습니다.');const style=edgeStyle(p,q);edges.append(make('line',{x1:p.px,y1:p.py,x2:q.px,y2:q.py,style:`stroke:${style.color};opacity:${style.opacity}`}));}
  layer.append(edges);const nodes=make('g',{'class':'kt-network-nodes'}),colors=data.colors;
  for(const p of points.sort((a,b)=>Number(a.frequency>0)-Number(b.frequency>0))){
   const active=p.frequency>0,node=make('circle',{cx:p.px,cy:p.py,r:radius(p.frequency),fill:active?p.color:'#FFFFFF',class:active?'kt-node active':'kt-node inactive','data-risk-id':p.id,'data-frequency':p.frequency,tabindex:0,role:'button','aria-label':`${p.name}, ${p.id}, 연결 ${p.frequency}건${active?'':' (비활성)'}`});
   const tip=make('title');tip.textContent=`${p.name}\n${p.id}\n연결 ${p.frequency}건`;node.append(tip);
   node.addEventListener('click',()=>{if(drag?.moved)return;show(p,data,node);});node.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();show(p,data,node);}});nodes.append(node);
  }
  layer.append(nodes);fragment.append(layer);labelLayer=make('g',{'data-network-labels':'','aria-hidden':'true'});fragment.append(labelLayer);allPoints=points;svg.replaceChildren(fragment);transform();loaded=true;
  status.textContent=`전체 ${data.counts.nodes}개 · 활성 ${data.counts.active}개 · 연결 빈도 ${data.counts.connections}건`;
  svg.setAttribute('aria-label',`KT 잠재리스크 공간. 전체 ${data.counts.nodes}개 중 ${data.counts.active}개 활성. 의미 유사도 링크 ${data.counts.semantic_links}개.`);
 }catch(error){status.textContent=error.message;status.setAttribute('role','alert');}finally{loading=false;}
}
host.addEventListener('toggle',()=>{if(host.open)load();});if(host.open)load();
host.querySelector('[data-zoom-in]').addEventListener('click',()=>changeZoom(1.25));host.querySelector('[data-zoom-out]').addEventListener('click',()=>changeZoom(.8));host.querySelector('[data-zoom-reset]').addEventListener('click',()=>{zoom=1;pan={x:0,y:0};transform();});
svg.addEventListener('dblclick',()=>{zoom=1;pan={x:0,y:0};transform();});
svg.addEventListener('wheel',e=>{if(!e.ctrlKey&&!e.metaKey)return;e.preventDefault();changeZoom(e.deltaY<0?1.12:1/1.12);},{passive:false});
svg.addEventListener('pointerdown',e=>{if(e.button!==0)return;drag={x:e.clientX,y:e.clientY,px:pan.x,py:pan.y,moved:false};});
window.addEventListener('pointermove',e=>{if(!drag||e.buttons!==1)return;const dx=e.clientX-drag.x,dy=e.clientY-drag.y;if(Math.hypot(dx,dy)>4)drag.moved=true;if(drag.moved){const bounds=svg.getBoundingClientRect();pan={x:drag.px+dx*1000/bounds.width,y:drag.py+dy*650/bounds.height};transform();}});
window.addEventListener('pointerup',()=>{if(drag)setTimeout(()=>{drag=null;},0);});
})();
