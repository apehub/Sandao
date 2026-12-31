const $=id=>document.getElementById(id),canvas=$('stage'),c=canvas.getContext('2d',{alpha:false});
const W=1440,mid=W/2,PI=Math.PI,TAU=2*PI,ink='#111',paper='#fafafa',clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),mix=(a,b,t)=>a+(b-a)*t,ease=x=>x*x*(3-2*x),rand=(x,y)=>x+(y-x)*Math.random(),pick=a=>a[Math.floor(Math.random()*a.length)];
let gentle=typeof matchMedia==='function'&&matchMedia('(prefers-reduced-motion: reduce)').matches;
let H=810,ground=585,ratio=1,ready=false,speed=1,training=false,silent=false,paused=false,started=false,finished='',lastTime=0,clock=0,decorTime=0,camera=0,zoom=1,kick=0,shake=0,hitDir=1,stop=0,flash=0,black=0,slow=0,freezeEnd=0,uiTime=0,notice='',lastMove='',enemies=[],flying=[],bits=[],swoops=[],ghosts=[],hitMarks=[],keys={},count=0,down=0,seq=0,streak=0,record=0,miss=0,received=0,perfects=0,doneAt=0,firstT=0,foeId=0,buffer=null,p,topLine=0,paceHold=0,finalTimer=0;
const keyFont='"Microsoft YaHei",Arial,sans-serif',brush='KaiTi,STKaiti,"Kaiti SC",FangSong,serif';
function size(){let r=canvas.getBoundingClientRect();H=W*r.height/Math.max(1,r.width);ground=H*.72;ratio=clamp(devicePixelRatio*r.width/W,.6,1.8);canvas.width=Math.round(W*ratio);canvas.height=Math.round(H*ratio);c.setTransform(ratio,0,0,ratio,0,0);c.lineJoin=c.lineCap='round';c.imageSmoothingEnabled=true}
function at(x=0,y=0,rot=0,sx=1,sy=sx){c.save();c.translate(x,y);if(rot)c.rotate(rot);if(sx!==1||sy!==1)c.scale(sx,sy)}function end(){c.restore()}
function stroke(x,y,u,v,w,col=ink){c.beginPath();c.moveTo(x,y);c.lineTo(u,v);c.strokeStyle=col;c.lineWidth=w;c.stroke()}
function shape(pts,col=ink){c.beginPath();for(let i=0;i<pts.length;i+=2)i?c.lineTo(pts[i],pts[i+1]):c.moveTo(pts[i],pts[i+1]);c.closePath();c.fillStyle=col;c.fill()}
function oval(x,y,w,h,col=ink){c.beginPath();c.ellipse(x,y,Math.max(0,w),Math.max(0,h),0,0,TAU);c.fillStyle=col;c.fill()}
function words(t,x,y,s,align='center',col=ink,font=brush,bold=900){c.fillStyle=col;c.font=bold+' '+s+'px '+font;c.textAlign=align;c.textBaseline='middle';c.fillText(t,x,y)}
function slashText(t,x,y,s,angle=-.075,col=ink){at(x,y,angle);c.transform(1,0,-.13,1,0,0);words(t,0,0,s,'center',col);words(t,1.3,1,s,'center',col);end()}
function art(n,x,y,ox,oy,k,rot=0,ky=k){let [l,t,w,h,img]=sprites[n];at(x,y,rot,k,ky);c.drawImage(img,l-ox,t-oy,w,h);end()}
function bone(n,x,y,tx,ty,ox,oy,bx,by,width){let a=Math.atan2(ty-y,tx-x),b=Math.atan2(by-oy,bx-ox);at(x,y,a,Math.hypot(tx-x,ty-y)/Math.hypot(bx-ox,by-oy),width);c.rotate(-b);let [l,t,w,h,img]=sprites[n];c.drawImage(img,l-ox,t-oy,w,h);end()}
function joint(x,y,r,a,b){return [x+a*Math.cos(r)-b*Math.sin(r),y+a*Math.sin(r)+b*Math.cos(r)]}
// Sound is generated at contact. All nodes are non-musical, short percussion or air bursts.
let ac,bus,noise;
function unlock(){if(silent)return;try{if(!ac){ac=new (window.AudioContext||window.webkitAudioContext)({latencyHint:'interactive'});bus=ac.createDynamicsCompressor();bus.threshold.value=-12;bus.ratio.value=5;bus.attack.value=.002;bus.release.value=.11;bus.connect(ac.destination);noise=ac.createBuffer(1,Math.ceil(ac.sampleRate*.75),ac.sampleRate);let a=noise.getChannelData(0);for(let i=0;i<a.length;i++)a[i]=Math.random()*2-1}if(ac.state==='suspended')ac.resume().catch(()=>{})}catch{silent=true;sync()}}
function snd(f,to,time,amp,d,kind='air',delay=0,attack=.002,q=.85){if(!ac||silent||!noise)return;let t=ac.currentTime+delay,g=ac.createGain(),pan=ac.createStereoPanner?ac.createStereoPanner():ac.createGain(),src,mod;if(pan.pan)pan.pan.value=d*.28;pan.connect(bus);g.connect(pan);if(kind==='air'){src=ac.createBufferSource();src.buffer=noise;mod=ac.createBiquadFilter();mod.type='bandpass';mod.Q.value=q;src.connect(mod);mod.connect(g)}else{src=ac.createOscillator();mod=src;src.type=kind;src.connect(g)}mod.frequency.setValueAtTime(f,t);mod.frequency.exponentialRampToValueAtTime(to,t+time);g.gain.setValueAtTime(.0001,t);g.gain.exponentialRampToValueAtTime(amp,t+attack);g.gain.exponentialRampToValueAtTime(.0001,t+time);src.start(t);src.stop(t+time+.006);src.onended=()=>{src.disconnect();g.disconnect();pan.disconnect();if(src!==mod)mod.disconnect()}}
function wind(d,blade=false){snd(blade?3500:1200,blade?570:220,.141,blade?.34:.2,d,'air',0,.019,.56)}
function smack(a,hard,guard){const d=a.d,b=a.name==='斜斩',w=hard?1.26:1,base=a.name==='铁头' ? 340:a.name==='横踹'?152:215;let f=rand(.86,1.12);snd(base*f,43,.17*w,.92*w,d,'sine');snd(630*f,88,.057,.46,d,'triangle');snd(1700*f,230,.115,1.06,d,'air',0,.001,.48);snd(7600,2300,.052,.71,d,'air',.002);snd(510,98,.216*w,.81*w,d,'air',.009,.004,.6);if(hard){snd(128,31,.305,1.05,d,'sine',.026);snd(3260,195,.27,.55,d,'air',.025,.005,.44)}if(b||guard){for(let i=0;i<3;i++)snd([1387,2311,3680][i]*f,[1050,1890,3420][i]*f,.31-i*.048,.16-i*.03,d,'sine',.006);snd(7550,1150,.21,.42,d,'air',0,.003,3)}else if(a.name==='铁头'){snd(440,290,.129,.42,d,'sine',.011)}else if(a.name==='挑拳')snd(225,460,.14,.26,d,'air',.01)}
// Independent contact poses: pelvis, torso/head, two knees and soles, elbows, hands and steel.
const P={
 guard:[0,-82,.08,-.04, 51,-48,63,-12,-.05, -50,-44,-83,-12,-.04, 22,-95,52,-134, -56,-92,-72,-113,2.91],
 dash:[2,-64,.76,-.42, 71,-52,51,-11,.2, -72,-42,-128,-21,-.52, 10,-79,40,-99, -50,-86,-94,-72,3.01],
 gather:[-18,-71,-.22,.13, 34,-43,66,-12,-.04, -66,-50,-90,-12,-.14, -24,-80,7,-96, -58,-124,-87,-154,3.95],
 straight:[28,-68,.61,-.29, 85,-55,94,-12,0, -42,-45,-99,-14,-.24, 102,-127,163,-127, -7,-72,-52,-88,2.97],
 high:[10,-84,.13,-.23, 62,-55,77,-11,0, -51,-54,-90,-15,-.2, 76,-92,106,-161, -62,-97,-89,-111,3.58],
 kick:[7,-93,-.56,.43, 84,-115,161,-126,-.78, -32,-50,-56,-13,.12, 12,-108,43,-141, -83,-103,-113,-79,3.35],
 low:[-3,-39,.52,-.51, 79,-31,154,-19,-.56, -59,-22,-99,-11,.07, 43,-54,78,-22, -66,-63,-106,-62,3.49],
 head:[16,-78,1.04,.17, 58,-49,81,-12,0, -45,-43,-94,-12,-.23, 7,-58,-30,-69, -31,-97,-76,-83,3.25],
 draw:[-12,-77,-.14,.04, 48,-49,73,-12,0, -61,-46,-95,-12,-.12, 37,-123,52,-164, -65,-142,-53,-202,3.65],
 blade:[19,-72,.57,-.36, 77,-48,98,-12,.08, -49,-48,-90,-12,-.17, 54,-76,94,-96, 75,-104,124,-103,-.21],
 hurt:[-18,-67,-.6,-.23, 28,-45,59,-10,.01, -71,-46,-94,-12,-.21, 35,-104,62,-146, -82,-133,-95,-173,4.06],
 empty:[18,-61,.78,-.3, 71,-50,77,-10,0, -38,-46,-88,-12,-.19, 87,-83,121,-50, -36,-65,-78,-84,2.94]
};
const moves={
 '直拳':['straight',173,-127,32,1.04,794,345,4.8], '挑拳':['high',112,-164,47,1.18,534,755,8.6], '横踹':['kick',179,-149,39,1.27,1190,414,6.7], '扫腿':['low',189,-28,51,1.1,768,465,-10.7], '铁头':['head',146,-139,44,1.32,807,545,9.8], '斜斩':['blade',273,-123,37,1.21,1000,530,7.5]
};
function tween(a,b,t){return a.map((x,i)=>mix(x,b[i],t))}
function both(x,y,u,v,w,fill='#fff'){stroke(x,y,u,v,w+4);stroke(x,y,u,v,w,fill)}
function leg(q,i,hx,hy,front){let [x,y,u,v,r]=q.slice(i,i+5);let black=front?'#2a2a2a':'#101010';both(hx,hy,x,y,28,black);both(x,y,u,v,12,'#eee');if(front){bone('hcalf',x,y,u,v,589,504,598,548,.396);bone('hleg',hx,hy,x,y,593,443,587,499,.414);art('hshoe',u,v,596,551,.429,r)}else{bone('hshin',x,y,u,v,476,504,454,546,.414);bone('hthigh',hx,hy,x,y,522,434,481,495,.392);art('hboot',u,v,453,553,.405,r)}}
function arm(q,i,sx,sy,sword){let [e,f,x,y]=q.slice(i,i+4),a=Math.atan2(y-f,x-e);both(sx,sy,e,f,18);both(e,f,x,y,14);at(sx,sy,Math.atan2(f-sy,e-sx)-2.54);art('sleeve',0,0,503,293,.42);end();if(sword){let v=q[22];at(x,y,v);stroke(-28,0,26,0,10);for(let j=-25;j<18;j+=6)stroke(j,3,j+2,-3,1.5,'#666');art('sabre',22,0,487,241,-.402,-.02,.402);end()}oval(x,y,13,11);oval(x,y,10.8,9.5,'white');art('fist',x,y,645,268,.43,sword?q[22]:a+1.34)}
function hero(q,x,d,fade=1){at(x,0,0,d,1);c.globalAlpha*=fade;let [hx,hy,r,h]=q;let [nx,ny]=joint(hx,hy,r,-6,-61),[rx,ry]=joint(hx,hy,r,-21,-40),[fx,fy]=joint(hx,hy,r,9,-43);leg(q,9,hx-10,hy+8,false);leg(q,4,hx+8,hy+9,true);let bladeFront=q[22]<1.35;if(!bladeFront)arm(q,18,rx,ry,true);both(hx,hy,nx,ny,33);art('body',hx,hy,563,384,.425,r);arm(q,14,fx,fy,false);if(bladeFront)arm(q,18,rx,ry,true);art('hair',nx,ny+1,548,229,.418,h+r);end()}
// Enemy art keeps original linework; different pivots for the two existing designs.
const rigs={a:[562,548,.414, 508,216, 456,260, 593,212, 731,198, 507,390, 437,468, 631,395, 707,473, 551,347],b:[525,533,.443, 465,287, 439,315, 535,264, 668,240, 470,414, 404,500, 595,430, 670,509, 537,386]};
function enemy(e){let k=e.kind,[ox,oy,s,nx,ny,ax,ay,bx,by,cx,cy,lx,ly,l2,m2,ux,uy,u2,v2,px,py]=rigs[k];let run=e.run,lift=e.fly?1:0,stun=e.stun||0,sw=e.swing||0,w=e.wind||0,t=run?Math.sin(e.stride):0,bob=run?Math.abs(t)*8:Math.sin(clock*4+e.id)*1.8,scale=e.scale,rx=e.fly?e.angle:0;
 at(e.x,(e.y||0)-96*scale,rx,e.side*scale,scale);c.translate(0,96-bob);c.scale(s,s);c.translate(-ox,-oy);
 function part(n,x,y,r=0){art(k+n,x,y,x,y,1,r)}
 at(ux,uy,-t*.49-lift*.61+stun*.37);c.translate(-ux,-uy);part('Back',ux,uy);part('Boot',u2,v2,-Math.max(0,-t)*.78-lift*.39);end();
 at(lx,ly,t*.54+lift*.77-stun*.46);c.translate(-lx,-ly);part('Thigh',lx,ly);part('Foot',l2,m2,-Math.max(0,t)*.84+lift*.43);end();
 at(px,py,-.045*t+.25*w-.52*sw+.39*stun+.4*lift);c.translate(-px,-py);
 at(bx,by,-w*1.54-sw*2.85-lift*.96+.23*t);c.translate(-bx,-by);part('Arm',bx,by);if(!lift)part('Blade',cx,cy,.11*t-.27*w+.32*sw);end();
 part('Reach',ax,ay,-.29*t-.42*w+.9*lift+.67*stun);part('Coat',px,py);part('Face',nx,ny,.05*t+stun*.47+lift*.23-w*.15);end();end()}
