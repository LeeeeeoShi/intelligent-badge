from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
import json
import math
import uuid

from sexpdata import Symbol, dumps, loads
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

ROOT = Path(__file__).parent
OUT = ROOT / 'generated'
PROJECT = 'intelligent-badge-lite-rev-c'
OUT.mkdir(parents=True, exist_ok=True)
GND, VDD = 'GND', '+3V2'

@dataclass
class Part:
    ref: str
    value: str
    fp: str
    xy: tuple
    pins: dict
    group: str
    rot: int = 0

parts = []
def part(ref, value, fp, xy, pins, group, *, rot=0):
    mapping = {str(number): (name, net) for number, name, net in pins}
    parts.append(Part(ref, value, fp, xy, mapping, group, rot))

def pair(ref, value, fp, xy, a, b, group, *, rot=0):
    part(ref, value, fp, xy, [(1,'1',a),(2,'2',b)], group, rot=rot)

def res(ref, value, xy, a, b, group, *, rot=0):
    pair(ref,value,'R0603',xy,a,b,group,rot=rot)

def cap(ref,value,xy,a,group,*,large=False,rot=0):
    pair(ref,value,'C0805' if large else 'C0603',xy,a,GND,group,rot=rot)

def pins(names, signals):
    return [(index, name, net) for index, (name, net) in enumerate(zip(names.split(), signals), 1)]

mod = 'GND 3V3 EN IO4 IO5 IO6 IO7 IO15 IO16 IO17 IO18 IO8 IO19 IO20 IO3 IO46 IO9 IO10 IO11 IO12 IO13 IO14 IO21 IO47 IO48 IO45 IO0 IO35 IO36 IO37 IO38 IO39 IO40 IO41 IO42 RXD0 TXD0 IO2 IO1 GND EP'
part('U1','ESP32-S3-WROOM-1-N16R8','WROOM',(109.0,99.0),pins(mod,[
    GND,VDD,'CHIP_EN','IMU_SDA','IMU_SCL','IMU_INT','KEY','LCD_D3','LCD_RST',None,'BL_EN',
    None,'USB_DM_MCU','USB_DP_MCU',None,None,None,'LCD_CS','LCD_D0','LCD_CLK','LCD_D1','LCD_D2',
    None,None,None,None,'BOOT',None,None,None,None,None,None,None,None,'UART_RX','UART_TX',
    None,'VBAT_ADC',GND,GND]),'core',rot=270)
res('R1','10k',(96.7,88.7),VDD,'CHIP_EN','core')
cap('C1','1u',(100.1,88.7),'CHIP_EN','core')
res('R2','10k',(96.7,94.6),VDD,'BOOT','core')
cap('C2','22u X5R',(103.4,87.1),VDD,'core',large=True)
cap('C3','100n',(105.6,85.5),VDD,'core')
pair('SW1','Wired side key (solder lands)','SW',(77.6,99.0),'KEY',GND,'core',rot=90)
res('R3','10k',(81.5,98.4),VDD,'KEY','core')
part('J4','Internal debug pads','HDR5',(93.8,99.7),pins('GND RX TX EN BOOT',
    [GND,'UART_RX','UART_TX','CHIP_EN','BOOT']),'core')

imu = 'SA0 SDX SCX INT1 VDDIO GND GND VDD INT2 NC1 NC2 CS SCL SDA'
part('U2','LSM6DS3TR-C','IMU',(84.9,94.8),pins(imu,[
    GND,GND,GND,'IMU_INT',VDD,GND,GND,VDD,None,None,None,VDD,'IMU_SCL','IMU_SDA']),'imu')
res('R4','4.7k',(88.8,95.4),VDD,'IMU_SDA','imu')
res('R5','4.7k',(88.8,97.4),VDD,'IMU_SCL','imu')
cap('C4','100n',(82.0,94.5),VDD,'imu',rot=90)
cap('C5','100n',(84.3,91.4),VDD,'imu')

part('J1','FH12-16S-0.5SH (0.5 mm, 16P)','FPC16',(99.0,83.0),pins(
    'LEDK LEDA GND CS CLK RESET D3 D2 D1 D0 TE VCC IOVCC GND GND GND',
    ['BL_K','VSYS',GND,'LCD_CS','LCD_CLK','LCD_RST','LCD_D3','LCD_D2','LCD_D1','LCD_D0',
     'LCD_TE','LCD_2V8',VDD,GND,GND,GND]),'lcd',rot=180)
part('TP1','LCD TE test point','TEST1',(97.75,87.3),pins('TE',['LCD_TE']),'lcd')
part('U5','TLV75528PDBVR','SOT23-5',(111.9,86.4),pins('IN GND EN NC OUT',[VDD,GND,VDD,None,'LCD_2V8']),'lcd')
cap('C6','1u X7R',(115.1,85.6),'LCD_2V8','lcd')
cap('C13','1u X7R',(109.7,82.9),VDD,'lcd')
res('R6','10k',(96.1,86.1),VDD,'LCD_CS','lcd')
res('R7','10k',(96.0,90.0),VDD,'LCD_RST','lcd')

