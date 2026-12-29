from PIL import Image,ImageDraw,ImageFilter,ImageFont
from pathlib import Path
import numpy as np
D=Path('art/characters/刘三刀/03-黑白手绘探索'); files=sorted(D.glob('S1-*.png'))+[next(Path('images/场景').glob('A*1.png'))]; names=['A1','A2','B1','B2','C1','C2','OLD'];R=Image.Resampling.LANCZOS
F=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',18)
def cut(p,b=False):
 im=Image.open(p).convert('RGB');im=im.crop((0,0,1010,1536)) if b else im
 mask=im.convert('L').point(lambda x:255 if x>182 else 0).filter(ImageFilter.MinFilter(5)); ImageDraw.floodfill(mask,(0,0),128);alpha=mask.point(lambda x:0 if x==128 else 255).filter(ImageFilter.MinFilter(5));im.putalpha(alpha);im=im.crop(alpha.getbbox());return im.resize((round(im.width*369/im.height),369),R)
a=cut(next(D.glob('G3*2.png')));b=cut(next(D.glob('B-G3*2.png')),True);print(a.size,b.size)
def scene(i,x=.5,hero=a,sil=False):
 im=Image.open(files[i]).convert('RGB');y=1275 if i==6 else 1229;cx=round(2752*x);left=cx-int(hero.width*(.67 if hero is a else .57)); top=y-369;sh=Image.new('L',im.size);ImageDraw.Draw(sh).ellipse((cx-112,y-8,cx+103,y+10),90);im.paste((20,20,20),mask=sh.filter(ImageFilter.GaussianBlur(5)));im.paste((10,10,10) if sil else hero,(left,top,left+hero.width,y),hero.getchannel('A'));return im
board=Image.new('RGB',(1656,1988),'#222328'); small=Image.new('RGB',(1460,8*189+12),'#222328')
def tag(o,x,y,t):ImageDraw.Draw(o).text((x,y),t,font=F,fill='#f6edde')
for j,i in enumerate([0,1,2,3,4,5,6,5]):
 x=10+823*(j%2);y=497*(j//2);im=scene(i,hero=b if j==7 else a);tag(board,x,y+6,names[i]+('   /   B-G3' if j==7 else '   /   G3'));board.paste(im.resize((813,454),R),(x,y+34));
 if j==7:continue
 for k,m in enumerate([im,im.convert('L'),scene(i,sil=True).convert('L'),scene(i,.25),scene(i,.75)]):
  xx=15+287*k;yy=44+j*189;small.paste(m.resize((275,154),R),(xx,yy));tag(small,xx,yy+155,names[i])
for k,t in enumerate(['G3   /   24%','GRAY','SILHOUETTE','LEFT   /   25%','RIGHT   /   75%']):tag(small,15+287*k,10,t)
board.save('S1-客栈角色对照.jpg',quality=95);small.crop((0,0,1460,1370)).save('S1-小屏与走位.png');board.resize((900,1080),R).save('.workbuddy/s1final.jpg',quality=95)