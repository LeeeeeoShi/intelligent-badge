"""Attach placement studies to a KiCad GLB. No source model data leaves this directory."""
from production import *
import numpy as np,struct
def generate(path,split):
 data=P('c.glb').read_bytes()
 size=struct.unpack_from('<I',data,12)[0]
 j=json.loads(data[20:20+size])
 b=bytearray(data[28+size:]);assert len(b)==j['buffers'][0]['byteLength']
 def append(key,item):
  L=j.setdefault(key,[]);L.append(item);return len(L)-1
 def buf(arr):
  v=arr.astype('<f4').tobytes()
  idx=append('bufferViews',dict(buffer=0,byteOffset=len(b),byteLength=len(v),target=34962))
  b.extend(v)
  return append('accessors',dict(bufferView=idx,componentType=5126,count=len(arr),type='VEC3',min=arr.min(0).tolist(),max=arr.max(0).tolist()))
 for part in rows('结构/层表.csv'):
  k=part['部件']
  if k.startswith(('J2','SPACER')):continue
  raw=(P('结构/STL')/(k+'.stl')).read_bytes()
  n=struct.unpack_from('<I',raw,80)[0]
  assert len(raw)==84+n*50
  p=np.ndarray((n,4,3),dtype='<f4',buffer=raw,offset=84,strides=(50,12,4)).copy()
  p=p[:,:,[0,2,1]];p[:,:,2]*=-1
  color='303a45';dx=dy=dz=0
  if k=='SCREEN':color='254660';dz=30
  elif k=='BATT_MAX':color='b6bec6';dz=18
  elif k=='TRAY':color='b09972';dz=11
  elif k=='SEAT':color='55606b';dz=22
  elif k in ('WHEEL','DRIVE_HEX'):color='eb7833';dz=7
  elif k=='KEY':color='eb7833';dx=7
  elif k.startswith('RIM_FRONT')or k=='STEP':color='d2d6d7';dz=18
  elif k.startswith('HATCH'):color='597282';dz=-30
  elif k in ('REAR_LEDGE','REAR_COVER','RIM_REAR','BOSS_H1','BOSS_H2','MIC_SEAL'):color='949faa';dz=-20
  else:color='9ca8b6'
  if not split:dx=dy=dz=0
  col=[(int(color[i:i+2],16)/255)**2.2 for i in (0,2,4)]
  mat=append('materials',dict(name=k,pbrMetallicRoughness=dict(baseColorFactor=col+[1],metallicFactor=.12,roughnessFactor=.46),doubleSided=True))
  vertices=(p[:,1:,:].reshape(-1,3)+[dx,1.0132+dz,dy])/1000
  normals=p[:,0,:].repeat(3,axis=0)
  assert np.isfinite(vertices).all() and np.isfinite(normals).all()
  mi=append('meshes',dict(name=k,primitives=[dict(attributes={'POSITION':buf(vertices),'NORMAL':buf(normals)},mode=4,material=mat)]))
  j['scenes'][0]['nodes'].append(append('nodes',dict(name=k,mesh=mi)))
 j['buffers'][0]['byteLength']=len(b)
 a=json.dumps(j,separators=(',',':')).encode();a+=b' '*(-len(a)%4)
 data=struct.pack('<4s4I',b'glTF',2,len(a)+len(b)+28,len(a),0x4e4f534a)+a+struct.pack('<I4s',len(b),b'BIN\x00')+b
 P(path).write_bytes(data)
 print(path,len(data),len(j['scenes'][0]['nodes']))
generate('结构/R42E-assembly.glb',False)
generate('结构/R42E-exploded.glb',True)
