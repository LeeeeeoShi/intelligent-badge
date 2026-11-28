"""Generate the Rev B dock fit models. Install numpy and manifold3d to regenerate."""
from collections import Counter
from pathlib import Path
import struct
import sys

from manifold3d import Manifold as Solid
import numpy as np

DEST = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent
DEST.mkdir(parents=True, exist_ok=True)

WIDTH, DEPTH = 76, 86
BOARD_TOP = 8.4
WORKING_HEIGHT = 6.3
BADGE_BACK_THICKNESS = 1.3
SEAT = BOARD_TOP + WORKING_HEIGHT - BADGE_BACK_THICKNESS
BADGE_CENTER = (38, 33.5)
CONTACT_ROW = (38, 54)
POGO_SPACING = 3.0
MAGNETS = [(19,39),(56,46)]
MOUNTING = [(7,38),(67,38),(7,78),(67,78)]

def box(x,y,z,width,depth,height):
    return Solid.cube((width,depth,height)).translate((x,y,z))

def cyl(x,y,z,dia,height,segments=72):
    return Solid.cylinder(height,dia/2,circular_segments=segments).translate((x,y,z))

def round_box(x,y,z,width,depth,height,radius):
    posts=[cyl(a,b,z,radius*2,height,48) for a in (x+radius,x+width-radius)
           for b in (y+radius,y+depth-radius)]
    return Solid.batch_hull(posts)

def wall(z,height,thickness):
    return (round_box(0,0,z,WIDTH,DEPTH,height,5) -
            round_box(thickness,thickness,z-.01,WIDTH-2*thickness,DEPTH-2*thickness,height+.02,5-thickness))

def contacts(z,diameter,height):
    return [cyl(CONTACT_ROW[0]+(n-2.5)*POGO_SPACING,CONTACT_ROW[1],z,diameter,height,48) for n in range(6)]

def subtract(obj, cutters):
    for item in cutters:
        obj = obj-item
    return obj

floor = round_box(0,0,0,WIDTH,DEPTH,2.0,5)
for px,py in MOUNTING:
    floor += cyl(px,py,1.8,6.5,BOARD_TOP-1-1.8)
    floor -= cyl(px,py,3.35,2.05,6,40)
for px,py in ((7,8),(69,8),(7,81),(69,81)):
    floor += cyl(px,py,1.8,5.2,7.25)
    floor -= cyl(px,py,3.5,1.9,7,40)

diffuser = wall(2,7,2.0)
diffuser -= box(28,80,8,16,10,5)
diffuser -= box(8,81,7,8,8,5)

cradle = wall(9,SEAT-9,2.0) + round_box(0,0,SEAT-1.85,WIDTH,DEPTH,1.85,5)
cradle += cyl(*BADGE_CENTER,SEAT-.2,62.5,3.7)
cradle -= cyl(*BADGE_CENTER,SEAT,58.65,5)
# The recess has a single positive-Y key slot matching the badge cover tab.
cradle -= box(35.65,61.2,SEAT,4.7,3.55,5.0)
# Finger access on both sides of the round recess.
cradle -= box(3,28,SEAT-.1,7.7,10,5)
cradle -= box(65.3,28,SEAT-.1,7.7,10,5)
for px,py in MAGNETS:
    cradle += cyl(px,py,SEAT-4.0,10.6,2.5)
    cradle -= cyl(px,py,SEAT-4.05,8.30,3.60)
cradle = subtract(cradle,contacts(11,2.75,5.4))
# Raised rear bay for the upright bulk capacitor.
cradle += round_box(53.8,66.3,SEAT-.4,17,13.6,10,2.0)
cradle -= round_box(55.2,67.6,SEAT-3.0,14.2,11,11.4,1.25)
cradle -= box(28,80,8,16,10,5.0)
cradle -= box(8,81,7,8,8,5.5)
for px,py in ((7,8),(69,8),(7,81),(69,81)):
    cradle += cyl(px,py,8.8,5.2,SEAT-8.8)
    cradle -= cyl(px,py,8.5,2.3,9,40)

back = cyl(*BADGE_CENTER,0,58.0,BADGE_BACK_THICKNESS)
back += box(35.95,61.5,0,4.1,2.75,BADGE_BACK_THICKNESS)
back = subtract(back,contacts(-.1,2.75,2.0))
for px,py in MAGNETS:
    back -= cyl(px,py,.38,8.3,1.2)
back -= cyl(57.3,38.7,-.2,1.35,1.9,42)

parts={'01-dock-floor':floor,'02-light-diffuser':diffuser,'03-dock-cradle':cradle,'04-badge-rear-fit':back}
for name, solid in parts.items():
    assert not solid.is_empty() and str(solid.status()).endswith('NoError')
    x0,y0,z0,x1,y1,z1=solid.bounding_box()
    mesh=solid.translate((0,0,-z0)).to_mesh()
    vertices=np.asarray(mesh.vert_properties)[:,:3]
    faces=np.asarray(mesh.tri_verts)
    edges=Counter(tuple(sorted((a,b))) for f in faces for a,b in zip(f,np.roll(f,-1)))
    assert set(edges.values())=={2},(name,Counter(edges.values()))
    target=DEST/(name+'.stl')
    with target.open('wb') as out:
        out.write(name.encode('ascii').ljust(80,b' '))
        out.write(struct.pack('<I',len(faces)))
        for f in faces:
            tri=vertices[f]
            normal=np.cross(tri[1]-tri[0],tri[2]-tri[0])
            normal=normal/np.linalg.norm(normal)
            out.write(struct.pack('<12fH',*normal,*tri.ravel(),0))
    assert target.stat().st_size==84+50*len(faces)
    print(name, len(faces),'faces',round(solid.volume(),2),'mm3',
          tuple(round(v,2) for v in (x1-x0,y1-y0,z1-z0)), 'mm')
