// 200 ticks per second. This module has no wall clock, renderer, audio, or appearance state.
const HZ=200, RANGE=366, COUNT=56, LIFE=6;
const limit=(a,l,h)=>Math.max(l,Math.min(h,a));
function stream(seed){let x=seed>>>0;return ()=>((x=(Math.imul(1664525,x)+1013904223)>>>0)/4294967296)}
// Contact point, clearance from target centre, launch, rotation, recovery accent.
const techniques={
  '顶肘':['elbow',104,-121,31,695,338,6.6,1.05],
  '冲拳':['straight',174,-127,36,1050,274,4.9,1],
  '挑拳':['high',116,-158,36,475,756,8.7,1.17],
  '横踹':['kick',186,-137,37,1290,370,6.3,1.19],
  '扫腿':['low',182,-24,22,737,468,-9.4,1],
  '铁头':['head',136,-134,31,850,540,9.5,1.14],
  '崩掌':['palm',151,-113,34,952,428,6.3,1.03]
};
const ROUND=['探路','抢身','夹攻','收阵'];
// Original encounters: pairs followed by asymmetrical rushes, with small rests.
// A pattern sets approach order, not a forced key sequence. Either lit side is valid.
function score(seed){
  let rng=stream(seed^0x4c18),list=[],due=0;
  const groups=[['LR','LLR','RLR','RRL','LRL'],['RRL','RLLR','LR','LLRLR'],['LRR','RLLL','RL','LLRRL'],['LLRL','RRR','LRLR','LLR']];
  const guards=new Set([7,12,17,21,26,30,36,40,44,49,53,56]);
  for(let j=0;j<4;j++)for(let seg of groups[j]){
    const mirror=list.length<2?1:rng()<.5?-1:1;
    for(let k=0;k<seg.length;k++){
      const id=list.length+1,side=(seg[k]==='L'?-1:1)*mirror;
      const hp=id===56?3:guards.has(id)?2:1;
      if(id>2)due+=Math.round((k===0?[88,83,77,71]:[59,51,46,41])[j]+(rng()-.5)*14)+(list.at(-1).hp>1?28:0);
      list.push({id,side,due,hp,max:hp,stage:j,kind:rng()<.5?'a':'b',scale:hp===3?1.17:hp===2?1.05:.93+rng()*.07,
        lead:Math.round(103+rng()*19),budget:[155,132,116,102][j]+Math.round(8*rng()),stride:rng()*6});
    }
  }
  if(list.length!==COUNT)throw Error('Invalid encounter length');return list;
}
class Duel {
  constructor(seed=201,emit=()=>{}){
    this.seed=seed;this.emit=emit;this.deck=score(seed);this.randMove=stream(seed^0x7182);
    this.tick=0;this.world=0;this.beat=0;this.index=0;this.foes=[];this.log=[];this.keys=[];
    this.hp=LIFE;this.hit=0;this.out=0;this.miss=0;this.hurt=0;this.best=0;this.combo=0;this.turns=0;
    this.x=0;this.d=1;this.a=null;this.buffer=null;this.freeze=0;this.lock=0;this.inv=0;this.pain=0;this.prev=[];this.end='';this.closing=0;this.last=-999;this.lastMiss=-999;
    this.feed();
  }
  note(type,...args){this.log.push([this.tick,type,...args])}
  feed(){
    while(this.index<COUNT&&this.foes.length<7){
      const z=this.deck[this.index];if(z.due-z.lead>this.beat)break;
      const lane=this.foes.filter(e=>e.side===z.side);
      let g=z.id===1?304:z.id===2?349:RANGE+Math.max(0,z.due-this.beat)*464/z.lead;
      for(const e of lane)g=Math.max(g,e.g+158);
      const e={...z,g,wait:0,armed:false,left:z.budget,stun:0,swing:0,run:false,wind:0};
      this.index++;this.foes.push(e);this.note('enter',e.id,e.side,Math.round(g),e.hp);
      if(g<=RANGE)this.arm(e);
    }
  }
  arm(e){e.armed=true;e.left=e.budget;this.note('reach',e.id,e.side)}
  active(){return this.a&&this.a.age<this.a.span}
  free(){return !this.end&&!this.closing&&!this.freeze&&!this.lock&&!this.active()&&!this.buffer}
  front(d){let v=null;for(const e of this.foes)if(e.side===d&&(!v||e.g<v.g))v=e;return v}
  target(d){
    let found=null;
    for(const e of this.foes){if(e.side!==d||e.g>RANGE)continue;
      if(this.active()&&this.a.e===e&&e.hp===1)continue;
      if(!found||found.g>e.g)found=e;
    }return found;
  }
  bestSide(){const l=this.target(-1),r=this.target(1);if(!l)return r?1:0;if(!r)return -1;return l.left<=r.left?-1:1}
  key(d){
    if(this.end||this.closing||Math.abs(d)!==1)return;
    this.keys.push([this.tick,d]);const e=this.target(d),cmd={d,e,at:this.tick};
    if(!this.free()){
      if(e&&!this.buffer&&this.lock<=8){this.buffer=cmd;this.note('hold',d,e.id)}
      else {
        // Reaching for an empty side again while exposed delays regaining balance.
        if(this.lock>8&&!e&&this.foes.some(x=>x.rush)){this.lock=Math.min(84,this.lock+8);this.note('offbalance',d)}
        else this.note('ignore',d);
      }return;
    }
    this.start(cmd);
  }
  start(cmd){
    const {d,e,at}=cmd;
    if(!e){
      const near=this.front(d);
      // A near miss at the boundary is a feint, not a delayed automatic strike.
      if(near&&near.g<=RANGE+22){this.note('early',d);this.emit('early',d);return}
      // One bad read costs tempo. Repeated whiffs expose the other flank to a visible riposte.
      const other=this.target(-d),open=other&&this.tick-this.lastMiss<=223&&this.combo<4;
      this.lastMiss=this.tick;this.miss++;this.combo=0;this.lock=open?54+Math.round((other.lead-103)*20/19):46;this.d=d;this.a=null;
      if(open){other.left=Math.min(other.left,this.lock+11);other.rush=true;other.wait=0;other.wind=.01;this.note('riposte',other.id)}
      this.note('miss',d);this.emit(open?'open':'miss',d);return;
    }
    const turning=this.d!==d&&this.tick-this.last<142;
    let pool=e.g>=224?(turning?['横踹','扫腿','崩掌','冲拳']:['横踹','冲拳','挑拳','扫腿','崩掌']):['顶肘','铁头','挑拳','崩掌','冲拳'];
    pool=pool.filter(n=>{let m=techniques[n];return m[1]+m[3]*e.scale<=e.g});
    let choices=pool.filter(n=>!this.prev.includes(n));if(!choices.length)choices=pool.filter(n=>n!==this.prev[0]);
    const name=choices.length?choices[Math.floor(this.randMove()*choices.length)]:pool[0]||'顶肘';
    const m=techniques[name],reach=Math.min(m[1],e.g-m[3]*e.scale),travel=Math.max(0,e.g-reach-m[3]*e.scale);
    const span=limit(Math.round(8+travel*.041-(turning?1:0)),8,18);
    this.prev.unshift(name);this.prev.length=Math.min(2,this.prev.length);
    this.a={d,e,at,begin:this.tick,age:0,span,travel,start:this.x,origin:e.g,reach,name,turning};
    this.d=d;this.pain=0;this.note('start',d,e.id,name,at,span);this.emit('start',this.a);
  }
  land(a){
    const {e,d,name}=a;this.hit++;this.combo++;this.best=Math.max(this.combo,this.best);this.last=this.tick;
    if(a.turning)this.turns++;e.hp--;const dead=!e.hp,finish=dead&&this.out===COUNT-1;
    a.hard=finish||dead&&e.max>1||e.left<=28||name==='铁头'||a.travel>196;
    this.freeze=finish?20:a.hard?9:5;
    this.note('hit',e.id,d,name,a.at,a.begin,Math.round(this.x*1000),e.hp,this.freeze);
    this.emit('hit',a,dead,finish);
    if(dead){this.foes.splice(this.foes.indexOf(e),1);this.out++;if(finish){this.buffer=null;this.closing=92}}
    else{e.g=Math.min(RANGE-22,e.g+32);e.stun=1;e.wind=0;e.wait=13;e.rush=false;e.left=Math.max(83,e.left);e.swing=0}
  }
  struck(e){
    e.left=e.budget;e.rush=false;e.wait=41;e.swing=1;e.wind=0;e.g=Math.min(e.g+36,RANGE-12);
    if(this.inv>0)return;
    this.hp--;this.hurt++;this.inv=82;this.combo=0;this.buffer=null;
    if(!this.active()){this.a=null;this.lock=23;this.pain=30}
    this.note('wound',e.id,this.hp);this.emit('hurt',e);
    if(!this.hp)this.end='败';
  }
  march(dx,locked){
    // The advancing line closes faster outside reach. Only the lead fighter on
    // each side commits; both sides can threaten without cancelling each other.
    for(let d of [-1,1]){
      let leader=null;for(const e of this.foes){if(e.side!==d)continue;e.run=false;
        if(e===locked){leader=e;continue}
        const minGap=leader?leader.g+146:136;
        e.g=Math.max(minGap,e.g-limit(dx*d,-100,100)*(dx*d>0?.64:.13));
        if(e.armed&&!leader)e.g=Math.min(RANGE,e.g);
        e.swing=Math.max(0,e.swing-.042);e.stun=Math.max(0,e.stun-.039);
        if(e.wait>0)e.wait--;
        if(!e.wait){
          const speed=e.g>RANGE?464/e.lead:Math.max(.6,(RANGE-136)/(e.budget-28));
          const stride=Math.min(e.g-minGap,speed);e.g-=stride;e.stride+=stride*.041;e.run=stride>.04;
        }
        if(e.g<=RANGE&&!e.armed)this.arm(e);
        if(!leader&&e.g<=RANGE&&!e.wait){
          e.left--;e.wind=limit(1-e.left/(e.rush?72:44),0,1);
          if(e.left<=0){this.struck(e);if(this.end)return}
        }else e.wind=0;
        leader=e;
      }
    }
  }
  step(){
    if(this.end)return;this.tick++;
    if(this.freeze){this.freeze--;return}
    this.world++;
    if(this.closing){if(--this.closing===0)this.end='胜';else this.a.age++;return}
    if(this.inv)this.inv--;if(this.pain)this.pain--;if(this.lock)this.lock--;
    if(this.tick-this.last>280)this.combo=0;
    if(this.buffer&&!this.lock&&!this.active()){
      let cmd=this.buffer;this.buffer=null;
      if(this.target(cmd.d)===cmd.e&&this.tick-cmd.at<=31)this.start(cmd);
      else this.note('expired',cmd.d);
    }
    let dx=0,locked=null;
    if(this.a){let a=this.a;
      if(this.active()){
        locked=a.e;const u=++a.age/a.span,v=u*u*(3-2*u);const pos=a.start+a.d*a.travel*v;
        dx=pos-this.x;this.x=pos;a.e.g=a.origin-a.travel*v;
        if(a.age===a.span)this.land(a);
      }else if(++a.age>a.span+53)this.a=null;
    }
    if(!this.closing){this.march(dx,locked);if(this.end)return;
      const empty=!this.target(-1)&&!this.target(1);
      this.beat+=this.foes.length>=6?.5:empty&&!locked?1.65:1;this.feed();
    }
  }
  snapshot(){return JSON.stringify([this.seed,this.tick,this.world,this.beat,this.index,this.x,this.d,this.hp,this.hit,this.out,this.miss,this.hurt,this.best,this.combo,this.turns,this.last,this.lastMiss,this.freeze,this.lock,this.inv,this.pain,this.prev,this.end,this.closing,this.a,this.buffer,this.foes,this.keys,this.log])}
}
