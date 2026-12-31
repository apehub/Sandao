// 200 ticks per second. Pure logic: no wall clock, renderer, audio or Math.random.
// Each rule cites a line in docs/OFDP2战斗机制清单.md.
const HZ=200, RANGE=366, COUNT=56, LIFE=6;
// Dash timing: the limb reaches the target at DASH_U of the span, having covered
// DASH_SHARE of the travel. The rest is a decelerating slide that keeps the body
// visually planted on the contact point.
const DASH_U=.34, DASH_SHARE=.82, CONTACT=10;
const limit=(a,l,h)=>Math.max(l,Math.min(h,a));
function stream(seed){let x=seed>>>0;return ()=>((x=(Math.imul(1664525,x)+1013904223)>>>0)/4294967296)}
// name, pelvis dx, pelvis dy, torso lean, head tilt, reach, height, launch vx, launch vy, spin, weight, pose key
const TECH={
  '顶肘':[  14,-69, .53,-.44, 96,-121, 695, 338, 6.6,1.05,'elbow'],
  '冲拳':[  22,-72, .44,-.32, 96, -97,1050, 274, 4.9,1.00,'straight'],
  '挑拳':[  10,-84, .13,-.23, 76, -92, 475, 756, 8.7,1.17,'high'],
  '横踹':[   7,-93,-.56, .43, 12,-108,1290, 370, 6.3,1.19,'kick'],
  '扫腿':[  -3,-39, .52,-.51, 43, -54, 737, 468,-9.4,1.00,'low'],
  '铁头':[  16,-78,1.04, .17,  7, -58, 850, 540, 9.5,1.14,'head'],
  '崩掌':[  22,-72, .44,-.32, 96, -97, 952, 428, 6.3,1.03,'palm']
};
const ROUND=['探路','抢身','夹攻','收阵'];
// Encounter pattern: approach order only. Either lit side is a valid answer.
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
class Feel {
  constructor(seed=201,emit=()=>{}){
    this.seed=seed;this.emit=emit;this.deck=score(seed);this.randMove=stream(seed^0x7182);
    this.tick=0;this.world=0;this.beat=0;this.index=0;this.foes=[];this.log=[];this.keys=[];
    this.hp=LIFE;this.hit=0;this.out=0;this.miss=0;this.hurt=0;this.best=0;this.combo=0;this.turns=0;
    this.x=0;this.d=1;this.a=null;this.freeze=0;this.lock=0;this.inv=0;this.pain=0;this.prev=[];this.end='';this.closing=0;this.last=-999;this.lastMiss=-999;
    // Dynamic slow-down after a landed hit. §6
    this.haltSpeed=1;this.haltTotal=0;this.haltLeft=0;
    this.feed();
  }
  note(type,...args){this.log.push([this.tick,type,...args])}
  // §7 Enemy scheduling: gaps advance at FindSpeed() × haltSpeed.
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
  // §3 Launch is in flight; contact is resolved by position, not by time.
  active(){return !!(this.a&&this.a.age<this.a.span)}
  // §4 Control is free the instant a hit lands: no buffer, no recovery lock.
  // Freeze does NOT block input — it is presentation-only hit-stop.
  free(){return !this.end&&!this.closing&&!this.lock&&!this.active()}
  front(d){let v=null;for(const e of this.foes)if(e.side===d&&(!v||e.g<v.g))v=e;return v}
  // §3 FindTargetX: nearest living foe on that side inside the bar.
  target(d){
    let found=null;
    for(const e of this.foes){if(e.side!==d||e.g>RANGE)continue;
      if(this.active()&&this.a.e===e&&e.hp===1)continue;
      if(!found||found.g>e.g)found=e;
    }return found;
  }
  bestSide(){const l=this.target(-1),r=this.target(1);if(!l)return r?1:0;if(!r)return -1;return l.left<=r.left?-1:1}
  // §1 A press is judged the moment it arrives. Nothing is queued.
  key(d){
    if(this.end||this.closing||Math.abs(d)!==1)return;
    this.keys.push([this.tick,d]);
    // §6 Any new attack input cancels slow-down immediately.
    this.haltSpeed=1;this.haltLeft=0;
    if(!this.free()){this.note('ignore',d);return}
    this.start(d);
  }
  // §5 Whiff classes: empty side or far beyond reach is forgiven; a near miss dashes forward.
  start(d){
    const e=this.target(d);
    if(!e){
      const near=this.front(d);
      if(near&&near.g<=RANGE+22){
        // Near miss: a forward lunge that connects with nothing. Costs tempo.
        this.miss++;this.combo=0;this.lastMiss=this.tick;this.d=d;
        this.lock=30;this.note('early',d);this.emit('early',d);return;
      }
      const other=this.target(-d),open=other&&this.tick-this.lastMiss<=223&&this.combo<4;
      this.lastMiss=this.tick;this.miss++;this.combo=0;this.lock=open?54+Math.round((other.lead-103)*20/19):46;this.d=d;this.a=null;
      if(open){other.left=Math.min(other.left,this.lock+11);other.rush=true;other.wait=0;other.wind=.01;this.note('riposte',other.id)}
      this.note('miss',d);this.emit(open?'open':'miss',d);return;
    }
    const turning=this.d!==d&&this.tick-this.last<142;
    let pool=e.g>=224?(turning?['横踹','扫腿','崩掌','冲拳']:['横踹','冲拳','挑拳','扫腿','崩掌']):['顶肘','铁头','挑拳','崩掌','冲拳'];
    pool=pool.filter(n=>{const m=TECH[n];return m[4]+m[5]*0+34*e.scale<=e.g});
    let choices=pool.filter(n=>!this.prev.includes(n));if(!choices.length)choices=pool.filter(n=>n!==this.prev[0]);
    const name=choices.length?choices[Math.floor(this.randMove()*choices.length)]:pool[0]||'顶肘';
    const m=TECH[name],reach=Math.min(m[4],e.g-34*e.scale),travel=Math.max(0,e.g-reach-34*e.scale);
    // §3 moveTime4=0.5s (100 ticks) ... moveTime12=0.35s (70 ticks). Speed is taken from the march rate.
    const speed=this.marchSpeed(),u=limit((speed-4)/8,0,1);
    const span=Math.round(100-30*u);
    this.prev.unshift(name);this.prev.length=Math.min(2,this.prev.length);
    this.a={d,e,begin:this.tick,age:0,span,travel,start:this.x,origin:e.g,reach,name,turning,animT:0};
    this.d=d;this.pain=0;this.note('start',d,e.id,name,this.tick,span);this.emit('start',this.a);
  }
  // March speed in world units/s, mapped to the 4..12 scale used by moveTime and halt.
  marchSpeed(){
    const lead=this.front(this.d)?.lead||112;
    return limit(464/lead*1.83,4,12);
  }
  // §3 Attack motion: fast dash to contact, then a short inertia slide.
  // The original drives animT from REMAINING DISTANCE, so the pose is complete
  // before the body finishes sliding. We mirror that: the limb arrives at
  // DASH_U, and the remaining time is a decelerating settle onto the target.
  stepAttack(){
    const a=this.a;if(!a)return;
    if(a.age<a.span){
      const u=++a.age/a.span;
      // Position: ease-out over the first DASH_U of the span, then slide the rest.
      const v=u<DASH_U?1-Math.pow(1-u/DASH_U,2.2):1-Math.pow(1-(u-DASH_U)/(1-DASH_U),10)*(1-DASH_SHARE);
      const pos=a.start+a.d*a.travel*v;this.x=pos;a.e.g=a.origin-a.travel*v;
      // Pose: driven by distance already covered, so the strike is complete
      // the moment the body reaches the target — not on a separate clock.
      a.animT=limit(v/DASH_SHARE,0,1);
      // §4 Spatial contact: the hit lands as soon as the limb has arrived.
      if(a.animT>=1||a.age>=a.span){this.land(a)}
    }else{a.age++;if(a.age>a.span+40)this.a=null}
  }
  // §4 Hit lands: clear action immediately, then start §6 slow-down.
  land(a){
    const {e,d,name}=a;this.hit++;this.combo++;this.best=Math.max(this.combo,this.best);this.last=this.tick;
    if(a.turning)this.turns++;e.hp--;const dead=!e.hp,finish=dead&&this.out===COUNT-1;
    a.hard=finish||dead&&e.max>1||e.left<=28||name==='铁头'||a.travel>196;
    this.freeze=finish?18:a.hard?9:5;
    this.note('hit',e.id,d,name,a.begin,Math.round(this.x*1000),e.hp,this.freeze);
    this.emit('hit',a,dead,finish);
    if(dead){this.foes.splice(this.foes.indexOf(e),1);this.out++;if(finish){this.closing=92}}
    else{e.g=Math.min(RANGE-22,e.g+32);e.stun=1;e.wind=0;e.wait=13;e.rush=false;e.left=Math.max(83,e.left);e.swing=0}
    // §4 action=0 here. Freeze frames are presentation-only; the next press is judged on the next tick.
    this.a=null;
    // §6 Apply the halt immediately without consuming duration; step() ticks the clock.
    const u=limit((this.marchSpeed()-4)/8,0,1);this.haltTotal=200-130*u;this.haltLeft=this.haltTotal;
    let near=null;for(const e of this.foes)if(!near||e.g<near.g)near=e;
    this.haltSpeed=near?Math.pow(limit((near.g-0.6)/(RANGE-0.6),0,1),.5):1;
  }
  struck(e){
    e.left=e.budget;e.rush=false;e.wait=41;e.swing=1;e.wind=0;e.g=Math.min(e.g+36,RANGE-12);
    if(this.inv>0)return;
    this.hp--;this.hurt++;this.inv=82;this.combo=0;
    if(!this.active()){this.a=null;this.lock=23;this.pain=30}
    this.note('wound',e.id,this.hp);this.emit('hurt',e);
    if(!this.hp)this.end='败';
  }
  // §7 haltSpeed interpolates by distance to the nearest eligible foe: far → 0, near → 1.
  // §7 haltSpeed interpolates by distance to the nearest eligible foe: far → 0, near → 1.
  // Returns true while slow-down is still active.
  haltUpdate(){
    if(this.haltLeft<=0){this.haltSpeed=1;return false}
    this.haltLeft--;
    let near=null;for(const e of this.foes)if(!near||e.g<near.g)near=e;
    this.haltSpeed=near?Math.pow(limit((near.g-0.6)/(RANGE-0.6),0,1),.5):1;
    return true;
  }
  // §6 FindSpeed() multiplies every enemy advance by haltSpeed.
  march(dx,locked){
    for(let d of [-1,1]){
      let leader=null;for(const e of this.foes){if(e.side!==d)continue;e.run=false;
        if(e===locked){leader=e;continue}
        const minGap=leader?leader.g+146:136;
        e.g=Math.max(minGap,e.g-limit(dx*d,-100,100)*.64);
        if(e.armed&&!leader)e.g=Math.min(RANGE,e.g);
        e.swing=Math.max(0,e.swing-.042);e.stun=Math.max(0,e.stun-.039);
        if(e.wait>0)e.wait--;
        if(!e.wait){
          const speed=(e.g>RANGE?464/e.lead:Math.max(.6,(RANGE-136)/(e.budget-28)))*this.haltSpeed;
          e.g-=Math.min(e.g-minGap,speed);e.stride+=speed*.041;e.run=speed>.04;
        }
        if(e.g<=RANGE&&!e.armed)this.arm(e);
        // §7 EnemyOverlapPlayer: enemies strike when the player is NOT mid-attack.
        // haltSpeed only scales movement; it must not gate the attack itself.
        const playerBusy=this.a&&this.a.age<this.a.span;
        if(!leader&&e.g<=RANGE&&!e.wait&&!playerBusy){
          e.left--;e.wind=limit(1-e.left/(e.rush?72:44),0,1);
          if(e.left<=0){this.struck(e);if(this.end)return}
        }else if(playerBusy)e.wind=Math.max(0,e.wind-.05);else e.wind=0;
        leader=e;
      }
    }
  }
  step(){
    if(this.end)return;this.tick++;
    // §4 Hit-stop freezes the WORLD (enemies, clock) but never the player's input.
    // key() still works during freeze; this.a advances so the slide can finish.
    if(this.freeze){
      this.freeze--;
      if(this.a)this.stepAttack();
      return;
    }
    this.world++;
    if(this.closing){if(--this.closing===0)this.end='胜';return}
    if(this.inv)this.inv--;if(this.pain)this.pain--;if(this.lock)this.lock--;
    if(this.tick-this.last>280)this.combo=0;
    this.haltUpdate();
    let dx=0,locked=null,before=this.x;
    if(this.a){locked=this.a.e;this.stepAttack();dx=this.x-before}
    if(this.closing)return;
    this.march(dx,locked);if(this.end)return;
    const empty=!this.target(-1)&&!this.target(1);
    this.beat+=this.foes.length>=6?.5:empty&&!locked?1.65:1;
    this.feed();
  }
}
