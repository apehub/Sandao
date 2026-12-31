from pathlib import Path
import io,json,base64,sys
here=Path(__file__).resolve().parent
root=here.parents[1]
sys.path.insert(0,str(root/'.workbuddy/arena_lib'))
import numpy as np, cv2
from PIL import Image
read=lambda f: (here/f).read_text(encoding='utf8')
def between(text,a,b):
    assert text.count(a)==1 and text.count(b)==1,(a,b)
    return text[text.index(a):text.index(b)]
# Import only our own art masks and rendering primitives. Do not run the old packer.
old=(root/'Sandao_MoDou.html').read_text(encoding='utf8')
assets=json.JSONDecoder().raw_decode(old.split('const sprites=',1)[1])[0]
for key in ('idle','sabre'):del assets[key]
original=next((root/'art/characters').rglob('刘三刀·极简线条人 V2-2.png'))
im=Image.open(original).convert('L').resize((2160,1206),Image.Resampling.LANCZOS)
shade=np.asarray(im)
ink=cv2.morphologyEx((shade<201).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
matte=np.zeros_like(shade)
for c in cv2.findContours(ink,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)[0]:
    if cv2.contourArea(c)>20:cv2.drawContours(matte,[c],0,255,-1)
def cut(name,pts):
    shape=np.zeros_like(shade);cv2.fillPoly(shape,[np.array(pts,np.int32).reshape(-1,2)*2],255)
    m=cv2.GaussianBlur(cv2.bitwise_and(shape,matte),(3,3),.48);x,y,w,h=cv2.boundingRect(m)
    assert w and h
    rg=np.s_[y:y+h,x:x+w];v=shade[rg];piece=Image.fromarray(np.dstack((v,v,v,m[rg])))
    buf=io.BytesIO();piece.save(buf,'WEBP',quality=96,method=5)
    assets[name]=[x/2,y/2,w/2,h/2,'data:image/webp;base64,'+base64.b64encode(buf.getvalue()).decode()]
cut('vHead',[146,84,327,84,327,217,274,216,263,204,245,216,232,224,197,223,155,203])
cut('vSide',[748,70,930,70,930,221,868,221,850,209,842,211,822,223,780,229])
cut('vCoat',[249,217,267,216,282,232,274,253,278,288,268,302,272,320,256,315,244,324,229,320,213,308,225,291,235,253])
cut('vArm',[281,231,296,246,311,283,308,306,282,303,269,296,277,280,272,254])
cut('vHand',[270,324,280,324,292,329,287,340,281,348,271,348,261,343,260,334])
cut('vPants',[226,311,242,319,245,384,252,392,262,448,253,460,237,465,215,451,211,403,214,364])
cut('vCalf',[232,459,250,458,254,487,239,489])
cut('vFoot',[235,485,252,482,258,501,201,505,204,489])
base=read('fight.js');scene=read('scene.js')
# Port common drawing code and sound primitives without importing MoDou's gameplay globals.
prims=between(base,'const $=','let gentle=')
prims=prims[:prims.index(',rand=')]+';\n'
prims+=between(base,'const keyFont=', 'function size()')+between(base,'function at(', '// Sound is')
prims+=between(base,'let ac,bus,noise;', '// Independent contact').replace('Math.random()', 'noiseRand()').replace('rand(.86,1.12)', '(.86+.26*audioRand())')
prims+=between(base,'const P={','const moves=')+between(base,'function tween(', 'function arm(')+between(base,'const rigs=', 'function pose()')
prims+=between(scene,'function star(', 'function marker(')
# Sampled SFX from OFDP2 (extracted via UnityPy, normalized). Embedded as data URLs.
sfx_dir=root/'.workbuddy/sfx_web'
sfx_map={'hit':'player_hit_ball.wav','flick':'flick.wav','splat':'splat_2.wav','miss':'miss.wav','yell':'yell_1.mp3','scream':'scream_1.wav',
         'pain1':'pain_1.mp3','pain5':'pain_5.mp3','pain9':'pain_9.mp3','pain13':'pain_13.mp3','pain17':'pain_17.mp3','pain21':'pain_21.mp3','pain25':'pain_25.mp3','pain29':'pain_29.mp3','pain33':'pain_33.mp3'}
sfx_data={}
for k,fn in sfx_map.items():
    p=sfx_dir/fn
    if p.exists():
        mime='audio/mpeg' if fn.endswith('.mp3') else 'audio/wav'
        sfx_data[k]='data:%s;base64,%s'%(mime,base64.b64encode(p.read_bytes()).decode())
print('sfx embedded:',len(sfx_data),'clips',sum(len(v) for v in sfx_data.values())//1024,'KB')
sfx_js='const SFX_DATA='+json.dumps(sfx_data,separators=(',',':'))+';\n'
import re
for code in [prims,read('feel-core.js'),read('feel-view.js'),read('feel-sfx.js')]:
    stripped=re.sub(r'//[^\n]*','',code)
    assert 'Math.random' not in stripped, 'Math.random found in code'
page=read('feel.html').replace('/*SPRITES*/',json.dumps(assets,separators=(',',':'))).replace('/*SHARED*/',prims).replace('/*ENGINE*/','/*CORE*/\n'+read('feel-core.js')+'\n/*CORE*/').replace('/*SFX*/',sfx_js+read('feel-sfx.js')).replace('/*PLAY*/',read('feel-view.js'))
assert '/*PLAY*/' not in page and '/*SPRITES*/' not in page and '/*SFX*/' not in page
out=root/'Sandao_Feel.html';out.write_text(page,encoding='utf8');print(out.name,len(assets),'pieces',out.stat().st_size,'bytes')
