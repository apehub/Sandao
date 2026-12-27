from pathlib import Path
import sys,subprocess
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[3]/'.anim-deps'))
import numpy as np, cv2 as cv, imageio_ffmpeg as ff
F=ff.get_ffmpeg_exe()
W,H=1920,1080
out=D/'P1-炸毛三刀-从嚣张到认怂-v1.mp4'
a,b=[cv.imdecode(np.fromfile(str(p),np.uint8),1) for p in sorted(D.glob('02A-A-*.png'))[:2]]
# Anchor all poses at the shoe line, not the hairline.
poses=[]
for im,c,base in [(b,510,1493),(b,1442,1488),(a,1440,1492),(b,2323,1486),(a,2315,1492)]:
 x=c-451; patch=im[:,x:x+902].copy(); bg=im[0,0].astype(float)
 dist=np.max(abs(patch.astype(float)-bg),axis=2)
 mask=(dist>46).astype(np.uint8); mask=cv.morphologyEx(mask,cv.MORPH_CLOSE,np.ones((4,4),np.uint8))
 n,lab,stats,_=cv.connectedComponentsWithStats(mask); main=(lab==1+stats[1:,4].argmax()).astype(np.uint8)
 cv.floodFill(main,None,(0,0),2); main=(main!=2).astype(np.uint8)
 alpha=cv.GaussianBlur(main*255,(3,3),.65); poses.append((cv.merge((*cv.split(patch),alpha)),x,base))