function pose(){let q=P.guard.slice(),breath=Math.sin(clock*6)*2.5;q[1]+=breath;q[3]+=.03*Math.sin(clock*5);q[17]+=breath*1.2;q[21]-=breath;q[22]+=.08*Math.sin(clock*5);const a=p.action;if(p.hurt>0)return tween(q,P.hurt,ease(clamp(p.hurt*6)));if(!a)return q;
 if(a.fail)return tween(q,P.empty,Math.sin(PI*clamp(a.t/.21)));
 let hit=P[moves[a.name][0]],windup=a.name==='斜斩'?P.draw:a.travel>125?P.dash:P.gather;
 if(!a.landed){let f=clamp(a.t/a.span);if(f<.35)return tween(a.from,windup,ease(f/.35));return tween(windup,hit,ease((f-.35)/.65))}
 let f=clamp((a.recover-.047)/.197);if(a.name==='斜斩'){let z=hit.slice();z[22]+=.59*f;z[20]-=32*f;z[21]+=30*f;return tween(z,q,ease(f))}return tween(hit,q,ease(f))}
// A moving lane: the actual distance closed by the actor matters for the next strike.
const range=365,total=56,lane='LLRLRRRLLRLLRRLRLRLLLRRLRRLLRLRRRRLLRLLLRLRRLRLLRRLRLLR';
const nearest=d=>{let v=null,best=Infinity;for(let e of enemies)if(e.side===d&&d*(e.x-p.x)>=0&&d*(e.x-p.x)<best){v=e;best=d*(e.x-p.x)}return v};
function inRange(d){let a=p.action,midStrike=a&&!a.fail&&!a.landed,origin=midStrike?a.end:p.x,v=null,best=Infinity;
 for(let e of enemies){if(e.vault>0||e.side!==d||midStrike&&e===a.e&&(e.hp===1||e.boss&&[6,3].includes(e.hp)))continue;let dist=(e.x-origin)*d;if(dist>=0&&dist<best){v=e;best=dist}}
 return best<=range?v:null}
