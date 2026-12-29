exec(open('.workbuddy/s2inn.py',encoding='utf8').read().split('def scene(i')[0])
assets=dict(zip(ns+['G3'],zip(en+[a],[369,367,366,352,316,327,369],[213,207,254,237,224,217,244])))
lines=[['B2','B1','G3','B2','B1'],['C2','C1','G3','C2','C1'],['C2','B1','G3','B2','C1'],['C2','B1','G3','A1','B2','C1'],['C2','C1','G3','B1','C2','C1']]; titles=['全员 B · 几何刀客','全员 C · 极简纸人','内 B 外 C · 等身高','A 领班 · 两名 B 和两名 C','B 领班 · 四名 C'];ink='#262728';paper='#f5f2ea';red='#a53827';font=lambda n:ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',n)
def label(o,x,y,s,size=20,col=ink):ImageDraw.Draw(o).text((x,y),s,font=font(size),fill=col)
def render(i,mask=False):
 im=Image.new('RGB',bg.size,paper) if mask else bg.copy();y=614;xx=[.1,.29,.5,.71,.9] if i<3 else [.1,.29,.5,.665,.819,.943];last=0;gaps=[]
 for k,(x,key) in enumerate(zip(xx,lines[i])):
  m,body,foot=assets[key];ratio=1 if key=='G3' else .8 if i<3 else .96 if k==3 else .78 if key[0]=='B' else .63
  if x<.5:foot=m.width-foot;m=ImageOps.mirror(m)
  r=215*ratio/body;w,h=round(m.width*r),round(m.height*r);left=round(x*1376-foot*r);q=m.resize((w,h),R);gaps.append(left-last);last=left+w
  if not mask:
   sh=Image.new('L',(w,16));ImageDraw.Draw(sh).ellipse((w*.12,5,w*.88,11),70);im.paste(ink,(round(x*1376)-w//2,y-8,round(x*1376)-w//2+w,y+8),sh.filter(ImageFilter.GaussianBlur(2)))
  im.paste(ink if mask else q,(left,y-h,left+w,y),q.getchannel('A'))
 if not mask:print(i+1,gaps,1376-last)
 return im
main=Image.new('RGB',(1176,5*690+24),paper);test=Image.new('RGB',(1320,5*218+90),paper);label(test,24,14,'S3   /   客栈群像     01—05',26);label(test,682,24,'原色   275 × 154',17);label(test,1002,24,'剪影   275 × 154',17)
for i in range(5):
 m=render(i);y=24+i*690;label(main,32,y,'0'+str(i+1)+'    '+titles[i],23,red);label(main,750,y+4,'  ·  '.join(lines[i]).replace('G3','三刀'),19);main.paste(m.resize((1112,621),R),(32,y+42));y=75+i*218;label(test,23,y,'0'+str(i+1)+'    '+titles[i],18,red);test.paste(m.crop((0,298,1376,674)).resize((624,171),R),(24,y+33));test.paste(m.resize((275,154),R),(682,y+42));test.paste(render(i,True).resize((275,154),R),(1002,y+42))
main.save('S3-客栈五组全景.jpg',quality=96,subsampling=0);test.save('S3-群像与小屏剪影.png')