exec(open('.workbuddy/s3.py',encoding='utf8').read().split('main=Image')[0].replace('else .8 if i<3','else (.8 if key[0]==chr(66) else .63) if i<3').replace('y=614','y=575').replace('else .55','else .55'))
base=render(2);K='#383737';H='#585654';W='#f2efe9';G='#aaa6a2';T='#797673';S=3
# local coordinates from centre of hair at baseline
layer=Image.new('RGBA',(1376*S,768*S));d=ImageDraw.Draw(layer)
def pos(x,y):return (round((X+x*z*f)*S),round((Y+y*z)*S))
def line(pts,c=K,w=2):d.line([pos(*p) for p in pts],c,max(1,round(w*z*S)),joint='curve')
def poly(pts,c,w=2):d.polygon([pos(*p) for p in pts],c);line(pts+[pts[0]],K,w)
def egg(x,y,a,b,c,w=2):u,v=pos(x,y);a=round(a*z*S);b=round(b*z*S);d.ellipse((u-a,v-b,u+a,v+b),c,K,round(w*z*S))
def face(x,y,scale,flip,kind):
 global X,Y,z,f
 X,Y,z,f=x,y,scale,flip
 girl=kind=='girl';big=kind=='big';extra=big or girl
 poly([(-54,22),(-48,-16),(-24,-27),(-18,-44),(15,-43),(22,-26),(45,-14),(58,20)],G if girl else T);poly([(-36,-23),(-28,-34),(16,-40),(29,-23),(24,-19),(-13,-13)],W);line([(-47,-9),(-28,-17),(-9,-12)],H,1.3)
 if extra:
  poly([(-18,-34),(-18,-65),(18,-65),(19,-36),(7,-30)],G);poly([(-26,-82),(2,-105),(31,-91),(33,-72),(40,-66),(34,-63),(32,-53),(24,-46),(4,-47),(-14,-58)],W);line([(23,-74),(31,-74)],K,2.8);line([(21,-80),(29,-82)],K,2);line([(29,-57),(34,-58)],K,1.6)
  if girl:egg(28,-72,1.6,2.8,K,1);line([(21,-61),(24,-64)],T,1);line([(25,-61),(28,-64)],T,1)
  poly([(-32,-58),(-39,-80),(-30,-99),(-12,-110),(13,-108),(30,-98),(37,-86),(21,-91),(26,-83),(10,-88),(14,-74),(7,-62),(-7,-49),(-26,-46)],K);egg(5,-67,7,9,W);line([(2,-66),(5,-70),(8,-66)],H,1.4)
  if big:
   poly([(-44,-25),(-39,-39),(-14,-32),(16,-35),(19,-26),(-14,-20)],H);poly([(-26,-108),(-30,-119),(-21,-129),(-4,-128),(2,-120),(-3,-106)],K);line([(-27,-108),(-2,-106)],G,3);line([(-38,-111),(11,-103)],K,3);line([(-29,-92),(-18,-99),(-8,-100)],T,1.2)
  else:
   for u,v in [(-29,-99),(18,-109)]:
    egg(u,v,13,14,K);line([(u-8,v-3),(u+5,v+6)],G,2.5)
   poly([(-39,-96),(-59,-83),(-47,-85),(-53,-68),(-33,-91)],H);poly([(-25,-56),(-43,-41),(-53,-45),(-50,-32),(-62,-29),(-35,-24),(-20,-42)],K);line([(-15,-21),(1,-16),(20,-25)],W,3)
   if mode==0:return
   poly([(30,-17),(44,-45),(59,-37),(47,-8)],W);poly([(45,-46),(48,-56),(73,-76),(78,-75),(77,-71),(62,-56),(71,-55),(73,-51),(68,-42),(56,-37)],W);line([(58,-49),(65,-46),(66,-42)],K,1.5);line([(61,-54),(70,-50)],K,1.5)
 else:
  egg(2,-67,36,35,H);egg(36,-61,5,8,G);egg(-32,-62,6,8,G)
  if kind=='cap':poly([(-41,-71),(-35,-91),(-11,-102),(22,-98),(39,-77),(38,-68),(2,-75)],T);line([(-40,-76),(0,-81),(37,-74)],K,3);egg(-3,-102,5,4,G)
  elif kind=='bun':egg(-10,-101,14,12,H);line([(-26,-96),(6,-93)],G,3)
  else:egg(0,-76,32,25,G);poly([(-33,-70),(-17,-55),(19,-57),(35,-71),(28,-47),(12,-33),(-22,-36)],H)
  line([(-24,-49),(-14,-43)],T,1.2)
 for a in range(3):line([(-36+a*4,-4),(-32+a*4,-10)],H,1)
def talk(x,y,t,side):
 global X,Y,z,f
 X,Y,z,f=x,y,1,side
 poly([(-94,-24),(-85,-32),(70,-32),(87,-28),(92,-17),(90,16),(79,24),(-56,24),(-86,19),(-145,16),(-92,5)],W,2);d.text(((x-1)*S,(y-5)*S),t,font=font(23*S),anchor='mm',fill=K)
def shot(state):
 global mode
 mode=state
 layer.paste((0,0,0,0),(0,0,*layer.size));
 if mode==2:
  for i,u in enumerate(range(10,1380,92)):face(u,791+(i%3)*9,.89 if i%2 else 1,1 if u<688 else -1,['cap','old','bun'][i%3])
 for u,v,s,flip,k in [(15,781,1.22,1,'cap'),(121,787,1.46,1,'big'),(235,797,.98,1,'bun'),(1335,786,1.15,-1,'old'),(1221,779,1.34,-1,'girl'),(1082,807,1.01,-1,'cap')]:face(u,v,s,flip,k)
 if mode==1:talk(353,659,'站稳。',1);talk(978,658,'左边还有俩！',-1)
 return Image.alpha_composite(base.convert('RGBA'),layer.resize(bg.size,R)).convert('RGB')
imgs=[shot(i) for i in range(3)];imgs[1].save('S3-客栈前排看客.png');board=Image.new('RGB',(1456,1850),paper)
for i,t in enumerate(['01    交手时    /    两侧围观，中间留空','02    开打前    /    石不动提醒站稳，苏小满指向左边']):
 y=25+i*916;label(board,40,y,t,30);label(board,1136,y+10,'快活门  ·  客栈前排',22,red);board.paste(imgs[i],(40,y+62));label(board,40,y+843,['左侧：大师兄与食客                              正中：保留脚步与刀光                              右侧：小满和食客','两句并列仅作位置示意，实际依次出现。敌人蓄力前收掉对白。'][i],22)
board.save('S3-围观席双状态.jpg',quality=95);c=Image.new('RGB',(1376,1080),paper)
for i,s in enumerate(['A   两角留人','B   两角加对白','C   满排看客']):
 y=i*356;label(c,1062,y+53,s,25);c.paste(imgs[i].crop((0,320,1376,768)).resize((1010,329),R),(8,y+14));c.paste(imgs[i].resize((275,154),R),(1062,y+111))
c.save('S3-看客密度与小屏.png')