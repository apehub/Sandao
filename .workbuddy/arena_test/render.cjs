const gfx=require('@napi-rs/canvas'),fs=require('fs'),vm=require('vm');
const source=fs.readFileSync('Sandao_MoDou.html','utf8').split('<script>')[1].split('</script>')[0];
const stage=gfx.createCanvas(1440,810);stage.getBoundingClientRect=()=>({left:0,width:1440,height:810});
let el={stage},now=100;const env={document:{getElementById:id=>el[id]??(el[id]={dataset:{}})},devicePixelRatio:1,performance:{now:()=>now},console,save:n=>fs.writeFileSync(__dirname+'/'+n+'.jpg',stage.toBuffer('image/jpeg',93)),bump:t=>now+=t};vm.createContext(env);
(async()=>{const sprites=vm.runInContext(source.slice(0,source.indexOf('const W=')).split('const $=')[0]+'sprites',env);for(const part of Object.values(sprites))part[4]=await gfx.loadImage(Buffer.from(part[4].split(',')[1],'base64'));
vm.runInContext(source.slice(source.indexOf('const $='),source.indexOf('Promise.all(Object.values'))+`
ready=true;size();reset();render();save('title');c.fillStyle=paper;c.fillRect(0,0,1440,810);
let i=0;for(let nm of ['guard','straight','blade','kick','head','low','dash','high','hurt']){let x=210+468*(i%3),y=260+267*Math.floor(i/3);at(x,y,0,.89);hero(P[nm],0,1);end();i++}save('poses');
started=true;clock=.08;start(1,inRange(1));for(let j=0;j<14;j++)step(.004);render();save('dash');for(let j=0;j<18;j++)step(.004);render();save('hit');for(let j=0;j<45;j++)step(.004);render();save('follow');`,env)})().catch(e=>{console.error(e);process.exitCode=1});