function add(d,dist){let id=++foeId,boss=!training&&id===total,hard=boss||id>5&&[0,4].includes(id%9),hp=boss?7:hard?2:1;let e={id,x:p.x+dist*d,side:d,kind:id%4===2||id%4===3?'b':'a',scale:boss?1.24:hard?1.08:rand(.91,1),hp,max:hp,boss,wind:0,wait:0,stun:0,swing:0,run:false,stride:rand(0,6),pace:rand(.9,1.14)};enemies.push(e);return e}
function feed(){if(!training&&foeId>=total)return;for(let i=0;enemies.length<8&&i<8;i++){
 if(!training&&foeId>=total)break;let boss=!training&&foeId+1===total;if(boss&&enemies.length)break;let d=boss?1:(lane[foeId%lane.length]==='R'?1:-1);if(training&&foeId>total)d=pick([-1,1]);let far=0;for(let e of enemies)if(e.side===d)far=Math.max(far,d*(e.x-p.x));let gap=rand(168,232);add(d,boss?625:Math.max(far+gap,rand(640,774)));if(boss){notice='压轴 · 歪嘴刀客';uiTime=1.07;break}}}
function reset(){p={x:0,d:1,action:null,hp:6,hurt:0,inv:0,last:[],lastHit:-5,lock:0};clock=0;camera=0;zoom=1;shake=kick=stop=slow=flash=black=0;started=paused=false;finished='';enemies=[];flying=[];bits=[];swoops=[];hitMarks=[];ghosts=[];keys={};buffer=null;notice=lastMove='';count=down=streak=record=miss=received=perfects=foeId=finalTimer=uiTime=paceHold=0;add(-1,319);add(1,349);add(1,564);add(-1,598);feed();$('panel').hidden=true;lastTime=performance.now();sync()}
function pickMove(e,d,dist){let alt=p.d!==d&&clock-p.lastHit<.77;let pool=dist<157?['铁头','挑拳','直拳']:dist<218?['挑拳','直拳','铁头','扫腿']:dist<300?['横踹','直拳','扫腿','挑拳']:['斜斩','横踹','直拳'];if(e.wind>.4)pool=['铁头','挑拳','扫腿'];if(alt&&dist>211)pool=['横踹','扫腿','直拳'];if(!count&&dist>=300)return '斜斩';let unique=pool.filter(n=>!p.last.includes(n));return pick(unique.length?unique:pool.filter(n=>n!==p.last[0]))||'直拳'}
function press(d){if(!ready||paused||finished||finalTimer>0)return;stepTime(performance.now());if(finished||finalTimer>0||paused)return;unlock();if(!started){started=true;firstT=performance.now()}keys[d]=.11;
 const a=p.action;let e=inRange(d);if(a&&!a.landed&&!a.fail){if(e&&!buffer)buffer={d,e};return}
 if(p.lock>0||p.hurt>.12){if(e)buffer={d,e};return}if(stop>0&&e){buffer={d,e};return}start(d,e);render()}
