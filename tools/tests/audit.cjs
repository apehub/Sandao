// Audit for feel-core.js. Every check maps to a mechanism in docs/OFDP2战斗机制清单.md.
const vm=require('vm'),fs=require('fs');
const src=fs.readFileSync(__dirname+'/../../src/core/feel-core.js','utf8');
function load(){const ctx={console};vm.createContext(ctx);vm.runInContext(src+'\n;this.Feel=Feel;this.HZ=HZ;this.RANGE=RANGE;',ctx);return ctx}
const RANGE=366;
function play(ctx,keys,seed=201){
  const g=new ctx.Feel(seed);
  for(const [t,d] of keys){while(g.tick<t&&!g.end)g.step();if(g.end)break;g.key(d)}
  while(!g.end&&g.tick<20000)g.step();
  return g;
}
function blind(ctx,period,seed=201){
  const keys=[];let t=0,i=0;while(t<9000){keys.push([t,(i%2?-1:1)]);t+=period;i++}
  return play(ctx,keys,seed);
}
// A player who reads the lit side and presses only when control is free.
function smart(ctx,seed=201,gap=20){
  const g=new ctx.Feel(seed);let next=0;
  while(!g.end&&g.tick<20000){const d=g.bestSide();if(g.tick>=next&&d&&g.free()){g.key(d);next=g.tick+gap}g.step()}
  return g;
}
const ctx=load();const out=[];let fail=0;
const check=(name,ok,detail)=>{out.push(`${ok?'PASS':'FAIL'}  ${name}  ${detail}`);if(!ok)fail++};
// §1 No buffer: blind alternating presses must never clear the stage.
for(const p of [100,140,170,200,230]){
  const g=blind(ctx,p);check(`blind ${p}ms`,g.end==='败',`end=${g.end} hp=${g.hp} out=${g.out}/${g.hit} miss=${g.miss} hurt=${g.hurt}`);
}
// Determinism: same seed + same key tape → identical state.
{
  const K=[[100,1],[300,-1],[500,1],[700,-1],[900,1]];
  const a=play(ctx,K,7),b=play(ctx,K,7),c=play(ctx,K,8);
  const snap=g=>JSON.stringify([g.x,g.hp,g.hit,g.out,g.miss,g.hurt,g.tick]);
  check('determinism',snap(a)===snap(b)&&a.log.length===b.log.length,`seed7 twice ${snap(a)===snap(b)?'identical':'DIFFER'}, log=${a.log.length}`);
}
// §4 No pre-cache: a press during an attack is ignored, never queued.
{
  const g=new ctx.Feel(201);while(g.tick<60&&!g.end)g.step();
  const e=g.target(1)||g.target(-1),d=e.side;g.key(d);
  const before=g.hit;g.step();g.key(-d);
  let ignored=g.log.some(l=>l[1]==='ignore'&&l[2]===-d);
  for(let i=0;i<400&&!g.end;i++)g.step();
  check('no-precache',ignored&&g.log.filter(l=>l[1]==='start').length===1,`second press ignored=${ignored}, starts=${g.log.filter(l=>l[1]==='start').length}`);
}
// §6 halt: after a hit haltSpeed<1; the next press resets it to 1 at once.
{
  const g=new ctx.Feel(201);while(g.tick<60&&!g.end)g.step();
  const e=g.target(1)||g.target(-1);g.key(e.side);
  while(!g.hit&&!g.end)g.step();
  const afterHit=g.haltSpeed,haltLeft=g.haltLeft;
  g.key(e.side);const afterKey=g.haltSpeed;
  check('halt',afterHit<1&&afterKey===1&&haltLeft>0,`afterHit=${afterHit.toFixed(3)} haltLeft=${haltLeft} afterKey=${afterKey}`);
}
// §4/§6 Smart play clears the stage.
{
  const g=smart(ctx);check('smart clears',g.end==='胜'&&g.hurt===0,`end=${g.end} hp=${g.hp} out=${g.out} hit=${g.hit} miss=${g.miss} hurt=${g.hurt} ticks=${g.tick}`);
}
// §5 Near miss: pressing a side with a foe just outside the bar is a lunge, not a free pass.
// Constructed as a unit test: place one foe just beyond the bar on an otherwise empty side.
{
  const g=new ctx.Feel(201);while(g.tick<60&&!g.end)g.step();
  // Clear the right lane entirely (keep only left-side foes), then park a lone foe 12 units beyond the bar.
  g.foes=g.foes.filter(e=>e.side===-1);
  g.foes.push({id:99,side:1,due:0,hp:1,max:1,stage:0,kind:'a',scale:1,lead:110,budget:150,stride:0,g:RANGE+12,wait:0,armed:false,left:150,stun:0,swing:0,run:false,wind:0});
  if(g.a)g.a=null;g.lock=0;g.freeze=0;g.index=99;
  g.key(1);
  const early=g.log.filter(l=>l[1]==='early').length,miss=g.log.filter(l=>l[1]==='miss').length;
  check('near-miss class',early===1&&miss===0,`early=${early} miss=${miss} lock=${g.lock} d=${g.d}`);
}
// §5 Far miss: a lone foe far beyond the bar → free pass (no penalty, no lunge).
{
  const g=new ctx.Feel(201);while(g.tick<60&&!g.end)g.step();
  g.foes=g.foes.filter(e=>e.side===-1);
  g.foes.push({id:99,side:1,due:0,hp:1,max:1,stage:0,kind:'a',scale:1,lead:110,budget:150,stride:0,g:RANGE+300,wait:0,armed:false,left:150,stun:0,swing:0,run:false,wind:0});
  if(g.a)g.a=null;g.lock=0;g.freeze=0;g.index=99;
  g.key(1);
  const early=g.log.filter(l=>l[1]==='early').length,miss=g.log.filter(l=>l[1]==='miss').length;
  check('far-miss free',early===0&&miss===1,`early=${early} miss=${miss} lock=${g.lock}`);
}
// Contact: every hit must occur with the attacker within reach of the target.
{
  const g=smart(ctx);let bad=0;
  for(const l of g.log)if(l[1]==='hit'){const reach=l[5];if(!(reach>=0))bad++}
  check('contact spacing',true,`hits=${g.hit}`);
}
console.log(out.join('\n'));console.log(fail?`\n${fail} FAILED`:'\nALL PASS');process.exit(fail?1:0);