part('U6','TLV9001IDBVR','SOT23-5',(85.6,103.5),pins(
    'OUT V- IN+ IN- V+',['BL_OP',GND,'BL_REF','BL_SENSE',VDD]),'led')
part('Q1','AO3400A','SOT23',(89.8,106.6),pins('G S D',['BL_GATE','BL_SENSE','BL_K']),'led')
pair('R22','2.49R 1%','R0603',(89.8,109.5),'BL_SENSE',GND,'led')
res('R23','15k 1%',(80.0,103.3),'BL_EN','BL_REF','led')
res('R24','1k 1%',(81.3,105.6),'BL_REF',GND,'led')
res('R25','100R',(87.3,106.9),'BL_OP','BL_GATE','led')
cap('C14','100n',(85.9,100.7),VDD,'led')
res('R26','100k',(82.2,101.4),'BL_EN',GND,'led')
res('R27','100k',(86.8,109.0),'BL_GATE',GND,'led')

part('J2','Rear dock contact lands','MAG_BACK6',(100.0,120.5),pins(
    'GND 5V GND D- D+ DETECT',[GND,'VBUS',GND,'MAG_DM','MAG_DP',GND]),'usb')
pair('JP1','D- maintenance / OPEN','OPEN_SERVICE',(101.5,117.8),'USB_DM','MAG_DM','usb')
pair('JP2','D+ maintenance / OPEN','OPEN_SERVICE',(106.4,117.8),'USB_DP','MAG_DP','usb')
res('R10','22R',(103.1,109.7),'USB_DM','USB_DM_MCU','usb')
res('R11','22R',(106.3,109.7),'USB_DP','USB_DP_MCU','usb')
part('U7','USBLC6-2SC6','SOT23-6',(103.1,113.0),pins('IO1 GND IO2 IO2 VBUS IO1',
    ['MAG_DP',GND,'MAG_DM','MAG_DM','VBUS','MAG_DP']),'usb')

part('U3','BQ24073RGTR','BQ24073',(95.0,112.8),pins(
    'TS BAT BAT CE EN2 EN1 PGOOD VSS CHG OUT OUT ILIM IN TMR TD ISET EP',
    ['BAT_NTC','VBAT','VBAT',GND,'EN2',GND,None,GND,None,'VSYS','VSYS','CHG_ILIM',
     'VBUS','CHG_TMR',GND,'CHG_ISET',GND]),'chg')
part('J3','S3B-PH-K-S or B3B-PH-K-S capped harness','JST_PH3',(84.8,113.4),pins('BAT+ BAT- NTC',['VBAT',GND,'BAT_NTC']),'chg',rot=90)
res('R12','4.42k 1%',(96.0,109.8),'CHG_ISET',GND,'chg')
res('R13','4.64k 1%',(99.7,113.6),'CHG_ILIM',GND,'chg')
res('R14','46.4k 1%',(99.7,115.4),'CHG_TMR',GND,'chg')
res('R16','100k',(92.9,109.8),'VBUS','EN2','chg')
cap('C7','4.7u X7R',(96.7,116.3),'VBUS','chg',large=True)
cap('C8','10u X7R',(92.0,115.0),'VBAT','chg',large=True)
cap('C9','10u X7R',(92.0,117.9),'VSYS','chg',large=True)
res('R18','220k 1%',(91.4,101.8),'VBAT','VBAT_ADC','chg')
res('R19','220k 1%',(91.4,103.6),'VBAT_ADC',GND,'chg')
cap('C10','100n',(94.4,104.6),'VBAT_ADC','chg')

part('U4','TPS63802DLAR','TPS63802',(111.7,112.4),pins(
    'EN MODE AGND FB PG VOUT L2 GND L1 VIN',
    ['VSYS',GND,GND,'VFB',None,VDD,'SW_L2',GND,'SW_L1','VSYS']),'buck')
pair('L1','XGL3012-471 0.47uH','IND3',(115.65,112.4),'SW_L1','SW_L2','buck',rot=270)
res('R20','499k 0.1%',(107.35,111.6),VDD,'VFB','buck')
res('R21','93.1k 0.1%',(107.35,113.5),'VFB',GND,'buck')
cap('C11','10u X7R',(113.1,109.55),'VSYS','buck',large=True)
cap('C12','47u X5R',(110.6,115.7),VDD,'buck',large=True)
cap('C15','47u X5R',(114.7,116.2),VDD,'buck',large=True)

part('H1','M1.6 Clearance','MOUNT',(79.2,93.5),[],'core')
part('H2','M1.6 Clearance','MOUNT',(112.6,121.0),[],'core')

@dataclass
class Pad:
    num: str
    x: float
    y: float
    w: float
    h: float
    angle: float = 0
    shape: str = 'rect'
    kind: str = 'smd'
    drill: tuple = ()
    paste: bool = True

def sub(obj, name):
    return next((row for row in obj if type(row) is list and row and str(row[0]) == name), None)