function start(d,e){const from=pose();if(!e){p.action={d,t:0,fail:true};p.d=d;streak=0;miss++;keys[d]=-.15;p.lock=.105;wind(d);uiTime=.25;notice='打空';return}
 let dist=(e.x-p.x)*d,name=pickMove(e,d,dist),m=moves[name],extent=m[1]+m[3]*e.scale;let x=e.x-extent*d;let counter=e.wind>.39;let travel=Math.abs(x-p.x);let span=clamp(.045+travel*.00022,.048,.096)/Math.sqrt(speed);if(counter)span*=.85;
 let a=p.action={d,e,t:0,name,span,start:p.x,end:x,travel,counter,from:p.d===d?from:P.guard,landed:false,recover:0};p.d=d;p.hurt=0;uiTime=0;wind(d,name==='斜斩');p.last.unshift(name);p.last.length=Math.min(p.last.length,2);if(travel>42){dust(p.x,-2,-d,6);ghosts.push({x:p.x,d,q:a.from,t:0,life:.107})}if(!a.e.boss)paceHold=Math.max(paceHold,.033)}
function land(a){let e=a.e,m=moves[a.name],d=a.d;p.x=a.end;a.landed=true;p.lastHit=clock;p.lock=0;streak++;record=Math.max(record,streak);count++;if(a.counter)perfects++;e.hp--;let dead=e.hp<=0,hard=a.counter||e.max>1&&dead||a.name==='铁头'||a.travel>197,finish=dead&&e.boss;let k=m[4]*(hard?1.22:1);let x=p.x+d*m[1],y=m[2];lastMove=a.name;notice=finish?'收工':a.counter?'截击':!dead?'破架':a.name;uiTime=.36;smack(a,hard,!dead);
 stop=finish?.114:hard?.048:.027;flash=hard?.067:.031;black=finish?.066:0;slow=finish?.65:hard?.064:0;shake=(hard?11:6)*k;kick=6*k;hitDir=d;zoom=Math.max(zoom,finish?1.19:hard?1.082:1.035);
 hitMarks.push({x,y,d,t:0,life:hard?.24:.159,hard,k,name:a.name});swoops.push({x:p.x,y:0,d,t:0,life:a.name==='斜斩'?.191:.126,name:a.name});burst(x,y,d,k,hard);dust(p.x,-2,-d,10);
 if(dead){down++;enemies.splice(enemies.indexOf(e),1);flying.push({...e,run:false,fly:true,stun:0,wind:0,swing:0,t:0,y:0,angle:0,vx:d*m[5]*rand(.89,1.09),vy:-m[6]*rand(.96,1.08),spin:m[7]*d,bounce:0});bits.push({x:e.x+d*73,y:-141,vx:d*rand(144,408),vy:rand(-735,-510),r:0,vr:d*rand(8,18),blade:e.kind,t:0,life:.76});if(finish){finalTimer=1.02;buffer=null}}
 else{e.wind=0;e.wait=.12;e.stun=1;e.swing=0;e.x+=d*18;if(e.boss&&[5,2].includes(e.hp)){e.before=e.x;e.vault=.222;e.side=-d;e.x=p.x-d*262;e.wait=.31;notice='翻身';ghosts.push({foe:{...e,side:d,x:p.x+d*146},t:0,life:.17})}}
 for(let z of enemies)if(z!==e&&z.side===d&&Math.abs(z.x-e.x)<154&&dead){z.stun=Math.max(z.stun,.44);z.x+=d*18}
 feed()}