Y,X=np.mgrid[0:H,0:W].astype(np.float32)
rng=np.random.default_rng(19)
light=1-(X/960-1)**2*.032-(Y/540-1)**2*.028
paper=np.clip(np.array([227,245,252])*light[:,:,None]+rng.normal(0,1.6,(H,W,1)),0,255).astype(np.uint8)
# body controls: time, drawing, rise, lean, shoulder lift, head angle, spread
keys=[(0,0,0,0,0,0,0),(.42,0,6,4,3,-1,0),(.85,0,-3,7,-2,1,0),(1.07,0,3,16,2,-3,0),(1.32,0,4,18,4,-3,0),(1.52,0,-36,38,6,5,-.06),(1.61,0,-16,23,6,2,-.03),(1.65,1,8,6,10,-2,-.035),(1.79,1,34,-20,12,-6,.055),(2.03,1,0,0,0,0,0),(2.34,1,5,-6,0,-1,0),(2.53,1,15,-13,5,-4,.02),(2.75,1,3,-6,0,-1,0),(2.94,1,-20,24,9,4,-.03),(3,2,4,0,2,-2,0),(3.18,2,22,-20,4,-6,.025),(3.94,2,12,-15,8,-4,.012),(4.06,2,5,-11,3,-3,0),(4.21,2,6,-12,3,-3,0),(4.25,1,7,-11,2,-3,0),(4.47,1,7,-11,2,-3,0),(4.51,3,23,4,-8,-3,.035),(4.64,3,5,3,10,0,0),(4.85,3,5,3,10,0,0),(5.12,3,-32,-4,32,4,-.04),(5.32,3,-18,-2,26,2,-.02),(5.68,3,-24,-5,29,3,-.03),(5.83,4,-25,-5,26,4,-.03),(6.03,4,-44,4,36,6,-.04),(6.28,4,-22,5,22,2,-.03),(6.48,4,-23,6,21,2,-.03),(6.53,3,-24,6,21,2,-.03),(6.8,3,-6,10,13,-1,0),(7.02,3,-27,22,17,5,-.025),(7.24,3,-10,9,14,0,0),(7.6,3,-13,8,12,1,0),(8,3,-10,9,15,0,0)]
Y,X=np.mgrid[0:1080:3,0:840:3].astype(np.float32);X=(X-420)/.607; Y=(Y-986)/.607
clip=lambda z:np.clip(z,0,1)
def bell(z):return np.exp(-z*z)
def frame(t):
 j=next(i for i in range(1,len(keys)) if keys[i][0]>t);l,r=keys[j-1],keys[j];u=(t-l[0])/(r[0]-l[0]);u=u*u*(3-2*u);p=l[1]; im,x,base=poses[p];rise,lean,shr,deg,spread=np.array(l[2:])*(1-u)+np.array(r[2:])*u
 laugh=0
 if 3<=t<4.06:
  laugh=np.sin(2*np.pi*3.35*(t-3))*min(1,(4.06-t)*8);rise+=14*laugh;shr+=12*laugh;deg-=2.6*laugh
 y=Y+base;w=clip(-Y/960);s=bell((y-570)/205);h=clip((560-y)/210);rad=deg*.01745*h
 xx=X/(1+spread*s)-lean*w+(y-395)*rad; yy=y+rise*w+shr*s-X*rad
 if p in (1,2):
  q=bell((xx-240)/118)*bell((yy-503)/154);yy+=q*(14*np.sin(t*11)+22*bell((t-1.85)/.22));xx+=q*8*np.sin(t*11)
 if p==2:
  yy+=(yy-323)*bell((xx+30)/95)*bell((yy-323)/68)*(.26-.25*laugh)
 if p in (0,3):
  eye=282 if p==0 else 311; blink=sum(bell((t-k)/.047) for k in ([.75,1.49] if p==0 else [5.56,7.31]));yy+=np.clip((yy-eye)*2,-27,27)*blink*bell((yy-eye)/53)*bell((xx-34)/145)
 if p==3:
  xx+=bell((yy-312)/41)*bell((xx-4)/38)*9*clip((t-4.51)*12);yy+=bell((yy-414)/40)*bell((xx-65)/95)*6*np.sin(4*t)
 mx=cv.resize(xx+451,(840,H),interpolation=cv.INTER_CUBIC);my=cv.resize(yy,(840,H),interpolation=cv.INTER_CUBIC)
 layer=cv.remap(im,mx.astype(np.float32),my.astype(np.float32),cv.INTER_LINEAR,borderMode=cv.BORDER_CONSTANT);f=paper.copy();roi=f[:,540:1380];shade=np.zeros((H,840),np.uint8);cv.ellipse(shade,(420,982),(int(166+66*(p in [1,2])),13),0,0,360,43,-1,cv.LINE_AA);roi[:]=(roi.astype(np.float32)*(1-cv.GaussianBlur(shade,(31,31),7)[:,:,None]/255)).astype(np.uint8)
 alpha=layer[:,:,3:4].astype(np.float32)/255;roi[:]=(roi*(1-alpha)+layer[:,:,:3]*alpha).astype(np.uint8)
 for start,end,cx,cy,side in [(1.65,1.94,1170,225,1),(4.5,4.86,736,218,-1)]:
  if start<t<end:
   k=(t-start)/(end-start);z=np.sin(k*np.pi);color=(58,67,193) if side<0 else (63,56,45)
   for a0 in [-1.06,-.53,-.08]:
    v=np.array([side*np.cos(a0),np.sin(a0)]);n=np.array([-v[1],v[0]])*5*z;pt=np.array([cx,cy])+v*38*k;cv.fillConvexPoly(f,np.int32([pt,pt+v*65*z+n,pt+v*65*z-n]),color,cv.LINE_AA)
 return f
cmd=[F,'-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','24','-i','-','-an','-vcodec','libx264','-crf','16','-preset','fast','-pix_fmt','yuv420p','-movflags','+faststart',str(out)]
with subprocess.Popen(cmd,stdin=subprocess.PIPE) as enc:
 for i in range(192):enc.stdin.write(frame(i/24).tobytes())
 enc.stdin.close();assert enc.wait()==0
cap=cv.VideoCapture(str(out));print(out.stat().st_size,cap.get(cv.CAP_PROP_FPS),cap.get(cv.CAP_PROP_FRAME_COUNT));assert cap.get(cv.CAP_PROP_FRAME_COUNT)==192
for i in (0,42,77,112,145,191):
 cap.set(cv.CAP_PROP_POS_FRAMES,i);ok,img=cap.read();assert ok;print(i,cv.boundingRect((cv.cvtColor(img,6)<140).astype(np.uint8)))
cap.release()
