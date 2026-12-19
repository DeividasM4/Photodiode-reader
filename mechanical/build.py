"""Run with Python 3 and uv. Coordinates in mm, board centre XY, USB at +Y."""
import math, json, subprocess, sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

posts = [(-19.4,13.75),(-19.4,-11.25),(27.5,29),(27.5,-21)]
nut_flats = 5.85
collar = 20.4
snap = 1.2
sides = (-1,1)
a = []
def cmd(command, **params):
    a.append(dict(command=command,params=params))
def box(name,x,y,z,l,w,h,op='cut'):
    cmd('solid.box',name=name,corner=[x,y,z],length=l,width=w,height=h,operation=op)
def cyl(name,x,y,z,d,h,op='cut'):
    cmd('solid.cylinder',name=name,base=[x,y,z],diameter=d,height=h,operation=op)
def fil(name,r,*edges):
    cmd('solid.fillet',name=name,radius=r,edges=edges)
def poly(name,plane,offset,pts,h,op):
    cmd('sketch.create',plane=plane,offset=offset,name=name+' profile')
    cmd('sketch.line',points=pts,closed=True)
    cmd('sketch.finish')
    cmd('solid.extrude',name=name,distance=h,operation=op)
def shell(r,z,h,inner,opening,depth):
    box('Blank',-r,-r,z,2*r,2*r,h,'new')
    fil('Corners',r-34,*[[s*r,t*r,z+h/2] for s in sides for t in sides])
    box('Cavity',-inner,-inner,opening,2*inner,2*inner,depth)
    fil('Inside corners',inner-34,*[[s*inner,t*inner,10] for s in sides for t in sides])
def base():
    shell(38.4,0,14,36,3,12)
    box('USB saddle',7.25,34,6,17,8,10)
    for s in sides:
        for t in sides:
            n='Foot %d %d'%(s,t)
            box(n,37 if s>0 else -58,t*25-8,0,21,16,4,'join')
            fil(n+' corners',7.5,*[[s*58,t*25+i*8,2] for i in sides])
            cyl(n+' M6',s*50,t*25,-1,6.9,6)
        n='Spring '+str(s)
        box(n+' relief',34 if s>0 else -36.4,-15,-1,2.4,31,17)
        box(n+' end',33 if s>0 else -40,14.6,-1,7,1.4,17)
        fil(n+' root',0.95,[s*36.4,-15,1.5])
        poly(n+' catch','XZ',5,[[s*x,-z] for x,z in
             [(38,6.2),(39.1,6.2),(38.4+snap,6.8),(38.4+snap,11.4),
              (38.4,13.2),(38,13.2)]],8.8,'join')
    for i,(x,y) in enumerate(posts,1):
        n='Post '+str(i)
        cyl(n,x,y,2.5,9.2,5.5,'join')
        poly(n+' nut','XY',5.2,[[coord+nut_flats/math.sqrt(3)*f(j*math.pi/3)
             for coord,f in zip((x,y),(math.cos,math.sin))] for j in range(6)],4,'cut')
        cyl(n+' M3',x,y,-1,3.5,7)
def lid():
    shell(41,4,18,38.8,3,16.6)
    fil('Top rim',1.4,[41,0,22])
    box('USB plug',7.25,37,3,17,6,13)
    for s in sides:
        box('Release '+str(s),37 if s>0 else -43,2.5,5.8,6,13.4,7.9)
        cmd('solid.chamfer',name='Thumb bevel '+str(s),distance=1.05,
            edges=[[41*s,9,5.8],[41*s,9,13.7],[41*s,2.5,9],[41*s,15.9,9]])
    for i,y in enumerate([25.75,.75,-24.25],1):
        cyl('BNC '+str(i),-26.65,y,18,collar,6)
    box('Marker',21.5,14.25,18,5.5,9,6)
    for x,n in [(18.25,'Boot'),(24.25,'Reset')]:
        cyl(n,x,-12.75,18,4,6)
def run(item):
    name,data=item
    p=Path(name+'.json')
    p.write_text(json.dumps(data,indent=2))
    with open(name+'.log','w') as log:
        # Keep STEP in assembly coordinates and flip the lid STL for printing.
        subprocess.run(['uvx','solidcraft==0.68.0','run',str(p),'--save',name+'.sc',
                        '--out',name+'.step','--out',name+'.stl'],stdout=log,stderr=log,check=True)
    if name=='lid':
        import trimesh
        m=trimesh.load('lid.stl')
        m.apply_transform(trimesh.transformations.rotation_matrix(math.pi,[1,0,0]))
        m.apply_translation([0,0,22])
        m.export('lid.stl')
if __name__=='__main__':
    jobs={}
    for fn in (lid,base):
        if len(sys.argv)>1 and fn.__name__ not in sys.argv: continue
        a=[]
        fn()
        jobs[fn.__name__]=a
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(run,jobs.items()))
