const vm=require('node:vm'),fs=require('node:fs'),assert=require('node:assert/strict'),path=require('node:path');
const html=process.argv.includes('--html');
const src=html?fs.readFileSync(path.join(__dirname,'../../Sandao_DuiZhao.html'),'utf8').split('/*CORE*/')[1]:fs.readFileSync(path.join(__dirname,'duel-core.js'),'utf8');
vm.runInNewContext(src+`
const stats=(arr)=>[.5,.95,1].map(p=>{const a=arr.slice().sort((x,y)=>x-y);return a[Math.floor((a.length-1)*p)]});
function trial(seed,pol,gap){
  const g=new Duel(seed);let wait=0,longest=0,open=0,dual=0,quiet=0,next=0,phase=-1,chosen=0,back=0,minDist=Infinity,peak=0;
  while(!g.end&&g.tick<16000){
    const l=g.target(-1),r=g.target(1);
    if(g.free()){open++;if(l&&r)dual++;if(!l&&!r){quiet++;longest=Math.max(longest,++wait)}else wait=0}else wait=0;
    if(g.tick>=next){let d=0;
      if(pol==='best')d=g.bestSide();
      if(pol==='react'||pol==='commit'){
        if(!r&&!l)phase=-1;
        else if(phase<0){phase=g.tick;chosen=g.bestSide()}
        else if(g.tick>=phase+gap){d=pol==='commit'?chosen:g.bestSide();phase=-1}
      }
      if(pol==='alt')d=g.keys.length%2?-1:1;
      if(pol==='repeat')d=g.keys.length%4<2?1:-1;
      if(pol==='side')d=1;
      if(d){g.key(d);next=g.tick+(['react','commit'].includes(pol)?0:gap)}
    }
    const a=g.a,old=g.x;g.step();
    if((g.x-old)*g.d<-1e-6)back++;
    if(g.a&&g.a.age===g.a.span&&!g.a.e.hp){let m=techniques[g.a.name];assert.ok(Math.abs(g.a.e.g-g.a.reach-m[3]*g.a.e.scale)<.01)}
    for(let e of g.foes){minDist=Math.min(minDist,e.g);assert.ok(Number.isFinite(e.g)&&e.g>=130)}
    peak=Math.max(peak,g.foes.length);
  }
  assert.ok(g.end);assert.ok(g.out!==56||g.hit===69);assert.equal(back,0);
  let hits=g.log.filter(a=>a[1]==='hit');
  return {win:+(g.end==='胜'),clean:+(g.hurt===0),hurt:g.hurt,miss:g.miss,hit:g.hit,out:g.out,duration:(g.tick-(g.end==='胜'?92:0))*5,open:open*5,quiet:quiet*5,longest:longest*5,dual:dual*5,raw:g.keys.length,back,peak,minDist,hits,lat:hits.map(a=>5*(a[0]-a[5])),diff:hits.slice(1).map((a,i)=>5*(a[0]-hits[i][0]))};
}
const policies=[['best',40],['react',46],['alt',28],['alt',40],['repeat',40],['side',40],['commit',60],['commit',52],['alt',15]];
for(let [pol,gap] of policies){
  const rows=Array.from({length:24},(_,i)=>trial(201+i,pol,gap));
  const sum=k=>rows.reduce((a,b)=>a+b[k],0),mean=k=>+(sum(k)/24).toFixed(1);
  console.log(pol,gap*5,JSON.stringify({win:sum('win'),clean:sum('clean'),hurt:mean('hurt'),miss:mean('miss'),out:mean('out'),hit:mean('hit'),duration:mean('duration'),open:mean('open'),quiet:mean('quiet'),worstGap:Math.max(...rows.map(r=>r.longest)),dual:mean('dual'),back:sum('back'),pressHit:stats(rows.flatMap(r=>r.lat)),interval:stats(rows.flatMap(r=>r.diff)),moves:[...new Set(rows.flatMap(r=>r.hits.map(a=>a[4])))].length}));
  if(strict){if(pol==='best'||pol==='react')assert.equal(sum('clean'),24);if(['alt','repeat'].includes(pol)){assert.equal(sum('clean'),0);assert.ok(sum('win')<=6)}if(pol==='side')assert.equal(sum('win'),0)}
}
if(sweep){let a=[];for(let ms=55;ms<=300;ms+=10){let wins=0,clean=0;for(let i=0;i<8;i++){let r=trial((unseen?801:401)+i,'alt',ms/5);wins+=r.win;clean+=r.clean}if(wins)a.push([ms,wins,clean])}console.log('Additional seeds: wins / 200',a.reduce((n,x)=>n+x[1],0),'undamaged',a.reduce((n,x)=>n+x[2],0),'periods with any wins / 8',a)}
`,{console,assert,strict:process.argv.includes('--strict'),sweep:process.argv.includes('--sweep'),unseen:process.argv.includes('--unseen')});
