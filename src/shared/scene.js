// White page, only the fighting line is anchored to the floor.
function floorMark(){at(0,ground);stroke(26,0,W-26,0,1.45,'#c7c7c7');for(let i=-1;i<19;i++){let x=i*86-camera%86;stroke(x,4+(i*i)%8,x+32+(i*53)%44,4+(i*i)%8,1,'#dedede');stroke(x+31,-3,x+52,-3,1,'#d1d1d1')}end()}
function swish(f){let t=f.t/f.life;at(f.x,f.y,0,f.d,1);c.globalAlpha=(1-t)**1.5;
 if(f.name==='斜斩'||f.name==='挑拳'||f.name==='扫腿'){
 const blade=f.name==='斜斩',low=f.name==='扫腿';at(5,low?-31:-117,blade?.13+t*.44:low?0:-.89-t*.36,blade?1:.7,low?.23:blade?.79:.53);let r=blade?304:282;
 for(let i=0;i<4;i++){let R=r-i*12,dir=blade?1:-1;at(0,0,0,1,dir);c.beginPath();c.moveTo(-R*.64,-R*.65);c.bezierCurveTo(R*.11,-R*1.34,R*1.31,-R*.6,R*.89,R*.37);c.bezierCurveTo(R*1.15-i*6,-R*.68+i*3,R*.11,-R*1.29,-R*.64,-R*.65);c.fillStyle=i===1?'#fff':i===0?'#111':'#484848';c.fill();end()}end()
 }else{for(let i=0;i<6;i++){let y=-147+i*7;shape([-90+i*17,y+3,156-i*2,y-4,160,y,50,y+3],i%2?'#fff':'#242424')}}end()}
function star(v){let t=v.t/v.life;at(v.x,v.y,0,v.d*v.k,v.k);c.globalAlpha*=1-t*t;let beams=v.hard?17:11;
 for(let i=0;i<beams;i++){let r=i*TAU/beams+.16*Math.cos(i*9),s=22+14*t,l=(i%4===0?120:i%3===0?84:57)*(1+t*.4),w=i%3===0?6:3;at(0,0,r);shape([s-22,0,s,-w,l,0,s,w],i%4===1?'#fff':ink);end()}
 let pts=[];for(let i=0;i<26;i++){let a=i*TAU/26,r=i%2?12+3*Math.cos(i*31):40+12*Math.sin(i*41);pts.push(Math.cos(a)*r*(1-t*.83),Math.sin(a)*r*(1-t*.83))}shape(pts,'white');end()}
function marker(z){if(z.vault>0)return;let more=z.hp>1,w=z.wind;at(z.x,-z.scale*(z.kind==='a'?219:211)-(z.run?Math.abs(Math.sin(z.stride))*8:0));if(w>0){let q=1+Math.sin(w*17)*.06;at(0,-18,0,q);shape([-2,-25,22,-2,0,24,-22,0]);words('!',0,1,33,'center','white','Arial');end();stroke(-31,12,31,12,5,'#bbb');stroke(-31,12,-31+62*w,12,5);c.globalAlpha*=.58;for(let j=0;j<3;j++)stroke(-19+j*15,-53-j%2*6,-13+j*14,-65-j%2*11,2.5);end();return}
 if(more){for(let i=0;i<z.hp;i++){let x=(i-(z.hp-1)/2)*14;shape([x-6,-1,x,-8,x+6,-1,x,6])}}else if(z.max>1){words('破',0,-8,23)}end()}
function prompt(d){let e=inRange(d),lit=!!e,hot=lit&&e.wind>0,pressed=keys[d]||0,x=p.action&&!p.action.landed&&!p.action.fail?p.action.end:p.x;let len=range,offset=ground+H*.065;
 at(x,offset-ground,0,d,1);let col=hot||lit?ink:'#bfbfbf';c.globalAlpha=pressed<0?.28:1;
 if(lit){shape([21,-1,len-14,-4,len+3,0,len-17,3,23,3],col);shape([len-28,-12,len+2,0,len-30,13,len-13,0],col);stroke(35,7,len-50,5,.9,'#888');let u=Math.abs(e.x-p.x);shape([u-10,-20,u+10,-20,u,-8]);if(hot){stroke(22,-8,len-10,-9,3);stroke(22,8,len-10,9,2)}}else{stroke(31,0,len-6,0,1.9,col);stroke(len-6,-4,len-6,4,2,col)}end()}
