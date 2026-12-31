// Sampled SFX layer. Plays real recordings on top of the synthesized ones.
// Every trigger comes from playEvent (logic-driven), never from a clock.
// Audio is pre-decoded into AudioBuffers so a hit sounds on the contact tick.
let sfxBank={},sfxReady=false,sfxRand=stream(53),sfxPlayed=0;
function sfxLoad(dict){
  // dict: name -> dataURL. Decode all; mark ready when done.
  const names=Object.keys(dict);let left=names.length;
  if(!names.length){sfxReady=true;return}
  for(const n of names){
    const bin=atob(dict[n].split(',')[1]),u8=new Uint8Array(bin.length);
    for(let i=0;i<bin.length;i++)u8[i]=bin.charCodeAt(i);
    ac.decodeAudioData(u8.buffer,b=>{sfxBank[n]=b;if(--left===0)sfxReady=true},()=>{if(--left===0)sfxReady=true});
  }
}
function sfxPick(list){return list[Math.floor(sfxRand()*list.length)]}
function sfx(name,amp=1,d=0,rate=1,delay=0){
  if(!ac||silent||!sfxReady)return;
  const b=sfxBank[name];if(!b)return;
  const t=ac.currentTime+delay,src=ac.createBufferSource(),g=ac.createGain(),pan=ac.createStereoPanner?ac.createStereoPanner():ac.createGain();
  src.buffer=b;src.playbackRate.value=rate;
  if(pan.pan)pan.pan.value=d*.28;
  g.gain.value=amp;src.connect(g);g.connect(pan);pan.connect(bus);
  src.start(t);sfxPlayed++;src.onended=()=>{src.disconnect();g.disconnect();pan.disconnect()};
}
function sfxHit(hard,finish,d,tech){
  // Light: a short clean thud. Heavy: a wider, wetter crack. Finish: layered.
  const detune=.94+.12*sfxRand();
  if(finish){sfx('flick',1.05,d,detune);sfx('splat',.95,d,detune*.92,.012)}
  else if(hard){sfx('splat',.9,d,detune);sfx('flick',.7,d,detune*1.04)}
  else sfx('hit',.85,d,detune);
  // Foe reaction: a short cry (trimmed to ~20% of the original, 34-107ms), so it
  // ends with the hit-stop instead of dragging past it. Starts on the contact tick.
  if(sfxRand()<.78){const p=sfxPick(['pain1','pain5','pain9','pain13','pain17','pain21','pain25','pain29','pain33']);sfx(p,.62,d,.92+.16*sfxRand())}
}
// Player hurt: a short bark, same tick as the hit. Both voices are trimmed to 100ms.
function sfxHurt(d){sfx('yell',.9,d,.94+.12*sfxRand())}
function sfxMiss(d){sfx('miss',.7,d,.96+.08*sfxRand())}
function sfxUnlock(){if(!ac)return;sfxLoad(SFX_DATA||{})}
