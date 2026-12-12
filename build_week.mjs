// Usage: node build_week.mjs <week-number> <subtitle> <output.pptx>
// Requires @oai/artifact-tool in the Node module search path.
import fs from 'node:fs/promises';
import {Presentation, PresentationFile} from '@oai/artifact-tool';
const [week, subtitle, output] = process.argv.slice(2);
if (!week || !subtitle || !output) throw Error('Provide week, subtitle, and output path');
const rows=JSON.parse(await fs.readFile(`week${week}_slides.json`,'utf8'));
if(rows.length!==49) throw Error('A 50-slide deck requires 49 content entries');
const p=Presentation.create({slideSize:{width:1280,height:720}});
function txt(s,text,pos,style){const x=s.shapes.add({geometry:'textbox',position:pos,fill:'none',line:{fill:'none',width:0}});x.text=text;x.text.style={fontFamily:'Noto Sans CJK KR',...style};}
let s=p.slides.add();s.background.fill='#10243B';txt(s,`프로그래밍 방법론 ${Number(week)}주차`,{left:90,top:180,width:1100,height:100},{fontSize:'44pt',bold:true,color:'#FFFFFF'});txt(s,subtitle,{left:90,top:300,width:1000,height:70},{fontSize:'22pt',color:'#B7D6E5'});
for(let i=0;i<rows.length;i++){const [title,body]=rows[i];s=p.slides.add();s.background.fill='#F8FAFC';txt(s,'프로그래밍 방법론',{left:80,top:45,width:1000,height:40},{fontSize:'14pt',color:'#477087'});txt(s,title,{left:80,top:115,width:1120,height:85},{fontSize:'32pt',bold:true,color:'#10243B'});txt(s,body,{left:95,top:235,width:1080,height:370},{fontSize:'21pt',color:'#26384A'});txt(s,String(i+2).padStart(2,'0'),{left:1100,top:650,width:100,height:30},{fontSize:'12pt',color:'#607E91'});}
await (await PresentationFile.exportPptx(p)).save(output);
