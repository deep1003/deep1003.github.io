import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {Workbook,SpreadsheetFile} from '@oai/artifact-tool';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const data=JSON.parse(await fs.readFile(path.join(root,'06_매핑결과/selected_results.json'),'utf8'));
const output=path.join(root,'06_매핑결과');const previews=path.join(root,'07_검토기록');await fs.mkdir(output,{recursive:true});
const headers=['순번','대분류','잠재리스크 시나리오','Taxonomy_L3_id','Taxonomy_L3_name','Taxonomy_L4_id','Taxonomy_L4_name','L4 미배정 사유','L4 배정 사유','category_id','category_name','subcategory_id','subcategory_name','subcategory 미매핑 사유','subcategory 매핑 사유','P1 점수','P2 점수','P3 점수','P4 점수','P5 점수','최종 가중치','점수 표준편차','L4 상태','subcategory 상태','시나리오 명칭','키워드'];
const widths=[14,22,58,24,30,28,40,40,68,16,24,22,40,60,68,12,12,12,12,12,14,16,14,18,40,45];
for(const service of ['ADDR','CALL']){
 const wb=Workbook.create();const sh=wb.worksheets.add('최종 리스크 매핑');sh.showGridLines=false;
 const records=[];
 for(const s of data.results.filter(x=>x.service_id===service)){
  for(const l of s.l4.length?s.l4:[null]){
   const sub=s.subcategory;
   records.push({link:l,values:[s.id,s.service,s.scenario,l?.hierarchy.L3.id||'',l?.hierarchy.L3.name||'',l?.L4_ID||'',l?.L4_name||'',l?'':'적합한 후보 없음',l?.reason||'',
    [...new Set(sub.items.map(x=>x.category_id))].join('\n'),[...new Set(sub.items.map(x=>x.category_name))].join('\n'),sub.items.map(x=>x.id).join('\n'),sub.items.map(x=>x.name).join('\n'),sub.items.length?'':sub.reason,sub.items.length?sub.reason:'',...(l?.scores||['','','','','']),'','',l?.display_status||'미매핑',sub.status,s.name,s.keywords.join(', ')]});
  }
 }
 const n=records.length+1;sh.getRangeByIndexes(0,0,n,headers.length).values=[headers,...records.map(x=>x.values)];
 const used=sh.getRangeByIndexes(0,0,n,headers.length);
 used.format={font:{name:'Arial',size:10,color:'#172F3C'},verticalAlignment:'center',wrapText:true};
 widths.forEach((w,i)=>sh.getRangeByIndexes(0,i,n,1).format.columnWidth=w);
 sh.getRange('A1:Z1').format={fill:'#EDF4F6',font:{name:'Arial',size:10,bold:true,color:'#172F3C'},horizontalAlignment:'center',verticalAlignment:'center',rowHeight:32,wrapText:true};
 for(let i=0;i<records.length;i++){
  const row=i+2;
  sh.getRange('A'+row+':Z'+row).format.rowHeight= Math.min(390,Math.max(100,records[i].values[14].length/60*18,records[i].values[8].length/60*18,records[i].values[12].split('\n').length*15));
  if(records[i].link){sh.getRange('U'+row).formulas=[['=IF(COUNT(P'+row+':T'+row+')=5,AVERAGE(P'+row+':T'+row+'),"평가 누락")']];sh.getRange('V'+row).formulas=[['=IF(COUNT(P'+row+':T'+row+')=5,STDEVP(P'+row+':T'+row+'),"평가 누락")']];}
 }
 sh.getRange('P2:V'+n).setNumberFormat('0.000');sh.getRange('P2:V'+n).format.horizontalAlignment='right';
 sh.getRange('P2:T'+n).format.fill='#FFF8E7';
 for(const col of ['W','X']){
  const range=sh.getRange(col+'2:'+col+n);
  range.conditionalFormats.add('containsText',{text:'휴먼 검토',format:{fill:'#EEEAF7'}});
  range.conditionalFormats.add('containsText',{text:'미매핑',format:{fill:'#FCE9DA'}});
 }
 sh.freezePanes.freezeRows(1);sh.freezePanes.freezeColumns(3);
 sh.tables.add('A1:Z'+n,true,service+'Mapping').style='TableStyleLight1';
 wb.recalculate();
 for(let i=0;i<records.length;i++)if(records[i].link){
  const v=sh.getRange('U'+(i+2)).values[0][0];if(Math.abs(v-records[i].link.weight)>1e-10)throw Error('mean mismatch');
 }
 const original=records[0].link.scores[0];
 sh.getRange('P2').values=[[0]];if(Math.abs(sh.getRange('U2').values[0][0]-(records[0].link.weight-original/5))>1e-10)throw Error('zero score calculation failed');
 sh.getRange('P2').values=[[null]];if(sh.getRange('U2').values[0][0]!=='평가 누락')throw Error('missing score not flagged');
 sh.getRange('P2').values=[[original]];wb.recalculate();
 // Stored results are immutable round-3 snapshots; the mean remains inspectable as a formula.
 const errors=await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!',options:{useRegex:true,maxResults:20},maxChars:1200});
 await fs.writeFile(path.join(previews,service+'_workbook_inspection.txt'),errors.ndjson||JSON.stringify(errors));
 const preview=await wb.render({sheetName:sh.name,range:'P1:Y4',scale:1,format:'png'});
 await fs.writeFile(path.join(previews,service+'_workbook_preview.png'),new Uint8Array(await preview.arrayBuffer()));
 const file=service+'_risk_mapping_Delphi3_20261206.xlsx';await(await SpreadsheetFile.exportXlsx(wb)).save(path.join(output,file));
 console.log(JSON.stringify({file,links:records.length,formulaMeanVerified:true}));
}
