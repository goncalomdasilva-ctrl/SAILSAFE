import sys,os,math,re,shutil,csv
from pathlib import Path
sys.path.insert(0,os.path.abspath("work/cad"))
from OCP.gp import gp_Pnt,gp_Vec
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism,BRepPrimAPI_MakeCylinder
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon,BRepBuilderAPI_MakeFace
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.STEPControl import STEPControl_Reader,STEPControl_Writer,STEPControl_AsIs
from OCP.TopAbs import TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.BRep import BRep_Builder
from OCP.TopoDS import TopoDS_Compound
from OCP.gp import gp_Ax2,gp_Dir
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
P=Path(os.environ['SAIL'])
out=Path('outputs/Madeira');out.mkdir(exist_ok=True)
pdf=next(P.parent.glob('SAILSAFE*Lista de corte.pdf'))
shutil.copyfile(pdf,out/'01_Lista_de_corte_original.pdf')
rows=[('P1',4,600,146,3),('P2',2,600,110,3),('P3',2,600,110,3),('P4',2,116,146,3),('P5',2,110,140,9),('P6',2,171,68,3),('P7',4,171,63,3),('P8',4,62,63,3),('P9',4,185,85,3),('P10',4,185,85,3),('P12',2,202.2,116,3),('P13',2,201.2,116,3),('P14',4,207.6,146,3),('TR1',4,338,40,6),('TR2',4,338,33,6),('TR3',4,45,40,6),('TR4',2,344,40,3),('TR5',2,344,39,3),('TR6',2,45,40,3),('Longarina_re',2,170,20,10),('Longarina_proa',2,45,20,10),('Calco',4,24,20,6),('Retencao',2,160,20,10),('Moldura_longa',8,185,8,8),('Moldura_curta',8,69,8,8)]
def rect(w,h):return [(0,0),(w,0),(w,h),(0,h)]
def expand(poly):
 lines=[]
 for (x,y),(xx,yy) in zip(poly,poly[1:]+poly[:1]):
  a,b=yy-y,x-xx
  lines.append((a,b,a*x+b*y+3*math.hypot(a,b)))
 pts=[]
 for (a,b,c),(d,e,f) in zip(lines[-1:]+lines[:-1],lines):
  pts.append(((c*e-b*f)/(a*e-b*d),(a*f-c*d)/(a*e-b*d)))
 return pts
def volume(s):
 g=GProp_GProps();BRepGProp.VolumeProperties_s(s,g);return g.Mass()
b=BRep_Builder();comp=TopoDS_Compound();b.MakeCompound(comp)
names=[];details=[];expected=[]
for row,(name,n,w,h,z) in enumerate(rows):
 for i in range(n):
  X,Y=i*(w+45),row*190
  def prism(poly,base,height):
   maker=BRepBuilderAPI_MakePolygon()
   for x,y in poly:maker.Add(gp_Pnt(X+x,Y+y,base))
   maker.Close()
   return BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(maker.Wire()).Face(),gp_Vec(0,0,height)).Shape()
  poly=rect(w,h);note='';holes=[]
  if name in ['P12','P13']:poly=expand([(0,55.5),(w,0),(w,h),(0,60.5)])
  if name=='P14':poly=expand([(0,22),(w,0),(w,h),(0,116)])
  if name in ['P12','P13','P14']:note='Inclui margem exterior de 3 mm por aresta'
  s=prism(poly,0,z)
  if name=='P10':
   s=BRepAlgoAPI_Cut(s,prism([(15,15),(170,15),(170,70),(15,70)],-1,z+2)).Shape()
   note='Vazado centrado 155 x 55'
  if name in ('P4','P5'):holes=[(w/2,40 if name=='P4' else 37,24)]
  if name=='TR4' and i==0:holes=[(172,20,20)]
  if name=='TR5' and i==0:holes=[(87,19.5,12),(257,19.5,12)]
  for x,y,d in holes:
   ax=gp_Ax2(gp_Pnt(X+x,Y+y,-1),gp_Dir(0,0,1))
   s=BRepAlgoAPI_Cut(s,BRepPrimAPI_MakeCylinder(ax,d/2,z+2).Shape()).Shape()
   note+=f' Ø{d} centro ({x}, {y})'
  ident=f'{name}_{i+1:02}'
  area=abs(sum(x*v-y*u for (x,y),(u,v) in zip(poly,poly[1:]+poly[:1])))/2
  v=(area-(155*55 if name=='P10' else 0)-sum(math.pi*d*d/4 for x,y,d in holes))*z
  assert abs(volume(s)-v)<.001 and BRepCheck_Analyzer(s).IsValid(),ident
  expected.append(v)
  names.append(ident);details.append([ident,w,h,z,note]);b.Add(comp,s)
file=out/'02_Madeira_pecas_corte_R1.step'
writer=STEPControl_Writer();writer.Transfer(comp,STEPControl_AsIs);writer.Write(str(file))
txt=file.read_text('ascii')
it=iter(names)
txt,n=re.subn("MANIFOLD_SOLID_BREP\\(''",lambda m:"MANIFOLD_SOLID_BREP('"+next(it)+"'",txt)
print(n,len(names));assert n==len(names)
file.write_text(txt,'ascii')
reader=STEPControl_Reader();reader.ReadFile(str(file));reader.TransferRoots()
xp=TopExp_Explorer(reader.OneShape(),TopAbs_SOLID);i=0
while xp.More():
 s=xp.Current();assert BRepCheck_Analyzer(s).IsValid()
 box=Bnd_Box();BRepBndLib.Add_s(s,box);y=box.CornerMin().Y();zz=box.CornerMax().Z()
 assert abs(expected[i]-volume(s))<.01 and abs(zz-details[i][3])<.001 and abs(y-(rows.index(next(r for r in rows if names[i]==r[0]+'_'+names[i][-2:]))*190))<6,names[i]
 i+=1;xp.Next()
assert i==n
print('verificados',i)
with open(out/'03_Conferencia.csv','w',encoding='utf-8-sig',newline='') as f:
 csv.writer(f,delimiter=';').writerows([['Peca','Comprimento nominal mm','Largura maxima nominal mm','Espessura mm','Detalhes do STEP em mm']]+details)

