const {chromium}=require('playwright');
(async()=>{const [,,html,pdf,png]=process.argv;const b=await chromium.launch();const p=await b.newPage({viewport:{width:794,height:1123}});
await p.goto('file://'+html);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);
await p.pdf({path:pdf,width:'794px',height:'1123px',printBackground:true,margin:{top:0,bottom:0,left:0,right:0}});
const n=await p.evaluate(()=>document.querySelectorAll('.page').length);
for(let i=0;i<n;i++){const el=(await p.$$('.page'))[i];await el.screenshot({path:`${png}/p${String(i+1).padStart(2,'0')}.png`});}
console.log('pages',n);await b.close();})();
