"""METAR Rev D precision-fit enclosure. mm. Requires cadquery 2.8. Run beside script."""
import cadquery as cq
from pathlib import Path
import json, zipfile, xml.etree.ElementTree as ET
P=Path(__file__).resolve().parent
L,W,H=190,135,48
wall=3; pilot=4.4 # PROVISIONAL; coupon selects actual diameter
lid_pts=[(9,9),(181,9),(9,126),(181,126)]
tray_pts=[(131,20),(131,115)]
BX,BY,BZ=5.5,48,9
board_pts=[(2.54,2.54),(48.26,2.54),(2.54,30.48),(48.26,30.48)]
R=P.parent/'References'
with zipfile.ZipFile(R/'Adafruit-Sparkle-Motion-PCB-main.zip') as z:
 for f in [x for x in z.namelist() if x.endswith('.brd')]:
  r=ET.fromstring(z.read(f)); holes=sorted((float(e.get('x')),float(e.get('y'))) for e in r.findall('.//board/elements/element') if e.get('package')=='MOUNTINGHOLE_2.5_PLATED'); assert holes==sorted(board_pts)
model=cq.importers.importStep(str(R/'6100 Sparkle Motion.step')).val()
pcb=max(model.Solids(),key=lambda s:s.Volume()); bb=pcb.BoundingBox(); assert abs(bb.xlen-50.8)<.01 and abs(bb.ylen-33.147)<.01
step_holes=[]
for f in pcb.Faces():
 b=f.BoundingBox()
 if f.geomType()=='CYLINDER' and abs(b.xlen-2.5)<.001 and abs(b.ylen-2.5)<.001 and abs(b.zlen-1.57)<.001:step_holes.append((round(f.Center().x,3),round(f.Center().y,3)))
assert sorted(step_holes)==sorted(board_pts)

def box(x,y,z,l,w,h):
 return cq.Workplane('XY').box(l,w,h,centered=(False,False,False)).translate((x,y,z))
def cyl(x,y,z,r,h):
 return cq.Workplane('XY').center(x,y).circle(r).extrude(h).translate((0,0,z))
def slot(x,y,z,l,w,h):
 return cq.Workplane('XY').center(x,y).slot2D(l,w,90).extrude(h).translate((0,0,z))
def boss(s,x,y,top):
 return s.union(cyl(x,y,3,4.5,top-3)).cut(cyl(x,y,top-4.8,pilot/2,5))
base=box(0,0,0,L,W,H).cut(box(3,3,3,L-6,W-6,H))
# Mounting ears, four; external fasteners separately sourced
for x in [48,142]:
 for y in [-12,W]:
  base=base.union(box(x-10,y,0,20,12,3)).cut(cyl(x,y+6,-1,2.25,5))
for x,y in lid_pts: base=boss(base,x,y,H)
for x,y in tray_pts: base=boss(base,x,y,11)
# Open-top cable exit notches, diameter and jacket fit to be verified; lid closes them
def board_mounts(s):
 for u,v in board_pts:
  x,y=BX+u,BY+v
  s=s.union(cyl(x,y,3,3.5,3)).union(cyl(x,y,6,2,3)).cut(cyl(x,y,-1,1.2,11)).cut(cyl(x,y,-.1,2.25,1.7))
 return s
base=board_mounts(base).cut(box(-1,51,5,5,28,20))
for x in [112,153]: base=base.cut(box(x-4,-1,38,8,5,11))
# Air intake slots, in rear wall, away from cable exits; no dust/water rating
for x in [92,106,120,134,148,162]: base=base.cut(box(x-1.5,W-4,10,3,5,14))
lid=box(0,0,0,L,W,3)
for x,y in lid_pts: lid=lid.cut(cyl(x,y,-1,1.75,5))
# internal alignment rails, printed lid top-down; 0.5mm clearance per side
for x,y,l,w in [(3.5,25,2,85),(L-5.5,25,2,85),(25,W-5.5,140,2)]: lid=lid.union(box(x,y,3,l,w,2))
for x in [104,118,132,146,160]:
 for y in [48,87]: lid=lid.cut(slot(x,y,-1,24,3,5))
