const vm=require('node:vm'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const paint=process.argv.includes('--paint'),gfx=paint?require('@napi-rs/canvas'):null;
const page=fs.readFileSync(path.join(__dirname,'../../Sandao_DuiZhao.html'),'utf8');
const js=page.split('<script>')[1].split('</script>')[0];
assert.ok(!page.includes('http:')&&!page.includes('https:'));
const el={},events={},audioCalls=[];let now=1000;
const nop=()=>{},ctx=new Proxy({},{get:(t,k)=>t[k]??nop});
const element=()=>({hidden:true,dataset:{},getContext:()=>ctx,querySelector(){return this},setAttribute(k,v){this[k]=v},focus:nop,blur:nop,addEventListener(k,f){events[k]=f},getBoundingClientRect:()=>({left:0,width:1440,height:685})});
const stage=paint?gfx.createCanvas(1440,685):element();if(paint){for(let n of ['getBoundingClientRect','addEventListener','focus'])stage[n]=element()[n]}
el.stage=stage;
for(const m of page.matchAll(/id="([^"]+)"/g))el[m[1]]??=element();
const doc={...element(),hidden:false,getElementById(k){assert.ok(el[k],'No element '+k);return el[k]}};
const audioNode=()=>{let param={setValueAtTime:nop,exponentialRampToValueAtTime:nop};return {frequency:param,threshold:{},attack:{},release:{},ratio:{},gain:param,pan:{},Q:{},connect:nop,disconnect:nop,start:t=>audioCalls.push(t),stop:nop}};
class AC{constructor(){this.sampleRate=44100;this.currentTime=0}createBuffer(){return {getChannelData:()=>new Float32Array(512)}}}
for(const key of ['createDynamicsCompressor','createGain','createBufferSource','createStereoPanner','createBiquadFilter','createOscillator'])AC.prototype[key]=audioNode;
const env={console,events,window:{...element(),AudioContext:AC},document:doc,performance:{now:()=>now},requestAnimationFrame:nop,devicePixelRatio:1,assert,inc:n=>now+=n,audioCalls,el,save:n=>fs.writeFileSync(path.join(__dirname,'duel-'+n+'.jpg'),stage.toBuffer('image/jpeg',95))};
vm.createContext(env);
(async()=>{
  const cut=js.indexOf('const $='),boot=js.indexOf('Promise.all(Object.values');
  const assets=vm.runInContext(js.slice(0,cut)+'sprites',env);
  assert.equal(Object.keys(assets).length,36);
  if(paint)for(const a of Object.values(assets))a[4]=await gfx.loadImage(Buffer.from(a[4].split(',')[1],'base64'));
  vm.runInContext(js.slice(cut,boot)+`\ninit();const keyboard=(code,repeat=false)=>events.keydown({code,repeat,preventDefault(){}});const click=k=>el[k].onclick({currentTarget:el[k]});const touch=x=>events.pointerdown({button:0,clientX:x,preventDefault(){}});function pass(ms,step=10){while(ms>1e-6){const u=Math.min(ms,step);frame(inc(u));ms-=u}}`,env);
  if(paint){vm.runInContext(`save('start');view(1);save('line');
    c.fillStyle=paper;c.fillRect(0,0,1440,685);let ix=0;for(const nm of ['guard','straight','kick','elbow','head','high','low','palm']){for(let i=0;i<2;i++){style=i;at(177+(ix%4)*354,161+Math.floor(ix/4)*342+i*168,0,.625);actor(P[nm],0,1);end()}ix++}save('poses');
    view(0);press(1);while(!g.hit)tick();render();save('hit');view(1);save('second');`,env);console.log('Decoded all sprites and exercised both renderers.');return}
  vm.runInContext(`
    const foil=new Duel(201);foil.lastMiss=0;foil.foes=foil.foes.filter(e=>e.side===-1);foil.key(1);assert.ok(foil.log.some(ev=>ev[1]==='riposte'));while(foil.lock>7)foil.step();assert.ok(foil.front(-1).wind>0);foil.key(-1);assert.ok(foil.buffer);for(let t=0;t<35;t++)foil.step();assert.ok(foil.log.some(ev=>ev[1]==='hold'));assert.ok(foil.hit===1&&foil.hurt===0);console.log('Recoverable flank counter: buffered correction beats the riposte');
    keyboard('KeyD');keyboard('KeyD',true);assert.equal(g.keys.length,1);pass(20);touch(125);assert.ok(g.buffer);pass(240);assert.equal(g.hit,2);assert.equal(g.d,-1);
    const snapshot=g.snapshot();click('line');click('motion');click('sound');assert.equal(g.snapshot(),snapshot);assert.ok(audioCalls.length>0);
    keyboard('Space');pass(300);assert.equal(snapshot,g.snapshot());keyboard('Space');pass(210);events.blur();assert.ok(paused);const stamp=g.tick;click('resume');pass(60);assert.ok(stamp<g.tick);
    click('how');const held=g.tick;pass(750);assert.equal(held,g.tick);click('close');pass(20);assert.equal(held+4,g.tick);
    console.log('Key edge, touch, buffered turn, muted sound, pressure pause, help and blur OK');
    click('playback');assert.ok(replay);let before=g.keys.length;touch(145);assert.equal(g.keys.length,before);pass(1500,1000/30);assert.equal(verified,true);assert.equal(g.snapshot(),archive.state);
    console.log('Partial replay matched including buffered input and pause');
    click('resume');touch(1333);pass(14000,1000/30);assert.equal(g.end,'败');keyboard('KeyP');pass(14000,1000/144);assert.equal(verified,true);console.log('Loss replay matched at 144 Hz');
    for(const h of [1,.8]){
      rate=h;reset();view(0);silent=false;gentle=false;
      let tries=0;while(running||!shown){let d=g.bestSide();if(d)press(d);pass(200/h,1000/60);if(++tries>350)throw Error('Hung fight')}
      assert.equal(g.end,'胜');assert.equal(g.hit,69);assert.equal(g.out,56);assert.equal(g.hp,6);assert.ok(!replay);
      const exact=archive.state;const moves=g.log.filter(a=>a[1]==='hit').length;
      for(let fps of [30,60,120,144]){let skin=style;keyboard('KeyP');assert.notEqual(style,skin);assert.ok(replay);assert.equal(rate,h);silent=!silent;gentle=!gentle;let toggleAt=400;while(running){frame(inc(1000/fps));if(g.tick>=toggleAt){view(style^1);toggleAt+=480}if(g.tick>=15000)throw Error('Hung playback')}
        assert.equal(verified,true);assert.equal(exact,g.snapshot());assert.equal(archive.state,exact)}
      console.log('Replay matched full state, contacts',moves,'at speed',h,'with 30/60/120/144 Hz render loops');
    }
    archive=null;reset();click('playback');assert.ok(replay.demo);pass(31000,25);assert.equal(g.end,'胜');assert.equal(verified,true);assert.equal(archive,null);
    click('compare');pass(31000,25);assert.equal(verified,true);assert.equal(archive,null);click('resume');assert.ok(!shown&&!replay);
    console.log('Demonstration replay, switched skin, return to live OK');
  `,env)
})().catch(e=>{console.error(e);process.exitCode=1});