function damage(e){let d=e.side;e.wait=.62;e.wind=0;e.swing=1;if(p.inv>0||finalTimer>0)return;received++;if(!training)p.hp--;streak=0;p.inv=.68;p.hurt=.186;buffer=null;shake=14;kick=9;hitDir=-d;flash=.092;stop=.047;notice='中招';uiTime=.42;snd(165,40,.26,.78,d,'triangle');snd(3400,145,.18,.8,d,'air');burst(p.x,-130,-d,.8,false);if(!p.hp)complete('败');e.x+=d*59}
function march(dt){const locked=p.action&&!p.action.landed&&!p.action.fail?p.action.e:null;const rate=(training?320:280+Math.min(230,down*5.2))*speed;let imminent=enemies.find(z=>z.wind>0);for(const d of [-1,1]){let line=enemies.filter(e=>e.side===d).sort((a,b)=>d*(a.x-b.x)),front=null;for(let e of line){e.run=false;if(e.vault>0){e.vault-=dt;front=e;continue}if(e===locked){front=e;continue}e.stun=Math.max(0,e.stun-dt*6.7);e.swing=Math.max(0,e.swing-dt*6);e.wait=Math.max(0,e.wait-dt);let gap=(e.x-p.x)*d,limit=front?Math.max(152,(front.x-p.x)*d+(e.kind==='b'?162:152)):e.boss?176:139;
 if(gap<limit-4&&front){e.x+=d*Math.min(limit-gap,dt*465)}
 if(gap>limit+2&&e.stun<.2&&!e.wind){let r=gap>range+20?1.55:1,dx=Math.min(gap-limit,dt*rate*r*e.pace);e.x-=dx*d;e.run=true;e.stride+=dx*.047}
 if(!front&&e.stun<.2&&e.wait<=0&&gap<=limit+8&&!locked&&(!imminent||imminent===e)){e.wind+=dt*speed/(e.boss?.365:training?.81:.575-Math.min(.206,down*.004));imminent=e;if(e.wind>=1)damage(e)}else if(gap>limit+48||front)e.wind=0;
 front=e}}}