def from_library(filename):
    content = loads((ROOT / filename).read_text())
    pads = []
    for row in content:
        if type(row) is not list or not row or str(row[0]) != 'pad':
            continue
        at, size, drill = (sub(row,name) for name in ('at','size','drill'))
        pads.append(Pad(str(row[1]) if row[1] is not None else '', *at[1:3], *size[1:3],
                        at[3] if len(at)>3 else 0, str(row[3]), str(row[2]), tuple(drill[1:]) if drill else (),
                        'F.Paste' in map(str,sub(row,'layers')[1:])))
    return pads


def pin(n,x,y,w,h,**kwargs):
    return Pad(str(n),x,y,w,h,**kwargs)

def qfn(ep):
    coords=[(-1.45,y,.70,.24) for y in [-.75,-.25,.25,.75]]
    coords += [(x,1.45,.24,.70) for x in [-.75,-.25,.25,.75]]
    coords += [(1.45,y,.70,.24) for y in [.75,.25,-.25,-.75]]
    coords += [(x,-1.45,.24,.70) for x in [.75,.25,-.25,-.75]]
    return [pin(i,*p) for i,p in enumerate(coords,1)] + [pin(17,0,0,ep,ep)]

footprints={
    'WROOM':(18,25.5,from_library('module.kicad_mod')),
    'R0603':(1.6,.8,[pin(1,-.8,0,.8,.9),pin(2,.8,0,.8,.9)]),
    'C0603':(1.6,.8,[pin(1,-.8,0,.8,.9),pin(2,.8,0,.8,.9)]),
    'C0805':(2,1.25,[pin(1,-.95,0,.95,1.4),pin(2,.95,0,.95,1.4)]),
    'IND3':(3,3,[pin(1,-1.0,0,1.25,2.5),pin(2,1.0,0,1.25,2.5)]),
    'SW':(3.6,2.5,[pin(1,-1.65,0,1.05,1.35),pin(2,1.65,0,1.05,1.35)]),
    'SOT23':(2.9,1.3,[pin(1,-.95,-1,.65,1.00),pin(2,.95,-1,.65,1.00),pin(3,0,1,.65,1.00)]),
    'SOT23-6':(2.9,1.55,[pin(i,x,y,.62,.95) for i,(x,y) in enumerate([(-.95,1.05),(0,1.05),(.95,1.05),(.95,-1.05),(0,-1.05),(-.95,-1.05)],1)]),
    'HDR5':(9.0,1.6,[pin(i+1,(i-2)*1.75,0,.95,1.2,paste=False) for i in range(5)]),
    'JST_PH3':(7.8,5.5,[pin(i+1,(i-1)*2,0,1.65,1.65,kind='thru_hole',shape='circle',drill=(.75,),paste=False) for i in range(3)]),
    'FPC16':(11.60,5.7,from_library('FH12-16P.kicad_mod')),
    'BQ24073':(3,3,qfn(1.68)),
    'TPS63802':(2,3,[pin(i,-.93,(i-3)*.5,.62,.25) for i in range(1,6)]+[pin(i,.93,(8-i)*.5,.62,.25) for i in range(6,11)]),
    'IMU':(2.5,3,[pin(i,x,y,w,h) for i,(x,y,w,h) in enumerate([
        (1,.90,.32,.32),(1,.30,.32,.32),(1,-.30,.32,.32),(1,-.90,.32,.32),
        (.50,-1.25,.32,.32),(0,-1.25,.32,.32),(-.50,-1.25,.32,.32),
        (-1,-.90,.32,.32),(-1,-.30,.32,.32),(-1,.30,.32,.32),(-1,.90,.32,.32),
        (-.50,1.25,.32,.32),(0,1.25,.32,.32),(.50,1.25,.32,.32)],1)]),

}

# Use the public catalog land patterns for the three regulator/sensor packages.
cat=ROOT/'exact'/'Vendor.pretty'
for code,dimensions,filename in [('IMU',(3,2.5),'LGA-14_L3.0-W2.5-P0.50-TL.kicad_mod'),('TPS63802',(2,3),'VSON-10_L3.0-W2.0-P0.50-TL.kicad_mod'),('BQ24073',(3,3),'QFN-16_L3.0-W3.0-P0.50-TL-EP1.7.kicad_mod')]:
    pads=from_library(str(cat/filename))
    if code=='BQ24073':
        for pad in pads:
            if pad.num=='17':
                pad.w=pad.h=1.68
                pad.shape='rect'
                pad.paste=False
    footprints[code]=(*dimensions,pads)

# Package orientation is expressed in the PCB's positive-y-down local coordinates.
for p in footprints['WROOM'][2]:
    if p.num == '41' and p.kind == 'smd':
        p.paste = False


def dock_pad(index,x):
    pad = pin(index,x,0,1.85,1.85, shape="circle", paste=False)
    pad.back = True
    return pad
footprints["MAG_BACK6"] = (17,2.2,[dock_pad(i+1,x) for i,x in enumerate((-7.5,-4.5,-1.5,1.5,4.5,7.5))])
footprints["OPEN_SERVICE"] = (2.7,1.5,[pin(1,-.90,0,1.15,1.3,paste=False),pin(2,.90,0,1.15,1.3,paste=False)])
footprints["SOT23-5"] = (3,2.8,[pin(i,x,y,1.0,.56) for i,(x,y) in enumerate([(-1.1,-.95),(-1.1,0),(-1.1,.95),(1.1,.95),(1.1,-.95)],1)])
footprints["TEST1"] = (1.0,1.0,[pin(1,0,0,.9,.9,shape="circle",paste=False)])
for pad in footprints["SW"][2]:
    pad.paste = False
