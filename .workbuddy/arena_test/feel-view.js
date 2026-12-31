// Presentation for feel-core. Reads Feel state; owns no gameplay decisions.
const SEED=201,noiseRand=stream(717);
let audioRand,fxRand,g,clock=0,ready=false,ratio=1,H=720,ground=500,style=0,silent=false,rate=1;
let gentle=typeof matchMedia==='function'&&matchMedia('(prefers-reduced-motion: reduce)').matches;
let running=false,paused=false,replay=null,cursor=0,archive=null,example=null,nowAt=0,partial=0,verified=null,guide=false,shown=false,wasRunning=false;
let effects=[],echoes=[],camera=0,message='',msgTime=0,panDir=1,impact=0,force=0,gatherFrom=null,lastPose=null;
let measureHidePlayer=false,measureHideFoe=null;
const skinTitle=()=>style?'B · 线描':'A · 墨绘';
const tickMs=1000/HZ;
// Unarmed poses: pelvis, torso/head, two knees and soles, elbows, hands.
P.guard=[0,-85,.14,-.1, 43,-51,63,-12,-.08, -44,-52,-77,-11,-.08, 26,-97,62,-145, -42,-100,-4,-137,0];
P.gather=[-10,-72,-.12,.16, 48,-45,68,-12,0, -66,-46,-94,-12,-.2, -36,-91,-6,-114, 8,-90,51,-149,0];
P.elbow=[14,-69,.53,-.44, 56,-49,73,-10,.05,-37,-40,-87,-12,-.14, 96,-121,47,-136, -25,-86,17,-114,0];
P.palm=[22,-72,.44,-.32, 79,-42,97,-12,.04,-36,-39,-93,-15,-.25, 96,-97,140,-114, 41,-88,85,-102,0];
P.head[2]=.9;P.head[3]=.14;P.kick[8]=-.52;P.straight[20]=12;P.straight[21]=-98;
function resize(){const r=canvas.getBoundingClientRect();H=W*r.height/Math.max(r.width,1);ground=H*.71;ratio=clamp((devicePixelRatio||1)*r.width/W,.52,1.9);canvas.width=Math.round(W*ratio);canvas.height=Math.round(H*ratio);c.setTransform(ratio,0,0,ratio,0,0);c.lineJoin=c.lineCap='round';c.imageSmoothingEnabled=true}
function lineLeg(q,i,hx,hy){
  const [x,y,u,v,r]=q.slice(i,i+5);both(x,y,u,v,8);both(hx,hy,x,y,23);
  bone('vCalf',x,y,u,v,241,458,246,485,.62);bone('vPants',hx,hy,x,y,232,322,239,454,.77);
  at(u,v,r,-1,1);art('vFoot',0,0,245,488,.93);end();
}
function punchArm(q,i,sx,sy){
  let [ex,ey,x,y]=q.slice(i,i+4),r=Math.atan2(y-ey,x-ex);
  both(sx,sy,ex,ey,style?10:17);both(ex,ey,x,y,style?8:13);
  if(style){bone('vArm',sx,sy,ex,ey,282,242,291,294,.69);oval(x,y,10,9);oval(x,y,8,7,'white');art('vHand',x,y,275,336,.73,r-1.62)}
  else{at(sx,sy,Math.atan2(ey-sy,ex-sx)-2.54);art('sleeve',0,0,503,293,.42);end();oval(x,y,13,11);oval(x,y,10,9,'white');art('fist',x,y,645,268,.435,r+1.34)}
}
function actor(q,x,d,alpha=1){
  at(x,0,0,d,1);c.globalAlpha*=alpha;let [hx,hy,r,h]=q;
  const [nx,ny]=joint(hx,hy,r,-6,-61),[rx,ry]=joint(hx,hy,r,-21,-40),[fx,fy]=joint(hx,hy,r,9,-43);
  if(style){lineLeg(q,9,hx-9,hy+7);lineLeg(q,4,hx+9,hy+7)}
  else{leg(q,9,hx-10,hy+8,false);leg(q,4,hx+8,hy+9,true)}
  punchArm(q,18,rx,ry);both(hx,hy,nx,ny,style?25:33);
  if(style){at(hx,hy,r,-1,1);art('vCoat',0,0,243,310,.72,0,.69);stroke(226-243,-4,268-243,-3,7);shape([-16,0,-35,38,-21,35,-8,1]);shape([-11,1,3,35,9,38,-3,0]);end()}
  else art('body',hx,hy,563,384,.425,r);
  punchArm(q,14,fx,fy);
  if(style){at(nx,ny+2,h+r,-1,1);if(r>.76)art('vSide',0,0,847,213,.76);else art('vHead',0,0,250,211,.754);end()}
  else art('hair',nx,ny+1,548,229,.418,h+r);end();
}
// Pose selection. §3 animT drives the strike: the limb arrives exactly when the body does.
function posture(){
  const q=P.guard.slice(),breath=Math.sin(clock*6)*2;q[1]+=breath;q[17]+=breath*1.2;q[21]-=breath;
  if(g.pain)return tween(q,P.hurt,clamp(g.pain/18));
  if(g.lock&&!g.a)return tween(q,P.empty,clamp(g.lock/29));
  const a=g.a;if(!a)return q;
  const hit=P[TECH[a.name][10]];
  // Phase 1: wind-up (0 → .27 of the strike), then the limb travels (→ 1).
  const u=a.age<a.span?limit(a.animT,0,1):1;
  if(u<.27){const prep=a.travel>98||a.turning?P.dash:P.gather;return tween(gatherFrom||q,prep,ease(u/.27))}
  const prep=a.travel>98||a.turning?P.dash:P.gather;
  return tween(prep,hit,1-Math.pow(1-(u-.27)/.73,1.55));
}
function say(str,life=55){message=str;msgTime=g.tick+life}
function playEvent(type,z,dead,finish){
  if(type==='start'){
    gatherFrom=z.turning?P.guard:(lastPose||P.guard);if(z.travel>65)echoes.push({q:gatherFrom,x:z.start,d:z.d,born:g.world});
    wind(z.d);return;
  }
  if(type==='early'){say('稍早',27);return}
  if(type==='miss'||type==='open'){say(type==='open'?'露出破绽':'打空',48);wind(z);sfxMiss(z);return}
  if(type==='hurt'){
    impact=g.tick;force=1.19;panDir=-z.side;say('中招',56);snd(168,41,.23,.82,panDir,'triangle');snd(3270,133,.18,.68,panDir,'air');sfxHurt(panDir);return;
  }
  if(type!=='hit')return;
  const a=z,e=a.e,m=TECH[a.name],hard=a.hard,k=(hard?1.13:.86)*m[9];
  const x=g.x+a.d*a.reach,y=m[5];panDir=a.d;impact=g.tick;force=finish?1.85:hard?1:.6;
  const dust=Array.from({length:hard?26:14},(_,i)=>{const r=fxRand()*TAU,s=70+fxRand()*590;return [s*(Math.cos(r)+.5*a.d),s*Math.sin(r)-84,fxRand()*3.4+.9,fxRand()*.18+.1]});
  // Capture the foe's pose at the instant of contact. The reaction then evolves from
  // this pose instead of snapping to a preset, so the strike never visually detaches.
  const contactPose=foePose(e);
  effects.push({x,y,d:a.d,hard,k,finish,dead,born:g.world,mark:g.tick,dust,foe:{...e,run:false,wind:0,stun:0,swing:0,fly:true},ex:g.x+e.g*a.d,vx:m[6]*a.d*(.97+.07*fxRand()),vy:m[7],spin:m[8]*a.d,tech:a.name,contactPose});
  say(finish?'定局':!dead?'破架':e.left<=28?'截击':a.name,44);smack(a,hard,!dead);sfxHit(hard,finish,a.d,a.name);
}
// The foe's visible pose right now, used as the starting point of the reaction.
function foePose(e){return {g:e.g,side:e.side,scale:e.scale,kind:e.kind,run:e.run,stride:e.stride,stun:e.stun,swing:e.swing,wind:e.wind,id:e.id}}
function trail(f,u){
  at(f.x,f.y,0,f.d,1);c.globalAlpha=clamp(1-u*1.4)*.61;
  const sweep=f.tech==='扫腿'||f.tech==='挑拳';
  if(sweep){if(f.tech==='挑拳')c.rotate(-1.02);c.beginPath();c.moveTo(-231,15);c.quadraticCurveTo(-61,50,17,-18);c.quadraticCurveTo(-62,26,-231,15);c.fillStyle=ink;c.fill()}
  else for(let i=0;i<3;i++){let dy=(i-1)*10;shape([-143+23*i,dy+2,-20,dy-1,-3,dy,-30,dy+4],i===1?'#fff':'#252525')}
  end();
}
function onFloor(){
  stroke(40,0,W-40,0,1.45,'#b4b4b4');for(let i=-1;i<23;i++){let x=i*71-camera%71;stroke(x,6+i*i%4,x+9+(i*i*29)%52,5+i*i%4,1,'#d6d6d6');if(i%3)stroke(x+4,-5,x+20,-6,.9,'#d8d8d8')}
}
function targetMark(e,x){
  const threat=g.front(e.side)===e,w=e.wind,armed=g.target(e.side)===e;
  at(x,-e.scale*(e.kind==='a'?215:204)-(e.run?Math.abs(Math.sin(e.stride))*8:0));
  if(w>0&&threat){shape([0,-51,20,-30,0,-9,-20,-30]);words('!',0,-29,28,'center','#fff','Arial');stroke(-28,1,28,1,4,'#c7c7c7');stroke(-28,1,-28+w*56,1,4)}
  if(e.max>1){for(let j=0;j<e.hp;j++){const dx=(j-(e.hp-1)/2)*17,y=w?-68:-14;shape([dx-7,y,dx,y-8,dx+7,y,dx,y+8],armed?ink:'#777')}}
  end();
}
function drawLane(d){
  let e=g.target(d),lit=!!e,h=H*.066,hot=lit&&e.wind>0;
  at(g.x,h,0,d,1);let len=RANGE;
  if(lit){if(g.lock>8)c.globalAlpha=.32;shape([24,-2,len-19,-5,len,0,len-25,5,24,2]);shape([len-33,-15,len+5,0,len-36,15,len-20,0]);
    let v=e.g;shape([v-10,-24,v+10,-24,v,-9]);stroke(43,8,len-50,6,1.3,'#777');if(hot)stroke(34,12,len-27,12,3.5)}
  else{stroke(33,0,len,0,2,'#bcbcbc');stroke(len,-6,len,5,2,'#aaa')}
  end();
}
function scene(){
  let age=(g.tick-impact)/HZ,j=gentle?0:force*Math.exp(-age*26),s=clamp(H/637,.76,1.17),z=s*(1+j*.052);
  let ox=mid+Math.sin(g.tick*2.11)*j*6+panDir*j*7,oy=ground+j*Math.cos(g.tick*2.74)*5;
  at(0,ground);onFloor();end();
  at(ox,oy,0,z);c.translate(-camera,0);
  drawLane(-1);drawLane(1);
  // Enemies far from the player are drawn first.
  for(const e of g.foes.slice().sort((a,b)=>b.g-a.g)){
    if(measureHideFoe!==null&&e.id!==measureHideFoe)continue;
    const x=g.x+e.side*e.g;if(Math.abs(x-camera)*z>900)continue;
    c.globalAlpha=clamp(1-(e.g-RANGE)/455,.22,1);oval(x,0,88,5,'#0002');enemy({...e,x});if(measureHideFoe===null)targetMark(e,x);c.globalAlpha=1;
  }
  // Fallen foes fly along a path that starts at the contact pose.
  for(const f of effects)if(f.dead){if(measureHideFoe!==null&&f.foe.id!==measureHideFoe)continue;let t=(g.world-f.born)/HZ;if(t>.72)continue;
    const a=Math.max(0,t-.017),y=Math.min(48,-f.vy*a+1014*a*a);
    c.globalAlpha=clamp(Math.min(1,(.69-t)*3,1.2-y/40));
    // First 40ms: evolve from the contact pose into the flight pose.
    const cp=f.contactPose;if(cp&&t<.04){const blend=t/.04;enemy({...f.foe,x:mix(f.ex,f.ex+f.vx*.04,blend),y:0,angle:0,stun:.68*(1-blend),wind:cp.wind*(1-blend),swing:cp.swing*(1-blend),run:cp.run,stride:cp.stride})}
    else enemy({...f.foe,x:f.ex+f.vx*a,y,angle:a*f.spin,stun:t<.024?.68:0});
    c.globalAlpha=1;
    at(f.ex+f.d*(70+340*t),-145-507*t+1090*t*t,f.d*t*15,.39*f.d,.39);c.globalAlpha=clamp(2-t*3);art(f.foe.kind+'Blade',0,0,700,190,1);end();
  }
  oval(g.x,0,108,6,'#0002');oval(g.x,-1,78,4,'#0002');
  if(!gentle)for(const e of echoes){const age=g.world-e.born;if(age<=24)actor(e.q,e.x,e.d,.17*(1-age/24))}
  if(!measureHidePlayer)actor(lastPose||P.guard,g.x,g.d,g.inv>0&&!g.pain&&Math.sin(clock*47)<0?.54:1);
  if(measureHideFoe!==null){
    // Measurement mode: only the named foe is drawn, and only as a silhouette.
    const f=g.foes.find(e=>e.id===measureHideFoe);if(f){c.globalAlpha=1;enemy({...f,x:g.x+f.side*f.g})}
  }
  for(const f of effects){const t=(g.world-f.born)/HZ;if(t>.34)continue;
    if(t<.124){trail(f,t/.124);at(f.x,f.y,0,.76);star({...f,x:0,y:0,t,life:.128});end()}
    for(const [vx,vy,w,life] of f.dust){if(t>=life)continue;const x=f.x+vx*t,y=f.y+vy*t+318*t*t;c.globalAlpha=clamp(1-t/life);shape([x-w,y,x-vx*.028,y-vy*.028,x+w,y+w]);c.globalAlpha=1}
  }
  end();
}
function hud(){
  const compact=H<600,top=H*.088,stage=Math.min(3,Math.floor(g.out/14));
  words('第 '+['一','二','三','四'][stage]+' 阵  /  '+ROUND[stage],55,top,24,'left',ink,brush,800);
  for(let n=0;n<LIFE;n++){let x=54+n*29,y=top+28;shape([x,y+5,x+9,y-6,x+27,y-6,x+18,y+5],n<g.hp?ink:'#dadada')}
  words('击退   '+String(g.out).padStart(2,'0')+'  /  56',1384,top,23,'right',ink,keyFont,600);
  stroke(1202,top+27,1385,top+27,3,'#d3d3d3');if(g.out)stroke(1202,top+27,1202+183*g.out/COUNT,top+27,4);
  if(!shown){
    let sz=clamp(H*.149,60,127),y=H*.142;slashText('手 感',mid,y,sz,-.064);stroke(mid-sz*1.16,y+sz*.64,mid+sz*1.09,y+sz*.54,3.4);stroke(mid-sz*.69,y+sz*.69,mid+sz*1.19,y+sz*.58,1.25);
    words('快 活 门   /   徒 手 试 招',mid,y+sz*1.01,compact?17:20,'center','#555',keyFont,500);
  }else{
    const sz=clamp(H*.11,49,92),y=H*.098;words(String(g.combo).padStart(2,'0'),mid,y,sz,'center',ink,'Georgia,serif',900);words('连  击',mid,y+sz*.74,18,'center','#666',keyFont,600);
    if(g.tick<msgTime){at(mid+107,y+4,-.13);c.globalAlpha=clamp((msgTime-g.tick)/12);words(message,0,0,compact?28:36,'left');end()}
    if(replay)words(replay.demo?'示范 · 自动出招':'回看 · 已锁定输入',mid,H*.247,19,'center','#666',keyFont,600);
  }
  for(let d of [-1,1]){
    const on=!!g.target(d)&&g.lock<=8,k=g.keys.at(-1),lit=!!k&&k[1]===d&&g.tick-k[0]<16;
    at(mid+355*d,H*.899,0,lit?.93:1);if(on){shape([-88,-24,85,-29,79,17,88,23,-88,26,-81,10]);stroke(-88,31,67,27,1.3)}else stroke(-78,28,70,25,1.8,'#bbb');
    words(d<0?'←  A':'D  →',0,-1,32,'center',on?'white':'#aaa',keyFont);end();
  }
  if(!shown){words('哪侧变黑，就打哪侧',mid,H*.882,25,'center',ink,keyFont,700);words('按 A / D 或点左右半屏开打',mid,H*.938,19,'center','#555',keyFont,500)}
  else{words('最佳 '+g.best+' 连击    /    打空 '+g.miss,mid,H*.899,20,'center','#444',keyFont,500)}
}
function render(){if(!ready)return;c.setTransform(ratio,0,0,ratio,0,0);c.globalAlpha=1;c.fillStyle=paper;c.fillRect(0,0,W,H);scene();hud()}
function sync(){
  $('g2').setAttribute('aria-pressed',String(!style));$('line').setAttribute('aria-pressed',String(!!style));
  $('status').textContent=(replay?(replay.demo?'示范':'回看'):shown?'实战':'试打')+'　/　'+skinTitle();
  $('sound').dataset.off=String(silent);$('motion').textContent=gentle?'震动：关':'震动：开';$('tempo').textContent=rate.toFixed(1)+'×';
  $('tempo').disabled=shown&&running;$('playback').disabled=!!replay&&running;
  $('playback').querySelector('span').textContent=archive||shown&&!replay?'换人回看':'看示范';
  $('pause').disabled=!shown||!!g.end;$('restart').disabled=false;
}
function reset(tape=null){
  g=new Feel(tape?tape.seed:SEED,playEvent);clock=0;camera=0;lastPose=P.guard;fxRand=stream(14);audioRand=stream(89);message='';msgTime=0;impact=-100;force=0;effects=[];echoes=[];
  replay=tape;verified=null;cursor=0;partial=0;paused=false;running=shown=!!tape;nowAt=performance.now();$('panel').hidden=true;
  if(tape){rate=tape.speed;applyTape()}sync();render();
}
function record(){return {seed:g.seed,speed:rate,keys:g.keys.map(k=>k.slice()),duration:g.tick,state:stateOf(g),demo:false}}
function stateOf(g){return JSON.stringify([g.seed,g.tick,g.world,g.beat,g.index,g.x,g.d,g.hp,g.hit,g.out,g.miss,g.hurt,g.best,g.combo,g.turns,g.last,g.lastMiss,g.freeze,g.lock,g.inv,g.pain,g.prev,g.end,g.closing,g.a&&{d:g.a.d,age:g.a.age,span:g.a.span,name:g.a.name,e:g.a.e.id},g.haltSpeed,g.haltLeft,g.foes.map(e=>[e.id,e.side,e.g,e.hp,e.wait,e.armed,e.left,e.stun,e.swing,e.wind,e.rush||false]),g.keys.length,g.log.length])}
function sample(){
  const a=new Feel(SEED);
  while(!a.end&&a.tick<12000){const d=a.bestSide();if(d&&a.free())a.key(d);a.step()}
  return {seed:a.seed,keys:a.keys,duration:a.tick,speed:rate,state:stateOf(a),demo:true};
}
function applyTape(){while(cursor<replay.keys.length&&replay.keys[cursor][0]===g.tick){g.key(replay.keys[cursor++][1]);lastPose=posture()}}
function panel(){
  $('panel').hidden=false;let done=!paused;
  $('tag').textContent=skinTitle()+'　/　'+(replay?(replay.demo?'动作示范':'同局回看'):'徒手过招');
  $('heading').textContent=!done?'歇口气':replay?'回看到此':g.end==='胜'?'收工！':'再来过';
  const result=verified===null?'':verified?'　·　战斗记录一致':'　·　校验不同，请勿比较';
  $('detail').innerHTML=`击退 ${g.out} 人　·　命中 ${g.hit}　·　最佳 ${g.best} 连击<br>打空 ${g.miss}　·　挨打 ${g.hurt}　·　${(g.tick/HZ/rate).toFixed(1)} 秒${result}`;
  $('resume').textContent=done?'亲手再打':'继续';$('compare').textContent=replay?'换回造型再看':'换人回看';$('compare').hidden=!!replay&&!done;$('again').hidden=done;
}
function finish(){running=false;paused=false;if(replay)verified=cursor===replay.keys.length&&stateOf(g)===replay.state;else if(g.keys.length)archive=record();sync();render();panel()}
function tick(){
  g.step();clock=g.world/HZ;camera+=clamp((g.x-camera)*.058,-20,20);camera=clamp(camera,g.x-181,g.x+181);
  effects=effects.filter(e=>g.world-e.born<148);echoes=echoes.filter(e=>g.world-e.born<25);lastPose=posture();
  if(replay)applyTape();if(g.end||replay&&g.tick>=replay.duration)finish();
}
function advance(now){
  const elapsed=clamp(now-nowAt,0,180);nowAt=Math.max(now,nowAt);if(!running||paused||guide)return;
  partial+=elapsed*rate;while(partial+1e-8>=tickMs&&running){partial-=tickMs;tick()}
}
function press(d){
  if(!ready||guide||paused||replay||g.end||!$('panel').hidden)return;
  unlock();if(!sfxReady)sfxUnlock();const now=performance.now();if(!shown){shown=running=true;nowAt=now;sync()}else advance(now);
  if(!running)return;g.key(d);lastPose=posture();render();
}
function view(v){style=v;sync();render();if(!$('panel').hidden)panel()}
function playback(){
  if(guide||!ready||replay&&running)return;
  if(!replay&&shown){advance(performance.now());archive=record()}
  let tape=replay||archive;if(!tape){const keep=rate;rate=1;example=sample();rate=keep;tape=example}else style^=1;
  unlock();if(!sfxReady)sfxUnlock();reset(tape);if(tape.duration===0)finish();
}
function restart(){if(guide||!ready)return;if(shown&&!replay&&g.keys.length&&g.tick>0)archive=record();reset()}
function toggle(){
  if(!ready||guide||!shown)return;if(!running){restart();return}
  if(!paused){advance(performance.now());if(!running)return;paused=true;panel()}
  else{paused=false;nowAt=performance.now();$('panel').hidden=true}sync();
}
function help(on){if(on){if(guide)return;advance(performance.now());wasRunning=running&&!paused;guide=true;$('guide').hidden=false}
  else{guide=false;$('guide').hidden=true;nowAt=performance.now();if(wasRunning&&document.hidden)toggle()}}
