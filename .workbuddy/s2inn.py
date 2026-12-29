exec(open('.workbuddy/inn_s1.py',encoding='utf8').read().split('def scene')[0])
from PIL import ImageOps
ns=['A1','A2','B1','B2','C1','C2'];en=[cut(p) for p in sorted(Path('art/characters/普通敌人/01-歪嘴刀客').glob('S2-*.png'))];print([m.size for m in en]);bg=Image.open(files[5]).resize((1376,768),R);white='#f3efe6';dark='#242527'
def scene(i,h=28,n=2,sil=False):
 im=Image.new('RGB',bg.size,white) if sil else bg.copy();y=614
 def put(m,x,ratio,anchor):
  ht=round(768*h*.01*ratio);w=round(m.width*ht/m.height);q=m.resize((w,ht),R);cx=round(x*1376);l=cx-round(w*anchor);mask=q.getchannel('A');
  if not sil:
   shadow=Image.new('L',(w,18));ImageDraw.Draw(shadow).ellipse((w*.08,5,w*.92,13),61);im.paste((20,20,20),(cx-w//2,y-9,cx-w//2+w,y+9),shadow.filter(ImageFilter.GaussianBlur(3)))
  im.paste((12,12,12) if sil else q,(l,y-ht,l+w,y),mask)
 for u in ([.71] if n==1 else [.29,.71] if n==2 else [.098,.29,.71,.902]):put(en[i] if u>.5 else ImageOps.mirror(en[i]),u,.88,.55 if u>.5 else .45)
 put(a,.5,1,.67);return im
for idx,(title,opts,cols,w,t) in enumerate([('S2-v2-六稿对阵',[(i,28,n) for i in range(6) for n in (1,2)],2,688,384),('S2-v2-四敌比例',[(i,h,4) for h in (24,28,32) for i in (0,2,4)],3,602,336),('S2-v2-小屏剪影',[(i,h,n) for i in range(6) for h,n in [(24,2),(28,2),(32,2),(28,4),(28,0)]],5,275,154)]):
 o=Image.new('RGB',((w+10)*cols+10,(t+40)*(len(opts)//cols)+10),dark);draw=ImageDraw.Draw(o)
 for j,(i,h,n) in enumerate(opts):
  x=10+j%cols*(w+10);y=10+j//cols*(t+40);draw.text((x,y),ns[i]+'   /   '+str(h)+'%   /   '+('MASK' if not n else 'x'+str(n)),font=F,fill=white);o.paste(scene(i,h,n or 2,not n).resize((w,t),R),(x,y+29))
 o.save(title+'.png')