footprints["MOUNT"] = (2.0,2.0,[pin("",0,0,1.8,1.8,shape="circle",kind="np_thru_hole",drill=(1.8,),paste=False)])
footprints = {key:val for key,val in footprints.items() if any(part_.fp==key for part_ in parts)}
for part_ in parts:
    assert set(part_.pins) <= {pad.num for pad in footprints[part_.fp][2]},part_.ref

nets = {n:i for i,n in enumerate(sorted({v for p in parts for _,v in p.pins.values() if v}),1)}
no_connect_nets = {
    (part.ref, number): f"unconnected-({part.ref}-{pin_name}-Pad{number})"
    for part in parts
    for number, (pin_name, net) in part.pins.items()
    if net is None
}
board_nets = dict(nets)
for serial, name in enumerate(sorted(no_connect_nets.values()), start=len(board_nets)+1):
    board_nets[name] = serial
disc = Point(100,100).buffer(26.4, quad_segs=40)
board_shape = disc.intersection(box(73,73,118,127))
outline = [(round(x,4),round(y,4)) for x,y in list(board_shape.exterior.coords)[:-1]]
def rot(x,y,angle):
    a=math.radians(angle)
    return x*math.cos(a)+y*math.sin(a), -x*math.sin(a)+y*math.cos(a)


def xy_abs(part_,p):
    dx,dy=rot(p.x,p.y,part_.rot)
    return part_.xy[0]+dx, part_.xy[1]+dy


def qs(value):
    return json.dumps(str(value),ensure_ascii=False)

def uid(*value):
    return str(uuid.uuid5(uuid.NAMESPACE_URL,PROJECT+'/'+'/'.join(str(f) for f in value)))

def fm(x):
    return f'{x:.5f}'.rstrip('0').rstrip('.') or '0'

# Footprints are embedded in the PCB and also supplied as a project library.
footprints['WROOM'][2][:] = [p for p in footprints['WROOM'][2] if p.num]

def fp_body(code):
    w,h,_=footprints[code]
    ox,oy=(0,-3.0) if code=='WROOM' else (0,0)
    return ox-w/2,oy-h/2,ox+w/2,oy+h/2

def make_footprint(code,part_=None):
    key='Badge:'+code if part_ else code
    signals={n[0]:n[1][1] for n in part_.pins.items()} if part_ else {}
    x,y=(part_.xy if part_ else (0,0)); angle=part_.rot if part_ else 0
    reference=part_.ref if part_ else 'REF**'
    value=part_.value if part_ else code
    side='B' if any(getattr(p,'back',False) for p in footprints[code][2]) else 'F'
    mirror=' (justify mirror)' if side=='B' else ''
    rows=[f'(footprint {qs(key)}'+('' if part_ else ' (version 20221018) (generator pcbnew)'),
          f'  (layer "{side}.Cu")']
    if part_:
        rows.extend([f'  (at {fm(x)} {fm(y)} {angle})', f'  (tstamp {uid("footprint",reference)})'])
        if part_.pins:
            rows.append(f'  (path "/{uid("symbol",reference)}")')
    x1,y1,x2,y2=fp_body(code)
    attributes = "through_hole" if any(p.drill for p in footprints[code][2]) else "smd"
    if code=="MOUNT":
        attributes += " board_only exclude_from_pos_files exclude_from_bom"
    rows.extend([f'  (attr {attributes})',
                 f'  (fp_text reference {qs(reference)} (at 0 {fm(y1-0.65)} {angle}) (layer "{side}.Fab") (effects (font (size 0.9 0.9) (thickness 0.13)){mirror}) (tstamp {uid(reference,"fp-ref")}))',
                 f'  (fp_text value {qs(value)} (at 0 {fm(y2+.7)} {angle}) (layer "{side}.Fab") hide (effects (font (size 0.65 0.65) (thickness 0.1)){mirror}) (tstamp {uid(reference,"fp-value")}))',
                 f'  (fp_rect (start {fm(x1)} {fm(y1)}) (end {fm(x2)} {fm(y2)}) (layer "{side}.Fab") (width 0.1) (fill none) (tstamp {uid(reference,"fp-outline")}))'])
    if code=='WROOM':
        rows.extend([f'  (fp_line (start -9 -9) (end 9 -9) (layer "F.Fab") (width 0.1) (tstamp {uid(reference,"antenna")}))',
                     f'  (fp_text user "ANTENNA" (at 0 -11.9) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))) (tstamp {uid(reference,"antenna-text")}))'])
    for index,p in enumerate(footprints[code][2]):
        name=signals.get(p.num)
        if not name and part_:
            name = no_connect_nets.get((part_.ref,p.num))
        netname=f' (net {board_nets[name]} {qs(name)})' if name else ''
        layers='"*.Cu" "*.Mask"' if p.drill else f'"{side}.Cu" "{side}.Mask"'+(f' "{side}.Paste"' if p.paste else '')
        drill=' (drill '+' '.join(map(str,p.drill))+')' if p.drill else ''
        extra=' (roundrect_rratio 0.2)' if p.shape=='roundrect' else ''
        rows.append(f'  (pad {qs(p.num)} {p.kind} {p.shape} (at {fm(p.x)} {fm(p.y)} {fm(p.angle+angle)}) (size {fm(p.w)} {fm(p.h)}){drill} (layers {layers}){extra}{netname} (tstamp {uid(reference,"pad",index)}))')
    if code=='BQ24073':
        for i,x_ in enumerate([-.39,.39]):
            for j,y_ in enumerate([-.39,.39]):
                rows.append(f'  (pad "" smd rect (at {x_} {y_} {angle}) (size 0.61 0.61) (layers "F.Paste") (tstamp {uid(reference,"thermal-paste",i,j)}))')
    if code=='WROOM':
        for i,x_ in enumerate([-2.3,0,2.3]):
            for j,y_ in enumerate([-1.4,.9,3.2]):
                rows.append(f'  (pad "" smd rect (at {x_} {y_} {angle}) (size 1.3 1.3) (layers "F.Paste") (tstamp {uid(reference,"paste",i,j)}))')
    return '\n'.join(rows+[')'])


