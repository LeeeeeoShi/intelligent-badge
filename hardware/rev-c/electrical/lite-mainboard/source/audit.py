"""Check imported PCB geometry and per-net connectivity before native DRC."""
from collections import defaultdict
from dataclasses import dataclass
import json
from pathlib import Path
import sys

from kiutils.board import Board
from kiutils.schematic import Schematic
from shapely.affinity import rotate
from shapely.geometry import LineString, Point, Polygon, box

from generate import OUT, PROJECT, board_nets, footprints, nets, outline, parse_ses, parts, xy_abs

board=Polygon(outline)

def pgeom(part,p):
    x,y=xy_abs(part,p)
    if p.shape=='circle': return Point(x,y).buffer(p.w/2)
    return rotate(box(x-p.w/2,y-p.h/2,x+p.w/2,y+p.h/2),-p.angle-part.rot,origin=(x,y))

actual=[]
for c in parts:
    for pad in footprints[c.fp][2]:
        name=c.pins.get(pad.num,('',None))[1]
        if pad.kind=='np_thru_hole': continue
        actual.append((c.ref,pad,pad.num,name,pgeom(c,pad)))


from generate import OUT, PROJECT, nets, emit_sources

ROUTABLE=['F.Cu','In1.Cu','In2.Cu','B.Cu']

@dataclass
class Copper:
    net: str
    shape: object
    layers: tuple
    label: str
    connection: bool = False


def audit(tracks,vias):
    source=OUT/(PROJECT+'.kicad_pcb')
    pcb=Board.from_file(str(source))
    sch=Schematic.from_file(str(OUT/(PROJECT+'.kicad_sch')))
    assert len(pcb.footprints)==len(parts)
    assert len(sch.schematicSymbols)==sum(bool(p.pins) for p in parts)
    assert len(pcb.nets)-1 == len(board_nets)
    copper=[]
    for ref,pad,number,n,shape in actual:
        on=tuple(ROUTABLE if pad.drill else ['B.Cu' if getattr(pad,'back',False) else 'F.Cu'])
        copper.append(Copper(n,shape,on,ref+'.'+number, bool(n)))
    for i,(name,layer,w,x1,y1,x2,y2) in enumerate(tracks):
        if (x1,y1)!=(x2,y2):
            shape=LineString([(x1,y1),(x2,y2)]).buffer(w/2)
            copper.append(Copper(name,shape,(layer,),f'trace{i}'))
    for i,(name,x,y,w,d) in enumerate(vias):
        copper.append(Copper(name,Point(x,y).buffer(w/2),tuple(ROUTABLE),f'via{i}'))
    index_by_net=defaultdict(list)
    for i,c in enumerate(copper):
        if c.net: index_by_net[c.net].append(i)
    inter_net=[]
    for i,a in enumerate(copper):
        for b in copper[i+1:]:
            if a.net == b.net or not set(a.layers).intersection(b.layers): continue
            bx=a.shape.bounds; by=b.shape.bounds
            if bx[0]-.15>by[2] or by[0]-.15>bx[2] or bx[1]-.15>by[3] or by[1]-.15>bx[3]: continue
            d=a.shape.distance(b.shape)
            if d < .147:
                inter_net.append((a.label,b.label,a.net,b.net,round(d,4)))
    edge=[c.label for c in copper if board.boundary.distance(c.shape)<.245 or not board.covers(c.shape)]
    hole_issues=[]
    for component in parts:
        for pad in footprints[component.fp][2]:
            if pad.kind!='np_thru_hole': continue
            hole=pgeom(component,pad)
            hole_issues.extend((component.ref,c.label) for c in copper if c.shape.distance(hole)<.145 and not c.label.startswith(component.ref+'.'))
    active=defaultdict(list)
    for name,idxs in index_by_net.items():
        roots={i:i for i in idxs}
        def root(i):
            while roots[i]!=i:
                i=roots[i]
            return i
        for ix,j in enumerate(idxs):
            a=copper[j]
            for k in idxs[ix+1:]:
                b=copper[k]
                if set(a.layers).intersection(b.layers) and a.shape.distance(b.shape) <= .001:
                    roots[root(j)]=root(k)
        clusters=defaultdict(list)
        for j in idxs:
            if copper[j].connection: clusters[root(j)].append(copper[j].label)
        if len(clusters)>1:
            active[name]=sorted([sorted(x) for x in clusters.values()])
    data={'footprints':len(parts),'nets':len(nets),'tracks':len(tracks),'vias':len(vias),
          'clearance_violations':inter_net, 'edge_violations':edge, 'drill_violations':hole_issues, 'unconnected':dict(active),
          'unconnected_groups':sum(len(x)-1 for x in active.values())}
    keepout = box(118.00,89.80,126.40,108.20)
    data["antenna_copper_intersections"] = [c.label for c in copper if c.shape.intersection(keepout).area > .001]
    print(json.dumps(data,indent=2))
    (OUT/'geometry-audit.json').write_text(json.dumps(data,indent=2))
    return data



if __name__ == "__main__":
    audit(*parse_ses(Path(sys.argv[1])))
