import fs from "node:fs/promises";
import path from "node:path";
import {createRequire} from "node:module";
import {pathToFileURL} from "node:url";
const [packages,input,out] = process.argv.slice(2);
const require = createRequire(path.join(path.resolve(packages),"loader.cjs"));
const {Workbook, SpreadsheetFile} = await import(pathToFileURL(require.resolve("@oai/artifact-tool")).href);
const data = JSON.parse(await fs.readFile(input,"utf8"));
function column(i) {
  let s="";
  for (++i;i;i=Math.floor((i-1)/26)) s=String.fromCharCode(65+(i-1)%26)+s;
  return s;
}
for (const [type,filename] of [["screener","screener_output"],["peer","peer_comparison"]]) {
  const wb=Workbook.create();
  for (const [title,item] of Object.entries(data[type])) {
    const sh=wb.worksheets.add(title);
    const {cols,rows}=item;
    const last=rows.length+4;
    sh.getRange("A2").values=[[title]];
    sh.getRange("A2").format.font.bold=true;
    sh.getRange("A3").values=[[type==="peer"?"Latest available P&L per company · percentiles within this displayed group · amber benchmark":"Latest available P&L · market ratios simulated · amounts in crore"]];
    const header=sh.getRangeByIndexes(3,0,1,cols.length);
    header.values=[cols.map(c=>c.replaceAll("_"," "))];
    header.format.fill="#27435A"; header.format.font.color="#FFFFFF"; header.format.font.bold=true;
    if(rows.length) sh.getRangeByIndexes(4,0,rows.length,cols.length).values=rows;
    for(let j=0;j<cols.length;j++){
      const c=column(j), key=cols[j];
      sh.getRange(c+"4").format.columnWidth=Math.max(100,key.length*8+20,j===1?245:0);
      if(!rows.length)continue;
      const region=sh.getRange(c+"5:"+c+last);
      if(j>=3)region.setNumberFormat(key.endsWith("_rank")?"0.0%":"#,##0.00");
      if(type==="peer" && j>=3){
        sh.getRange(c+(last+1)).formulas=[["=IF(COUNT("+c+"5:"+c+last+")=0,\"\",MEDIAN("+c+"5:"+c+last+"))"]];
        sh.getRange(c+(last+1)).setNumberFormat(key.endsWith("_rank")?"0.0%":"#,##0.00");
      }
      const add=(cond,color)=>region.conditionalFormats.addCustom("AND(ISNUMBER("+c+"5),"+cond+")",{fill:color});
      if(key.endsWith("_rank")){
        add(c+"5>=0.75","#C5E5CF"); add(c+"5<=0.25","#F4CCCA"); add("AND("+c+"5>0.25,"+c+"5<0.75)","#F6E9B2");
      } else if(item.rules?.[key]){
        const [op,v]=item.rules[key]; const predicate=c+"5"+({gt:">",lt:"<",eq:"=",ge:">=",le:"<="})[op]+v;
        add(predicate,"#C5E5CF");add("NOT("+predicate+")","#F4CCCA");
      }
    }
    if(type==="peer"){
      item.benchmarks.forEach((b,i)=>{if(b)sh.getRangeByIndexes(i+4,0,1,cols.length).format.fill="#F2CF82";});
      sh.getRange("A"+(last+1)).values=[["Group median"]];
    }
    sh.freezePanes.freezeRows(4);
  }
  wb.recalculate();
  const preview=await wb.render({sheetName:Object.keys(data[type])[0],range:"A2:H9",format:"png"});
  await fs.writeFile(path.join(out,filename+".png"),new Uint8Array(await preview.arrayBuffer()));
  await (await SpreadsheetFile.exportXlsx(wb)).save(path.join(out,filename+".xlsx"));
}