function HUD(){let h=H;at(50,43);words('小侠刘三刀',0,0,30,'left');stroke(167,-12,167,12,1.5,'#999');words(training?'自由练习':'客栈过招',184,1,19,'left','#444',keyFont,500);if(!training){for(let i=0;i<6;i++){let x=i*28;shape([x,34,x+9,25,x+24,25,x+16,35],i<p.hp?'#171717':'#d9d9d9')}}else words('∞',0,32,34,'left');end();
 if(!started){let y=H*.192;slashText('墨 斗',mid,y,Math.min(119,H*.153),-.067);stroke(mid-125,y+H*.096,mid+108,y+H*.084,3.5);stroke(mid-81,y+H*.103,mid+134,y+H*.087,1.2);words('快 活 门   ·   刘 三 刀',mid,y+H*.146,19,'center','#454545',keyFont,500)}else{
 let y=H*.113,fs=Math.min(87,H*.108);at(mid,y,0,1+flash*2.4);words(String(streak).padStart(2,'0'),0,0,fs,'center',ink,'Georgia,serif',900);end();words('连  击',mid,y+fs*.74,19,'center','#454545',keyFont,600);if(uiTime>0){at(mid,y+fs*.74+51-(1-uiTime)*7);c.globalAlpha=clamp(uiTime*6);slashText(notice,0,0,notice.length>4?33:44);end()}
 let countText=training?'已退 '+down+' 人':'击退 '+down+' / '+total;words(countText,50,111,20,'left','#444',keyFont,500);if(!training){stroke(47,131,254,131,2.3,'#cecece');if(down)stroke(47,131,47+207*down/total,131,3.4)}}
 for(let d of [-1,1]){let lit=!!inRange(d),x=mid+d*333,y=H*.89,k=keys[d]||0;at(x,y,0,k>0?.91:1);if(lit){shape([-78,-25,76,-29,69,19,78,22,-78,27,-71,12]);stroke(-74,31,59,25,1.4)}else{stroke(-60,26,61,24,1.4,'#bbb')}
 let str=d<0?'←  A':'D  →';words(str,0,-1,30,'center',lit?'#fff':'#969696',keyFont,800);end()}
 if(!started){words('看黑色箭头，打对应一侧',mid,H*.878,26,'center',ink,keyFont,700);words('按 A / D 或点左右半屏开打',mid,H*.928,19,'center','#555',keyFont,500)}else{let txt=training?'自由练习   /   不扣血':down>=total-1?'最后一人':'最佳连击   '+record;words(txt,mid,H*.894,21,'center','#555',keyFont,500)}
}
function render(){if(!ready)return;c.setTransform(ratio,0,0,ratio,0,0);c.globalAlpha=1;c.fillStyle=paper;c.fillRect(0,0,W,H);floorMark();
 if(gentle){black=0;flash=0;shake=0;kick=0;zoom=1}if(flash>.014){at(mid,ground-120);c.globalAlpha=clamp(flash*7);for(let i=0;i<42;i++){let r=TAU*i/42;at(0,0,r,1.9,1);shape([rand(148,320),0,599,-rand(1,5),639,1]);end()}end()}
 let jx=shake>1?rand(-shake,shake):0,jy=shake>1?rand(-shake*.65,shake*.65):0;at(mid+jx+hitDir*kick,ground+jy,0,zoom);c.translate(-camera,0);
 if(started){prompt(-1);prompt(1)}let visible=enemies.filter(e=>Math.abs(e.x-camera)<900).sort((x,y)=>Math.abs(y.x-p.x)-Math.abs(x.x-p.x));
 for(let z of visible){let alpha=clamp(1-(Math.abs(z.x-p.x)-358)/500,.2,1);c.globalAlpha=alpha*.16;oval(z.x,0,93,5);c.globalAlpha=alpha;if(z.vault>0){let f=1-z.vault/.222;enemy({...z,x:mix(z.before,z.x,ease(f)),y:-Math.sin(f*PI)*186,side:f<.5?-z.side:z.side,fly:true,angle:-z.side*TAU*f});}else enemy(z);marker(z);c.globalAlpha=1}
 for(let z of flying){c.globalAlpha=clamp((1.09-z.t)*4);enemy(z);c.globalAlpha=1}
 oval(p.x,0,104,6,'#0002');oval(p.x-6,-2,74,2.4,'#0004');for(let f of ghosts)if(f.foe){c.globalAlpha=.28*(1-f.t/f.life);enemy(f.foe);c.globalAlpha=1}else hero(f.q,f.x,f.d,.21*(1-f.t/f.life));
 if(!started){let t=decorTime;art('idle',0,0,553,580,.476,0,.475+Math.sin(t*2.6)*.0035)}else{c.globalAlpha=p.inv>.1&&p.hurt<=0&&Math.sin(clock*42)<0?.56:1;hero(pose(),p.x,p.d);c.globalAlpha=1}
 for(let f of swoops)swish(f);for(let v of hitMarks)star(v);for(let b of bits){c.globalAlpha=clamp(1-(b.t/b.life)**2);if(b.blade){art(b.blade+'Blade',b.x,b.y,b.blade==='a'?712:717,b.blade==='a'?174:206,.44,b.r)}else if(b.flat){let x=b.x,y=b.y;shape([x,y-b.w,x-b.vx*.032,y-b.vy*.032,x+3,y+b.w])}else oval(b.x,b.y,b.w,b.w*.79)}end();
 if(black>0){c.save();c.globalCompositeOperation='difference';c.fillStyle='white';c.fillRect(0,0,W,H);c.restore()}HUD()}