# Engraved top labels, 0.6 mm deep, contrast-fill optional after print.
for x,y,t,size in [(45,67,'METAR',11),(45,54,'WEATHER MAP',4),(28,29,'5V / USB',4),(112,12,'BANK A',4),(153,12,'BANK B',4)]:
 lid=lid.cut(cq.Workplane('XY').center(x,y).text(t,size,0.6,font='DejaVu Sans',kind='bold',combine=False))
# Retain wiring sled; board mounts directly to base.
wire=box(84,15,0,94,105,3)
for x,y in tray_pts: wire=wire.cut(cyl(x,y,-1,1.75,5))
for x in [92,113,135,156,170]:
 for y in [32,57,82,106]: wire=wire.cut(slot(x,y,-1,15,3.5,5))
gauge=board_mounts(box(0,44,0,64,41,3).union(box(0,44,3,3,41,24))).cut(box(-1,51,5,5,28,20))
# coupons: four insert diameters, 4.8mm blind holes from top; labels in drawing
coupon=box(0,0,0,64,17,9)
for i,d in enumerate([4.0,4.2,4.4,4.6]): coupon=coupon.cut(cyl(8+16*i,8.5,4.2,d/2,5))
# generate local origin for print sleds; lid printed flat face down as modeled
parts={'M101_Base':base,'M102_Lid':lid,'M104_Harness_Sled':wire.translate((-84,-15,0)),'M105_Insert_Coupon':coupon,'M106_Board_Fit_Gauge':gauge.translate((0,-44,0))}
checks={}
for name,obj in parts.items():
 shape=obj.val(); assert shape.isValid() and len(obj.solids().vals())==1,name
 cq.exporters.export(obj,str(P/(name+'.step')))
 cq.exporters.export(obj,str(P/(name+'.stl')),tolerance=.05,angularTolerance=.1)
 bb=shape.BoundingBox();checks[name]={'valid_solid':True,'bounding_box_mm':[round(bb.xlen,3),round(bb.ylen,3),round(bb.zlen,3)],'volume_mm3':round(shape.Volume(),1)}
# Compare vendor board against enclosure, retaining the board as a separate reference.
lid_assembled=lid.mirror('XY').translate((0,0,51)); harness=wire.translate((0,0,11)); mounted=model.translate(cq.Vector(BX,BY,BZ))
# Only solids crossing potentially occupied regions need exact intersection.
for name,part in [('base',base),('lid',lid_assembled),('harness',harness)]:
 collisions=[]; tested=0
 for i,s in enumerate(mounted.Solids()):
  b=s.BoundingBox();p=part.val().BoundingBox()
  if b.xmax<p.xmin or b.xmin>p.xmax or b.ymax<p.ymin or b.ymin>p.ymax or b.zmax<p.zmin or b.zmin>p.zmax:continue
  if name=='base' and b.xmin>3.01 and b.zmin>9.001:continue
  tested+=1; v=part.val().intersect(s).Volume()
  if v>1e-5:collisions.append([i,round(v,6)])
 checks['board_vs_'+name]={'tested_solids':tested,'collisions':collisions};print(name,collisions,flush=True)
for a,b,n in [(base,lid_assembled,'base_vs_lid'),(base,harness,'base_vs_harness'),(harness,lid_assembled,'harness_vs_lid')]:
 checks[n]=round(a.val().intersect(b.val()).Volume(),7)
assy=cq.Assembly(name='METAR_Rev_D');assy.add(base,name='Base');assy.add(harness,name='Harness_sled');assy.add(lid_assembled,name='Lid');assy.add(mounted,name='Adafruit_6100_reference');assy.save(str(P/'M100_Assembly.step'))
checks['source_board_holes_mm']=step_holes;checks['base_holes_mm']=[[BX+x,BY+y] for x,y in board_pts];checks['board_origin_mm']=[BX,BY,BZ]
(P/'geometry_checks.json').write_text(json.dumps(checks,indent=2))
