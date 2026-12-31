// Pixel-level contact measurement for Sandao_Feel.html.
// For each hit: at every 60 Hz frame from 20 ticks before contact to 40 ticks after,
// render three isolations (player only, target only, both) and count the pixels where
// the player's ink and the target's ink coincide. A hit "detaches" if overlap is zero
// on every sampled frame.
const vm=require('node:vm'),fs=require('node:fs'),path=require('node:path');
const gfx=require('@napi-rs/canvas');
const outDir=path.join(__dirname,'out');fs.mkdirSync(outDir,{recursive:true});
const page=fs.readFileSync(path.join(__dirname,'../../game/Sandao_Feel.html'),'utf8');
const js=page.split('<script>')[1].split('</script>')[0];
const nop=()=>{},ctx=new Proxy({},{get:(t,k)=>t[k]??nop});
const element=()=>({hidden:true,dataset:{},getContext:()=>ctx,querySelector(){return this},setAttribute(k,v){this[k]=v},focus:nop,blur:nop,addEventListener(){},getBoundingClientRect:()=>({left:0,width:1440,height:685})});
const el={stage:element()};for(const m of page.matchAll(/id="([^"]+)"/g))el[m[1]]??=element();
const doc={...element(),hidden:false,getElementById:k=>el[k]};
let now=1000;const env={console,window:{...element()},document:doc,performance:{now:()=>now},requestAnimationFrame:nop,devicePixelRatio:1,inc:n=>now+=n,gfx};
vm.createContext(env);
(async()=>{
  const cut=js.indexOf('const $='),boot=js.indexOf('Promise.all(Object.values');
  const assets=vm.runInContext(js.slice(0,cut)+'sprites',env);
  for(const a of Object.values(assets))a[4]=await gfx.loadImage(Buffer.from(a[4].split(',')[1],'base64'));
  const M=1440,H=685,canvas=gfx.createCanvas(M,H);
  for(const n of ['getBoundingClientRect','addEventListener','focus'])canvas[n]=element()[n];
  el.stage=canvas;
  vm.runInContext(js.slice(cut,boot)+`
    init();
    const pc=gfx.createCanvas(${M},${H}),pcx=pc.getContext('2d');
    const ec=gfx.createCanvas(${M},${H}),ecx=ec.getContext('2d');
    function renderIsolated(target,hidePlayer,foeId){
      const savedHideP=measureHidePlayer,savedHideF=measureHideFoe;
      measureHidePlayer=hidePlayer;measureHideFoe=foeId;
      const savedC=c;
      // c is const; use the proxy trick: temporarily route all c.* calls to target
      // by swapping the canvas element's context is impossible, so instead we call
      // render() which writes to c, then copy pixels. To isolate, we re-render into
      // the SAME canvas three times and read pixels after each pass.
      render();
      measureHidePlayer=savedHideP;measureHideFoe=savedHideF;
    }
    // Since c is const and bound to the main canvas, isolation is done by rendering
    // three times into the main canvas and copying out the ink mask each time.
    function inkMask(hidePlayer,foeId){
      measureHidePlayer=hidePlayer;measureHideFoe=foeId;
      render();
      const img=c.getImageData(0,0,${M},Math.round(${H}*ratio)).data;
      const w=Math.round(${M}*ratio),h=Math.round(${H}*ratio);
      const mask=new Uint8Array(w*h);
      for(let i=0,j=0;i<img.length;i+=4,j++)mask[j]=img[i]<128?1:0;
      measureHidePlayer=false;measureHideFoe=null;
      return {mask,w,h};
    }
    this.overlapAt=(foeId)=>{
      const A=inkMask(false,null);   // full scene
      const P=inkMask(false,-1);     // player only (foeId=-1 draws no foe)
      const F=inkMask(true,foeId);   // target only
      // Overlap = pixels inked in both P and F.
      let n=0;const w=Math.min(P.w,F.w),h=Math.min(P.h,F.h);
      for(let y=0;y<h;y++)for(let x=0;x<w;x++){const i=y*P.w+x,k=y*F.w+x;if(P.mask[i]&&F.mask[k])n++}
      return n;
    };
    this.runAndMeasure=(seed,skin,phaseOffset)=>{
      style=skin;reset();shown=running=true;nowAt=performance.now();
      const results=[];let guard=0;
      const pending=new Map();
      let lastFrameIdx=-1;
      while(running&&guard++<80000){
        const d=g.bestSide();if(d&&g.free())press(d);
        tick();clock=g.world/HZ;
        const frameIdx=Math.floor((g.tick+phaseOffset)*60/200);
        if(frameIdx!==lastFrameIdx){
          lastFrameIdx=frameIdx;lastPose=posture();
          for(const ev of g.log)if(ev[1]==='hit'&&!ev._m){ev._m=true;pending.set(ev[2],{id:ev[2],name:ev[4],contactTick:ev[0],frames:[]})}
          for(const [id,rec] of pending){
            const f=g.foes.find(e=>e.id===id)||effects.find(e=>e.foe.id===id)?.foe;
            if(!f){pending.delete(id);continue}
            const dt=g.tick-rec.contactTick;
            if(dt>=-20&&dt<=40)rec.frames.push({dt,ov:overlapAt(id)});
            if(dt>40){results.push(rec);pending.delete(id)}
          }
        }
        if(g.end)break;
      }
      return results;
    };
  `,env);
  const out={};
  for(const skin of [0,1]){
    out[skin]=vm.runInContext(`runAndMeasure(201,${skin},0)`,env);
    const R=out[skin];
    const never=R.filter(r=>!r.frames.some(f=>f.ov>0)).length;
    const maxOv=R.map(r=>Math.max(0,...r.frames.map(f=>f.ov)));
    const avgMax=maxOv.reduce((a,b)=>a+b,0)/Math.max(1,R.length);
    console.log(`skin ${skin} (${skin?'线描':'墨绘'}): hits=${R.length} neverOverlapped=${never} avgMaxOverlap=${avgMax.toFixed(0)}px`);
    R.slice(0,8).forEach(r=>{const mx=Math.max(0,...r.frames.map(f=>f.ov));const at=r.frames.find(f=>f.ov===mx);console.log(`  #${r.id} ${r.name} max=${mx}px at dt=${at?at.dt:'-'}`)});
  }
  fs.writeFileSync(path.join(__dirname,'out/contact.json'),JSON.stringify(out));
  console.log('written feel-contact.json');
})().catch(e=>{console.error(e);process.exitCode=1});
