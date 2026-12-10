// Build text sprites with the real brand fonts: visit every frame, collect text styles, render each alone on transparent bg.
const { chromium } = require('playwright'); const fs=require('fs'), path=require('path');
(async()=>{
  const b=await chromium.launch(); const p=await b.newPage({viewport:{width:1080,height:1920}});
  await p.goto('file://'+path.resolve(__dirname,'index.html')); await p.waitForFunction(()=>window.READY===true);
  const T=await p.evaluate(()=>window.T_END);
  for(let i=0;i<Math.round(T*30);i++) await p.evaluate(t=>window.render(t), i/30);
  // measure: find a live span per key
  const seen=await p.evaluate(()=>window.SEEN);
  const keys=Object.keys(seen); console.log('keys',keys.length);
  const PAD=34; const man={};
  const q=await b.newPage({viewport:{width:1400,height:500}});
  await q.goto('file://'+path.resolve(__dirname,'index.html')); await q.waitForFunction(()=>window.READY===true);
  for(const k of keys){
    const st=seen[k];
    const dim=await q.evaluate(({st,PAD})=>{
      document.documentElement.setAttribute('dir','ltr'); document.body.style.direction='ltr'; document.body.innerHTML=''; document.body.style.background='transparent'; document.documentElement.style.background='transparent';
      const d=document.createElement('div'); d.id='spr';
      Object.assign(d.style,{position:'absolute',left:'0',top:'0',padding:PAD+'px',whiteSpace:'nowrap',fontSize:st.fontSize,fontWeight:st.fontWeight,fontFamily:st.fontFamily,color:st.color,textShadow:st.textShadow,letterSpacing:st.letterSpacing,lineHeight:st.lineHeight,direction:st.direction});
      const sp=document.createElement('span'); sp.className='t'; sp.textContent=st.text; d.appendChild(sp); document.body.appendChild(d);
      return {w:sp.offsetWidth,h:sp.offsetHeight,W:d.offsetWidth,H:d.offsetHeight};
    },{st,PAD});
    await q.screenshot({path:`sprites/${k}.png`,omitBackground:true,clip:{x:0,y:0,width:dim.W,height:dim.H}});
    man[k]={w:dim.w,h:dim.h,pad:PAD,text:st.text};
  }
  fs.writeFileSync('sprites/manifest.js','window.SPRITES='+JSON.stringify(man)+';');
  await b.close();
})();