function burst(x,y,d,k,hard){for(let i=0;i<(hard?44:24);i++){let r=rand(-PI,PI),v=rand(65,735)*k;bits.push({x,y,t:0,life:rand(.115,.41),vx:(Math.cos(r)+d*.45)*v,vy:Math.sin(r)*v*.73-84,w:rand(.7,4.7)*k,flat:i%4===0})}}
function dust(x,y,d,n){for(let i=0;i<n;i++)bits.push({x:x+rand(-30,30),y,t:0,life:rand(.115,.34),vx:d*rand(80,390),vy:rand(-97,-9),w:rand(1,3),flat:true})}
function clean(list,dt){for(let i=list.length-1;i>=0;i--){let f=list[i];f.t+=dt;if(f.t>=f.life)list.splice(i,1)}}
function step(dt){decorTime+=dt;if(!started||finished||paused)return;
 for(let d of [-1,1])if(keys[d])keys[d]=Math.sign(keys[d])*Math.max(0,Math.abs(keys[d])-dt);
 flash=Math.max(0,flash-dt);black=Math.max(0,black-dt);kick*=Math.exp(-dt*17);shake*=Math.exp(-dt*22);zoom=1+(zoom-1)*Math.exp(-dt*10);uiTime=Math.max(0,uiTime-dt);let a=p.action;
 if(stop>0){let cut=Math.min(dt,buffer?Math.min(.008,stop):stop);stop=buffer?0:stop-cut;dt-=cut;if(dt<=0)return}
 if(buffer&&p.lock<=0&&p.hurt<=.12&&(!a||a.fail||a.landed)){let b=buffer;buffer=null;let t=enemies.includes(b.e)&&b.e.side===b.d?b.e:inRange(b.d);if(t)start(b.d,t);a=p.action}
 if(slow>0){slow-=dt;if(!buffer&&(!a||a.landed))dt*=finalTimer>0?.35:.74}
 clock+=dt;if(finalTimer>0){finalTimer-=dt;if(finalTimer<=0){complete('胜');return}}p.lock=Math.max(0,p.lock-dt);p.inv=Math.max(0,p.inv-dt);p.hurt=Math.max(0,p.hurt-dt);if(clock-p.lastHit>1.65)streak=0;
 if(a){a.t+=dt;if(a.fail){if(a.t>.21)p.action=null}else if(!a.landed){let f=clamp(a.t/a.span);p.x=mix(a.start,a.end,1-(1-f)**2);if(a.travel>70&&!a.ghost&&f>.38){ghosts.push({x:p.x,d:a.d,q:pose(),t:0,life:.095});a.ghost=true}if(f>=1)land(a)}else{a.recover+=dt;if(a.recover>.26)p.action=null}}
 camera=mix(camera,p.x,1-Math.exp(-dt*9.5));camera=clamp(camera,p.x-224,p.x+224);paceHold=Math.max(0,paceHold-dt);if(!stop&&!finalTimer&&paceHold<=0)march(dt);
 for(let i=flying.length-1;i>=0;i--){let z=flying[i];z.t+=dt;if(z.t<.033){z.stun=.89;continue}z.stun=0;z.vy+=dt*1930;z.y+=z.vy*dt;z.x+=z.vx*dt;z.angle+=z.spin*dt;if(z.y>36&&z.vy>0&&!z.bounce){z.bounce=1;z.y=36;z.vy=-z.vy*.33;z.vx*=.78;z.spin*=-.46;dust(z.x,1,z.side,13);if(Math.abs(z.x-camera)<780)snd(205,56,.13,.32,z.side,'air')}if(z.t>1.21||z.y>175||Math.abs(z.x-camera)>1240)flying.splice(i,1)}
 for(let z of bits){z.x+=z.vx*dt;z.y+=z.vy*dt;z.vy+=dt*(z.blade?1970:690);if(z.blade)z.r+=z.vr*dt}
 clean(bits,dt);clean(swoops,dt);clean(ghosts,dt);clean(hitMarks,dt)}
function stepTime(now){if(!lastTime)lastTime=now;let dt=clamp((now-lastTime)/1000,0,.08);lastTime=Math.max(lastTime,now);while(dt>1e-7){let h=Math.min(dt,1/180);step(h);dt-=h}}