function sound(){silent=!silent;if(!silent){unlock();snd(460,100,.08,.16,0,'triangle')}sync()}
function full(){try{const x=document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen();if(x)x.catch(()=>{$('fs').hidden=true})}catch{$('fs').hidden=true}}
function blurGame(){if(running&&!paused&&!guide)toggle()}
function frame(t){advance(t);if(running&&!paused&&!guide)render();requestAnimationFrame(frame)}
function init(){
  ready=true;resize();reset();if(!document.fullscreenEnabled)$('fs').hidden=true;
  const buttons={g2:()=>view(0),line:()=>view(1),restart,again:restart,resume:toggle,pause:toggle,sound,fs:full,compare:playback,playback,how:()=>help(true),close:()=>help(false),motion:()=>{gentle=!gentle;sync();render()},tempo:()=>{rate=rate===1?.8:1;restart()}};
  for(const [id,f] of Object.entries(buttons))$(id).onclick=e=>{e.currentTarget.blur();f()};
  canvas.addEventListener('pointerdown',e=>{if(e.button!==0&&e.button!==2)return;e.preventDefault();canvas.focus({preventScroll:true});const r=canvas.getBoundingClientRect();press(e.clientX<r.left+r.width/2?-1:1)});
  canvas.oncontextmenu=e=>e.preventDefault();
  const keys={KeyA:()=>press(-1),ArrowLeft:()=>press(-1),KeyD:()=>press(1),ArrowRight:()=>press(1),KeyV:()=>view(style^1),KeyR:restart,KeyP:playback,KeyF:full,KeyM:sound,Space:toggle,Escape:toggle};
  document.addEventListener('keydown',e=>{if(e.metaKey||e.ctrlKey||e.altKey)return;if(guide){if(e.code==='Escape')help(false);return}const fn=keys[e.code];if(!fn||e.code==='Space'&&e.target&&e.target.tagName==='BUTTON')return;e.preventDefault();if(!e.repeat)fn()});
  window.addEventListener('blur',blurGame);document.addEventListener('visibilitychange',()=>{if(document.hidden)blurGame()});window.addEventListener('resize',()=>{resize();render()});requestAnimationFrame(frame);
}
Promise.all(Object.values(sprites).map(async a=>{let img=new Image();img.src=a[4];await img.decode();a[4]=img})).then(init).catch(e=>{console.error(e);$('panel').hidden=false;$('heading').textContent='角色载入失败';$('detail').textContent='请在新版浏览器中重新打开。';$('resume').textContent='重新载入';$('resume').onclick=()=>location.reload()});