function sync(){$('motion').textContent=gentle?'弱震':'震感';$('mode').textContent=training?'练习':'闯关';$('pace').textContent=speed.toFixed(1)+'×';$('sound').dataset.off=String(silent)}
function panel(){let win=finished==='胜';$('panel').hidden=false;$('kicker').textContent=finished?'客栈过招   /   '+(win?'全场清净':'胜败乃常事'):'小侠刘三刀   /   '+(training?'练习':'闯关');$('headline').textContent=finished?(win?'掌柜，结账！':'再来过！'):'歇口气';$('details').innerHTML=`击退 ${down} 人　·　最佳 ${record} 连击　·　截击 ${perfects} 次<br>出手命中 ${count}　打空 ${miss}　挨打 ${received}`;$('resume').textContent=finished?'再打一场':'继续打';$('again').hidden=!!finished}
function complete(n){finished=n;buffer=null;panel()}
function toggle(){if(finished){reset();return}if(!started)return;paused=!paused;lastTime=performance.now();buffer=null;if(paused)panel();else $('panel').hidden=true}
function blur(){if(started&&!paused&&!finished)toggle()}
function audio(){silent=!silent;if(!silent){unlock();snd(510,157,.085,.2,0,'sine')}sync()}
function full(){try{let op=document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen();if(op)op.catch(()=>{$('fs').hidden=true})}catch{$('fs').hidden=true}}
function frame(t){stepTime(t);if(!paused&&!finished)render();requestAnimationFrame(frame)}
function init(){ready=true;size();reset();render();requestAnimationFrame(frame);if(!document.fullscreenEnabled)$('fs').hidden=true;
 canvas.addEventListener('pointerdown',e=>{if(e.button!==0&&e.button!==2)return;e.preventDefault();canvas.focus({preventScroll:true});const r=canvas.getBoundingClientRect();press(e.clientX<r.left+r.width/2?-1:1)});canvas.oncontextmenu=e=>e.preventDefault();
 document.addEventListener('keydown',e=>{if(e.metaKey||e.ctrlKey||e.altKey)return;let k=e.code;if(['KeyA','KeyD','ArrowLeft','ArrowRight','Space','KeyM','KeyR','KeyF','Enter','Escape'].includes(k))e.preventDefault();if(e.repeat)return;if(k==='KeyA'||k==='ArrowLeft')press(-1);if(k==='KeyD'||k==='ArrowRight')press(1);if(k==='Space'||k==='Escape'||k==='Enter'&&(paused||finished))toggle();if(k==='KeyR')reset();if(k==='KeyM')audio();if(k==='KeyF')full()});
 for(const [id,fn] of Object.entries({motion:()=>{gentle=!gentle;sync()},mode:()=>{training=!training;reset()},pace:()=>{speed=speed===1?1.3:speed===1.3?.7:1;sync()},restart:reset,sound:audio,pause:toggle,fs:full,resume:toggle,again:reset})){$(id).onclick=e=>{e.currentTarget.blur();fn()}}
 window.addEventListener('blur',blur);window.addEventListener('resize',()=>{size();render()});document.addEventListener('visibilitychange',()=>{if(document.hidden)blur()})}
Promise.all(Object.values(sprites).map(async a=>{let img=new Image();img.src=a[4];await img.decode();a[4]=img})).then(init).catch(e=>{console.error(e);$('panel').hidden=false;$('headline').textContent='角色未能载入';$('details').textContent='请用新版浏览器重新打开';$('resume').onclick=()=>location.reload()});