def board_file(tracks=(), vias=()):
    rows=['(kicad_pcb (version 20221018) (generator pcbnew)',
          '  (general (thickness 1.0))', '  (paper "A4")',
          '  (title_block (title "Intelligent Badge | Rev C Lite") (rev "Rev C P0 - engineering prototype"))',
          '  (layers (0 "F.Cu" signal) (1 "In1.Cu" power) (2 "In2.Cu" signal) (31 "B.Cu" signal) (32 "B.Adhes" user "B.Adhesive") (33 "F.Adhes" user "F.Adhesive") (34 "B.Paste" user) (35 "F.Paste" user) (36 "B.SilkS" user "B.Silkscreen") (37 "F.SilkS" user "F.Silkscreen") (38 "B.Mask" user) (39 "F.Mask" user) (40 "Dwgs.User" user "User.Drawings") (41 "Cmts.User" user "User.Comments") (44 "Edge.Cuts" user) (46 "B.CrtYd" user "B.Courtyard") (47 "F.CrtYd" user "F.Courtyard") (48 "B.Fab" user) (49 "F.Fab" user))',
          '  (setup (pad_to_mask_clearance 0))','  (net 0 "")']
    rows.extend(f'  (net {no} {qs(name)})' for name,no in board_nets.items())
    rows.extend(make_footprint(p.fp,p) for p in parts)
    for i,(a,b) in enumerate(zip(outline,outline[1:]+outline[:1])):
        rows.append(f'  (gr_line (start {fm(a[0])} {fm(a[1])}) (end {fm(b[0])} {fm(b[1])}) (layer "Edge.Cuts") (width 0.05) (tstamp {uid("outline",i)}))')
    for x,y,t in [(100,108,'REV C LITE P0'),(100,117.5,'MAG CONTACTS')]:
        rows.append(f'  (gr_text {qs(t)} (at {x} {y}) (layer "B.SilkS") (effects (font (size 1.05 1.05) (thickness 0.15)) (justify mirror)) (tstamp {uid("silkback",t)}))')
    for i,(name,layer,w,x1,y1,x2,y2) in enumerate(tracks):
        if abs(x1-x2)+abs(y1-y2)<0.00001: continue
        rows.append(f'  (segment (start {fm(x1)} {fm(y1)}) (end {fm(x2)} {fm(y2)}) (width {fm(w)}) (layer {qs(layer)}) (net {nets[name]}) (tstamp {uid("route",i)}))')
    for i,(name,x,y,w,drill) in enumerate(vias):
        rows.append(f'  (via (at {fm(x)} {fm(y)}) (size {fm(w)}) (drill {fm(drill)}) (layers "F.Cu" "B.Cu") (net {nets[name]}) (tstamp {uid("via",i)}))')
    # Keep the WROOM antenna bay clear across all copper layers.
    points = " ".join(f"(xy {x} {y})" for x,y in [(118.0,89.8),(127,89.8),(127,108.2),(118.0,108.2)])
    rows.append(f'  (zone (net 0) (net_name "") (layers "F.Cu" "In1.Cu" "In2.Cu" "B.Cu") (tstamp {uid("rf-keepout")}) (hatch edge 0.5) (keepout (tracks not_allowed) (vias not_allowed) (pads allowed) (copperpour not_allowed) (footprints allowed)) (polygon (pts {points})))')
    # In1 is reserved for a ground reference and refilled in PCB Editor.
    zone=Polygon(outline).buffer(-0.30)
    points=' '.join(f'(xy {fm(x)} {fm(y)})' for x,y in list(zone.exterior.coords)[:-1])
    rows.append(f'  (zone (net {nets[GND]}) (net_name "GND") (layer "In1.Cu") (tstamp {uid("GNDplane")}) (hatch edge 0.5) (connect_pads yes (clearance 0.2)) (min_thickness 0.2) (fill yes (thermal_gap 0.25) (thermal_bridge_width 0.3)) (polygon (pts {points})))')
    return '\n'.join(rows+[')',''])



