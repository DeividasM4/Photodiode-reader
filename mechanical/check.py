import cadquery as c, trimesh as tr, sys
from build import posts
from pathlib import Path
load=lambda f:c.importers.importStep(str(f)).val()
pcb=load(sys.argv[1]).translate((-40.75,40,8))
a,b=[load(n+'.step') for n in ('base','lid')]
assy=c.Assembly(name='Reader')
for obj,name,color in [(a,'Base','gray25'),(b,'Cover','lightblue'),(pcb,'Board','seagreen')]:
    print(name,len(obj.Solids()),obj.isValid(),flush=True)
    assy.add(obj,name=name,color=c.Color(color))
assy.save('assembly.step')
def test(label,o,p):
    v=o.intersect(p).Volume()
    print(label,v,flush=True)
    assert abs(v)<.0001
for n in ['lid','base']:
    m=tr.load(n+'.stl')
    assert m.is_volume and len(m.split())==1
    print(n,m.bounds,m.volume)
test('Shell overlap',a,b)
test('Board to base',a,pcb)
test('Board to cover',b,pcb)
def box(x,y,z,l,w,h):
    return c.Solid.makeBox(l,w,h,(x-l/2,y-w/2,z))
cyl=lambda x,y,z,d,h:c.Solid.makeCylinder(d/2,h,(x,y,z))
for i,(x,y) in enumerate(posts):
    test('Bore '+str(i),cyl(x,y,0,3.3,9),a)
    nut=c.Workplane('XY').workplane(offset=5.25).center(x,y).polygon(6,5.55*2/3**.5).extrude(2.6).val()
    test('Nut '+str(i),nut,a)
    test('Bolt '+str(i),cyl(x,y,3.55,3,6).fuse(cyl(x,y,9.55,6,3)),pcb)
for g in [box(23.25,2,9.6,20,19,5),box(15.75,44,7.25,15,17,8),box(24.25,18.75,18.1,4,7,10),
          *[cyl(x,-12.75,11.5,2,14) for x in (18.25,24.25)],
          *[cyl(-26.65,y,14.2,18,16) for y in (25.75,.75,-24.25)]]:
    test('Clearance base',a,g)
    test('Clearance lid',b,g)
