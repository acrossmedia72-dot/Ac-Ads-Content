const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const MIME={'.html':'text/html','.js':'text/javascript','.css':'text/css','.png':'image/png','.woff2':'font/woff2','.jpg':'image/jpeg'};
(async()=>{
 const [,,dir,out,fps,from,to,only]=process.argv;
 const b=await chromium.launch();
 const p=await b.newPage({viewport:{width:1080,height:1920}});
 p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>{if(m.type()==='error')console.log('CERR',m.text())});
 await p.route('http://reel.local/**',r=>{const f=path.join(dir,new URL(r.request().url()).pathname);r.fulfill({body:fs.readFileSync(f),contentType:MIME[path.extname(f)]||'application/octet-stream'});});
 await p.goto('http://reel.local/index.html');await p.evaluate(()=>window.ready);
 fs.mkdirSync(out,{recursive:true});
 if(only){for(const t of only.split(',')){const s=Date.now();await p.evaluate(t=>render(t),+t);await p.screenshot({path:`${out}/t_${t}.jpg`,type:'jpeg',quality:85});console.log(t,Date.now()-s,'ms');}}
 else{for(let i=+from;i<+to;i++){await p.evaluate(t=>render(t),i/+fps);await p.screenshot({path:`${out}/f_${String(i).padStart(5,'0')}.jpg`,type:'jpeg',quality:94});if(i%50==0)console.log('frame',i);}}
 await b.close();})();
