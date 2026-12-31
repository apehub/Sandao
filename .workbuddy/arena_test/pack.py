from pathlib import Path
import io,json,base64,sys
root=Path(__file__).resolve().parents[2];here=Path(__file__).resolve().parent
sys.path.insert(0,str(root/'.workbuddy/arena_lib'))
import cv2,numpy as np
from PIL import Image
assets={}
def source(pattern):
 global rgb,alpha
 path=next((root/'art/characters').rglob(pattern));print(path.name)
 rgb=np.array(Image.open(path).convert('L').resize((1620,905),Image.Resampling.LANCZOS))
 alpha=np.zeros_like(rgb);bl=cv2.morphologyEx((rgb<202).astype('uint8'),cv2.MORPH_CLOSE,np.ones((4,4),np.uint8));cs,_=cv2.findContours(bl,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
 for c in cs:
  if cv2.contourArea(c)>18:cv2.drawContours(alpha,[c],0,255,-1)
 rgb=np.clip((rgb.astype(float)-9)*1.03,0,255).astype('uint8')
def cut(name,poly):
 mask=np.zeros_like(rgb);cv2.fillPoly(mask,[np.rint(np.array(poly).reshape(-1,2)*1.5).astype('int32')],255)
 mask=cv2.bitwise_and(alpha,mask);mask=cv2.GaussianBlur(mask,(3,3),.52);x,y,w,h=cv2.boundingRect(mask);assert w>0
 s=np.s_[y:y+h,x:x+w];pic=Image.fromarray(np.dstack((rgb[s],rgb[s],rgb[s],mask[s])));b=io.BytesIO();pic.save(b,'WEBP',quality=94,method=5)
 assets[name]=[x/1.5,y/1.5,w/1.5,h/1.5,'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()]
source('G2*2.png')
cut('idle',[150,0,760,0,760,595,150,595])
cut('hair',[335,0,760,0,760,244,675,244,630,226,593,241,552,238,521,230,486,225,459,220,453,207,395,205,335,198])
cut('body',[519,224,566,229,605,261,627,349,636,388,702,398,693,453,650,442,653,473,592,467,585,439,528,430,544,395,466,424,525,361,516,344,528,308,470,287,518,258])
cut('sleeve',[408,312,482,275,515,295,525,340,500,367,478,339,451,333,449,356,412,340])
cut('fist',[622,244,666,247,671,264,666,288,633,288,613,280])
cut('sabre',[156,198,376,196,435,210,479,208,515,221,520,275,433,278,154,322])
cut('hthigh',[427,471,473,425,522,413,564,428,551,460,527,508,447,510])
cut('hshin',[457,490,501,491,472,552,420,561])
cut('hboot',[367,552,411,549,444,537,474,545,492,575,362,594])
cut('hleg',[566,433,593,437,604,455,633,457,641,518,545,517,543,483])
cut('hcalf',[570,506,606,506,616,544,607,551,579,544])
cut('hshoe',[561,572,578,538,606,544,618,532,706,551,706,590,559,588])
source('S2-A*1.png')
cut('aFace',[390,54,603,56,603,177,544,180,524,181,515,208,490,228,449,241,409,244])
cut('aCoat',[455,234,522,167,589,184,597,192,614,281,633,289,631,331,681,371,626,401,613,446,545,452,548,420,440,362,491,350,487,307,469,296])
cut('aReach',[267,253,414,237,452,237,487,289,397,353,272,348])
cut('aArm',[592,171,699,173,732,199,803,248,804,282,735,276,716,250,673,279,606,255])
cut('aBlade',[631,93,776,107,750,194,720,214,635,166])
cut('aThigh',[380,400,461,366,556,411,543,429,501,456,499,487,379,477])
cut('aFoot',[330,522,410,470,454,473,462,554,327,570])
cut('aBack',[608,399,656,363,722,408,730,463,689,498,624,500])
cut('aBoot',[680,484,719,454,794,517,792,566,684,550])
source('S2-B*2.png')
cut('bFace',[335,110,560,108,561,234,502,260,483,253,476,294,355,336])
cut('bCoat',[436,294,471,272,532,234,542,245,569,338,586,367,629,417,530,460,468,401,483,380,469,382,447,343])
cut('bReach',[257,318,433,298,457,349,359,387,352,416,257,407])
cut('bArm',[535,239,619,222,655,226,702,264,666,307,551,292])
cut('bBlade',[641,219,733,98,807,94,803,200,701,264,682,270])
cut('bThigh',[364,426,461,394,529,445,477,462,487,516,361,502])
cut('bFoot',[306,503,386,496,429,500,446,547,307,544])
cut('bBack',[564,438,626,404,703,460,698,520,599,521])
cut('bBoot',[637,517,692,500,755,523,751,553,659,545])
js=here/'fight.js';page=here/'frame.html'
if js.exists() and page.exists():
 out=root/'Sandao_MoDou.html';text=page.read_text(encoding='utf8').replace('/*FIGHT*/',js.read_text(encoding='utf8')+(here/'scene.js').read_text(encoding='utf8')).replace('/*SPRITES*/',json.dumps(assets,separators=(',',':')))
 out.write_text(text,encoding='utf8');print(len(assets),'embedded parts',out.name,len(text))
