// Sampled SFX layer. Five CC0 impact clips (Kenney / Thwack) played on top of the
// synthesized ones. No voice samples — hit feedback is purely percussive.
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
  // Light: a 100%-low-end thud. Heavy: a wider punch with body. Finish: the heavy
  // punch plus a bright crack on top. All clips are CC0 (see assets/audio/LICENSE.txt).
  const detune=.94+.12*sfxRand();
  if(finish){sfx('splat',.95,d,detune*.92);sfx('flick',1.0,d,detune,.012)}
  else if(hard){sfx('splat',.9,d,detune);sfx('flick',.6,d,detune*1.04)}
  else sfx('hit',.9,d,detune);
}
// Player hurt: the heavy thud variant, same tick as the hit. No voices anywhere.
function sfxHurt(d){sfx('thud',.95,d,.94+.12*sfxRand())}
function sfxMiss(d){sfx('miss',.8,d,.96+.08*sfxRand())}
function sfxUnlock(){if(!ac)return;sfxLoad(SFX_DATA||{})}