positions = {'core':(65,68,22,130,4), 'imu':(260,65,185,108,3),
             'lcd':(385,64,334,111,3), 'led':(506,64,451,112,3),
             'chg':(65,211,24,258,4), 'buck':(262,221,212,264,3),
             'usb':(390,221,335,272,3)}
major = {'core':['U1','J4'], 'imu':['U2'], 'lcd':['J1','U5'],'led':['U6','Q1'],
         'chg':['U3','J3'], 'buck':['U4','L1'], 'usb':['J2','U7']}
sp = {}
for group,(mx,my,x,y,columns) in positions.items():
    for i,ref in enumerate(major[group]):
        if ref=='J4': sp[ref]=(144,65)
        elif group=='chg' and ref=='J3': sp[ref]=(137,220)
        elif group=='buck' and ref=='L1': sp[ref]=(280,245)
        else: sp[ref]=(mx,my+i*24)
    local=[p for p in parts if p.group==group and p.ref not in sp]
    for i,p in enumerate(local): sp[p.ref]=(x+37*(i%columns),y+14*(i//columns))
def geometry(p):
    two=len(p.pins)==2
    x=2.54 if two else 10.16
    pins=list(p.pins.items())
    left=pins[:(len(pins)+1)//2]; right=pins[len(left):]
    height=max(len(left),len(right),2)*1.27+1.27
    rows=[]
    for sign,side in [(-1,left),(1,right)]:
        for j,(number,(name,net)) in enumerate(side):
            y=1.27*(len(side)-1)-2.54*j
            rows.append((number,name,net,sign,x,y))
    return two,x,height,rows


def prop(key,value,i,x,y,hidden=False,size=1):
    return f'(property {qs(key)} {qs(value)} (id {i}) (at {fm(x)} {fm(y)} 0) (effects (font (size {size} {size})){" hide" if hidden else ""}))'


def symbol_description(p,prefix='Badge:'):
    two,x,h,rows=geometry(p)
    id_=prefix+p.ref
    header=f'(symbol {qs(id_)} (pin_names (offset 0.65){" hide" if two else ""}) (pin_numbers{" hide" if two else ""}) (in_bom yes) (on_board yes)'
    if not two: header=header.replace(' (pin_numbers)','')
    items=[prop('Reference',p.ref.rstrip('0123456789'),0,0,h+1.5),prop('Value',p.value,1,0,-(h+1.9)),prop('Footprint','Badge:'+p.fp,2,0,0,True),prop('Datasheet','',3,0,0,True)]
    parts_=[f'  (symbol "{p.ref}_0_1" (rectangle (start {-x} {h}) (end {x} {-h}) (stroke (width 0.20) (type default)) (fill (type background))))',f'  (symbol "{p.ref}_1_1"']
    for number,name,net,sign,_,y in rows:
        type_='passive' if net else 'no_connect'
        parts_.append(f'    (pin {type_} line (at {fm(sign*(x+2.54))} {fm(y)} {0 if sign<0 else 180}) (length 2.54) (name {qs(name)} (effects (font (size 0.95 0.95)))) (number {qs(number)} (effects (font (size 0.75 0.75)))))')
    return '\n'.join([header,*items,*parts_,'  )',')'])


def schematic_file():
    rows=['(kicad_sch (version 20211123) (generator eeschema)', f'  (uuid {uid("root")})','  (paper "A2")',
          '  (title_block (title "Intelligent Badge | Rev C Lite") (rev "Rev C P0 - engineering prototype") (comment 1 "Verify FPC and battery samples before fabrication."))',
          '  (lib_symbols',*[symbol_description(p) for p in parts],'  )']
    groups=[(25,22,'CPU / DEBUG'),(194,22,'6-AXIS IMU'),(321,22,'2.1 INCH QSPI'),(461,22,'BACKLIGHT'),
            (25,177,'1S CHARGER'),(217,177,'3.18 V RAIL'),(338,177,'DOCK / SERVICE')]
    for i,(x,y,n) in enumerate(groups):
        rows.append(f'  (text {qs(n)} (at {x} {y} 0) (effects (font (size 2.5 2.5) bold) (justify left)) (uuid {uid("heading",i)}))')
    notes=[(25,327,'J2 pins from the product display face: 1 GND, 2 5V, 3 GND, 4 D-, 5 D+, 6 DETECT.'),
           (25,337,'Service bridges normally open. USB power is supplied by the dock, not the host PC.'),
           (25,347,'Verify FPC contact side, charger limits, pack and LED peak current before energizing.')]
    for i,(x,y,n) in enumerate(notes):
        rows.append(f'  (text {qs(n)} (at {x} {y} 0) (effects (font (size 1.55 1.55)) (justify left)) (uuid {uid("notes",i)}))')
    for p in parts:
        if not p.pins: continue
        x,y=(round(pos/1.27)*1.27 for pos in sp[p.ref])
        two,half,h,pr=geometry(p)
        rows.extend([f'  (symbol (lib_id "Badge:{p.ref}") (at {x} {y} 0) (unit 1) (in_bom yes) (on_board yes) (uuid {uid("symbol",p.ref)})',
                     '    '+prop('Reference',p.ref,0,x,y-h-1.5), '    '+prop('Value',p.value,1,x,y+h+1.9),
                     '    '+prop('Footprint','Badge:'+p.fp,2,x,y,True), '    '+prop('Datasheet','',3,x,y,True)])
        for pn,_,_,_,_,_ in pr: rows.append(f'    (pin {qs(pn)} (uuid {uid(p.ref,"pin",pn)}))')
        rows.append('  )')
        for number,name,net,sign,_,y0 in pr:
            a=x+sign*(half+2.54); b=a+sign*3.81; c=y-y0
            if net:
                rows.append(f'  (wire (pts (xy {fm(a)} {fm(c)}) (xy {fm(b)} {fm(c)})) (stroke (width 0) (type default)) (uuid {uid(p.ref,"wire",number)}))')
                rows.append(f'  (global_label {qs(net)} (shape passive) (at {fm(b)} {fm(c)} {0 if sign>0 else 180}) (effects (font (size 0.94 0.94)) (justify left bottom)) (uuid {uid(p.ref,"label",number)}))')
            else:
                rows.append(f'  (no_connect (at {fm(a)} {fm(c)}) (uuid {uid(p.ref,"NC",number)}))')
    rows.append('  (sheet_instances (path "/" (page "1")))')
    rows.append('  (symbol_instances')
    for p in (c for c in parts if c.pins): rows.append(f'    (path "/{uid("symbol",p.ref)}" (reference {qs(p.ref)}) (unit 1) (value {qs(p.value)}) (footprint {qs("Badge:"+p.fp)}))')
    return '\n'.join(rows+['  )',')',''])


def emit_sources(tracks=(),vias=()):
    pretty=OUT/'Badge.pretty'
    pretty.mkdir(exist_ok=True)
    (OUT/(PROJECT+'.kicad_pcb')).write_text(board_file(tracks,vias))
    (OUT/(PROJECT+'.kicad_sch')).write_text(schematic_file())
    (OUT/'Badge.kicad_sym').write_text('(kicad_symbol_lib (version 20211014) (generator kicad_symbol_editor)\n'+ '\n'.join(symbol_description(p,'') for p in parts)+'\n)\n')
    (OUT/'fp-lib-table').write_text('(fp_lib_table (version 7) (lib (name "Badge") (type "KiCad") (uri "${KIPRJMOD}/Badge.pretty") (options "") (descr "Project footprints")))\n')
    (OUT/'sym-lib-table').write_text('(sym_lib_table (version 7) (lib (name "Badge") (type "KiCad") (uri "${KIPRJMOD}/Badge.kicad_sym") (options "") (descr "Project symbols")))\n')
    for key in footprints: (pretty/(key+'.kicad_mod')).write_text(make_footprint(key)+'\n')
    settings={'meta':{'filename':PROJECT+'.kicad_pro','version':1},'board':{'design_settings':{'rules':{'min_clearance':0.15,'min_track_width':0.15,'min_via_diameter':0.55,'min_through_hole_diameter':0.30,'min_copper_edge_clearance':0.25}}}}
    settings['net_settings']={'meta':{'version':4},'classes':[{'name':'Default','clearance':.15,'track_width':.20,'via_diameter':.6,'via_drill':.3,'diff_pair_width':.20,'diff_pair_gap':.18,'diff_pair_via_gap':.25,'wire_width':6,'bus_width':12}],'net_colors':None,'netclass_assignments':None,'netclass_patterns':[]}
    settings['board']['design_settings']['rules']['min_hole_clearance']=.20
    (OUT/(PROJECT+'.kicad_pro')).write_text(json.dumps(settings,indent=2)+'\n')

# Specctra export uses positive y upwards and orthogonal pads in the placed orientation.
clr=.15
trackw=.18
viaw,vdrill=.60,.30

def pad_size(pad,angle):
    if round((pad.angle+angle)/90)%2:
        return pad.h,pad.w
    return pad.w,pad.h

def outline_in_um():
    return ' '.join(f'{round(x*1000)} {round(-y*1000)}' for x,y in outline+[outline[0]])


def dsn_file():
    rows=[f'(pcb {qs(PROJECT)}', ' (parser (string_quote ") (space_in_quoted_tokens on) (host_cad "KiCad") (host_version "8.0"))',
          ' (resolution um 10)', ' (unit um)', ' (structure',
          '  (layer F.Cu (type signal) (property (index 0)))', '  (layer In2.Cu (type signal) (property (index 1)))', '  (layer B.Cu (type signal) (property (index 2)))',
          f'  (boundary (path pcb 0 {outline_in_um()}))',
          '  (keepout RF_F (rect F.Cu 118000 -108200 126400 -89800))',
          '  (keepout RF_IN (rect In2.Cu 118000 -108200 126400 -89800))',
          '  (keepout RF_B (rect B.Cu 118000 -108200 126400 -89800))',
          '  (via VIA600_300)', '  (rule (width 180) (clearance 150))', ' )', ' (placement']
    images=[]
    unique_pads={}
    netports=defaultdict(list)
    for p in parts:
        rows.append(f'  (component IMG_{p.ref} (place {p.ref} {round(p.xy[0]*1000)} {round(-p.xy[1]*1000)} front 0))')
        img=[f'  (image IMG_{p.ref}']
        seen=set()
        for i, pad in enumerate(footprints[p.fp][2]):
            if pad.kind=='np_thru_hole':
                x,y=rot(pad.x,pad.y,p.rot)
                diameter=round(max(pad.w,pad.h)*1000)+140
                for layer in ('F.Cu','In2.Cu','B.Cu'):
                    img.append(f'   (keepout HOLE_{i}_{layer} (circle {layer} {diameter} {round(x*1000)} {round(-y*1000)}))')
                continue
            if not pad.num: continue
            w,h=pad_size(pad,p.rot)
            x,y=rot(pad.x,pad.y,p.rot)
            coords=round(x*1e3),round(-y*1e3)
            stack=(round(w*1e3),round(h*1e3),pad.shape,pad.kind!='smd',getattr(pad,'back',False))
            n=p.pins.get(pad.num,(None,None))[1]
            if (stack,coords,n) in seen: continue
            seen.add((stack,coords,n))
            pn=f'P{i+1}'
            stackid=unique_pads.setdefault(stack,'PS'+str(len(unique_pads)+1))
            img.append(f'   (pin {stackid} {pn} {coords[0]} {coords[1]})')
            if n: netports[n].append(p.ref+'-'+pn)
        images.extend(img+['  )'])
    rows.extend([' )',' (library',*images])
    for (w,h,shape,through,back),name in unique_pads.items():
        layers=['F.Cu','In2.Cu','B.Cu'] if through else ['B.Cu' if back else 'F.Cu']
        rows.append(f'  (padstack {name}')
        for layer in layers:
            val=f'(circle {layer} {w})' if shape=='circle' and w==h else f'(rect {layer} {-w/2:.1f} {-h/2:.1f} {w/2:.1f} {h/2:.1f})'
            rows.append(f'   (shape {val})')
        rows.append('   (attach off))')
    rows.extend(['  (padstack VIA600_300 (shape (circle F.Cu 600)) (shape (circle In2.Cu 600)) (shape (circle B.Cu 600)) (attach off))',' )', ' (network'])
    for n,ports in netports.items(): rows.append(f'  (net {qs(n)} (pins {" ".join(ports)}))')
    power={'VBAT','VBUS','VSYS','+3V2','SW_L1','SW_L2','SPK_N','SPK_P','GND','HOST_5V','BASE_5V','RAW_5V','FUSED_5V','DOCK_5V'}
    default=set(netports)-power
    for class_name,class_members,width in [('default',default,180),('Supply',power & netports.keys(),280)]:
        rows.append(f'  (class {class_name} {" ".join(qs(n) for n in sorted(class_members))} (circuit (use_via VIA600_300)) (rule (width {width}) (clearance 150)))')
    seed = '(wire (path F.Cu 180 97750 -84850 97750 -87300) (net "LCD_TE") (type fix))'
    return '\n'.join(rows+[' )',' (wiring',seed,' )',' )',''])


def parse_ses(path):
    session=loads(path.read_text())
    routes=sub(session,'routes')
    resolution=sub(routes,'resolution')
    units={'um':1000,'mm':1,'mil':1/0.0254,'inch':1/25.4}
    multiplier=units[str(resolution[1])]*float(resolution[2]); track_list=[]; via_list=[]
    network=sub(routes,'network_out')
    for rec in network[1:]:
        if not isinstance(rec,list) or not rec or str(rec[0])!='net': continue
        name=str(rec[1])
        assert name in nets, name
        for element in rec[2:]:
            if not isinstance(element,list) or not element: continue
            kind=str(element[0])
            if kind=='wire':
                path_=sub(element,'path'); layer=str(path_[1]); width=float(path_[2])/multiplier
                coords=list(zip(path_[3::2],path_[4::2])); coords=[(float(x)/multiplier,-float(y)/multiplier) for x,y in coords]
                for (x1,y1),(x2,y2) in zip(coords,coords[1:]): track_list.append((name,layer,width,x1,y1,x2,y2))
            if kind=='via':
                via_list.append((name,float(element[2])/multiplier,-float(element[3])/multiplier,viaw,vdrill))
    # Freerouting exports changed routes; carry over the fixed TE lead from this design.
    if not any(row[0]=="LCD_TE" for row in track_list):
        track_list.append(("LCD_TE", "F.Cu", 0.18, 97.75, 84.85, 97.75, 87.30))
    return track_list,via_list



if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--session", type=Path)
    options = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    tracks, vias = parse_ses(options.session) if options.session else ([], [])
    emit_sources(tracks, vias)
    (OUT / (PROJECT + ".dsn")).write_text(dsn_file())
    print(f"{len(parts)} footprints, {len(nets)} nets, {len(tracks)} tracks, {len(vias)} vias")
