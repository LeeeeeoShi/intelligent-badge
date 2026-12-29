from production import *
import struct,numpy as np
from scipy.spatial.transform import Rotation
def loadmesh(fn,fp):
 b=P(fn).read_bytes()
 L=struct.unpack_from('<I',b,12)[0];doc=json.loads(b[20:20+L]);binary=memoryview(b)[28+L:]
 nodes=doc['nodes'];parts=collections.defaultdict(list)
 def read(i):
  a=doc['accessors'][i];v=doc['bufferViews'][a['bufferView']]
  assert not a.get('sparse')
  dt={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']]
  n={'SCALAR':1,'VEC3':3}[a['type']];w=np.dtype(dt).itemsize
  return np.ndarray((a['count'],n),dtype=dt,buffer=binary,offset=a.get('byteOffset',0)+v.get('byteOffset',0),strides=(v.get('byteStride',n*w),w))
 def visit(i,T,key):
  node=nodes[i];m=np.eye(4)
  if node.get('name')in fp:key=node['name']
  if 'matrix'in node:m=np.array(node['matrix']).reshape(4,4).T
  else:
   m[:3,:3]=Rotation.from_quat(node.get('rotation',[0,0,0,1])).as_matrix()@np.diag(node.get('scale',[1,1,1]));m[:3,3]=node.get('translation',[0,0,0])
  W=T@m
  if 'mesh'in node:
   triangles=[]
   for prim in doc['meshes'][node['mesh']]['primitives']:
    assert prim.get('mode',4)==4
    v=read(prim['attributes']['POSITION'])@W[:3,:3].T+W[:3,3]
    triangles.append((v[read(prim['indices']).reshape(-1,3)][:,:,[0,2,1]])*1000)
   parts[key].append(np.vstack(triangles))
  for j in node.get('children',[]):visit(j,W,key)
 for i in doc['scenes'][0]['nodes']:visit(i,np.eye(4),'PCB')
 return parts
def bounds(t):
 p=t.reshape(-1,3);return np.r_[p.min(0),p.max(0)]
def silhouette(t):return sh.MultiPoint(np.unique(t[:,:,:2].reshape(-1,2),axis=0)).convex_hull
if __name__=='__main__':
 d=get('Pro21_c50');fp=d['fp'];p=loadmesh('board.glb',fp)
 print(len(p),[k for k in fp if not fp[k][-1] and k not in p])
 data={k:np.vstack(t)for k,t in p.items()}
 print('PCB',bounds(data['PCB']))
 save('结构/实模坐标.csv','器件 面 几何组 X1 Y1 Z1 X2 Y2 Z2',[[k,fp[k][0]if k in fp else '-',len(p[k]),*bounds(t)]for k,t in sorted(data.items())])
 for k in ['J2','J5','U1','U29','SD1','J1','J3','SW1','ENC1','U21']:
  print(k,bounds(data[k]).round(4),len(p[k]))
 coll=[]
 for k,z in itertools.combinations(sorted(fp),2):
  if k not in p or z not in p or fp[k][0]!=fp[z][0]:continue
  u,v=bounds(data[k]),bounds(data[z]);gap=np.minimum(u[3:],v[3:])-np.maximum(u[:3],v[:3])
  if min(gap)>.001:coll.append((k,z,gap.round(3).tolist()))
 print(len(coll),coll[:11])
