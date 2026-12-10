// usage: node render.js <outdir> <fps> [start end] [times...]
const { chromium } = require('playwright');
const fs=require('fs'), path=require('path');
(async()=>{
  const out=process.argv[2]; const fps=+process.argv[3]; const list=process.argv.slice(4).map(Number);
  fs.mkdirSync(out,{recursive:true});
  const b=await chromium.launch({args:['--allow-file-access-from-files']});
  const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
  await p.goto('file://'+path.resolve(__dirname,'index.html')+(process.env.Q||''));
  p.on('console',m=>{ if(m.text().startsWith('MISSING')) console.log(m.text()); });
  await p.waitForFunction(()=>window.READY===true);
  await p.waitForTimeout(300);
  const T=await p.evaluate(()=>window.T_END);
  let times = list.length? list : Array.from({length:Math.round(T*fps)},(_,i)=>i/fps);
  if(process.env.SHARD){ const [k,n]=process.env.SHARD.split('/').map(Number); times=times.filter((_,i)=>i%n===k); }
  for(const t of times){
    await p.evaluate(t=>window.render(t),t);
    await p.evaluate(()=>Promise.all([...document.images].map(i=>i.complete&&i.naturalWidth?0:i.decode().catch(()=>{}))));
    const idx = list.length? t.toFixed(2) : String(Math.round(t*fps)).padStart(4,'0');
    await p.screenshot({path:`${out}/f_${idx}.jpg`,type:'jpeg',quality:92});
  }
  await b.close();
})();
