import sys,glob,re
sys.path.insert(0,'.workbuddy/ofdp_readonly_lib')
import dnfile
from dncil.cil.body.reader import read_method_body_from_bytes as read
p=dnfile.dnPE(glob.glob('D:/SteamLibrary/steamapps/common/One Finger Death Punch 2/*/Managed/Assembly-CSharp.dll')[0]);t=p.net.mdtables
for ty in t.TypeDef:
 for m in ty.MethodList:
  f=m.row;name=str(ty.TypeName)+'.'+str(f.Name)
  if not f.Rva or not re.fullmatch(sys.argv[1],name):continue
  out=[]
  for i in read(p.get_data(f.Rva,200000)).instructions:
   v=i.operand
   if getattr(v,'table',None) in (4,6,10):v=t.tables[v.table].rows[v.rid-1].Name
   if isinstance(v,float):v=round(v,5)
   out.append(str(i.offset)+':'+str(i.opcode)+(' '+str(v) if v!=None else ''))
  n=int(sys.argv[3]);a=sorted({j for k,x in enumerate(out) if re.search(sys.argv[2],x) for j in range(max(k-n,0),min(k+n+1,len(out)))})
  if a:print(name,len(out),' '.join(out[j] for j in a))
