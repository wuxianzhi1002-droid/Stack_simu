from pathlib import Path
p=Path('work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/executor/angular_reference_kernel_v3.py')
s=p.read_text(encoding='utf-8')
start=s.index('def cross(d,L,kind):')
end=s.index('\ndef parameters(',start)
new='''def cross(d,L,kind):
 # Geometry vectors are oriented so the chief ray travels forward through both prism faces.
 L=np.asarray(L);n=index(L)
 A,i=(GEOM.get('apex',60.),GEOM.get('incidence',30.)) if kind=='prism' else (GEOM.get('apex',30.),GEOM.get('incidence',15.))
 a=math.radians(A);i=math.radians(i)
 N1=np.array([0,math.sin(i),-math.cos(i)])
 N2=np.array([0,-math.sin(a-i),-math.cos(a-i)])
 inside=refract(d,N1,1/n)
 phase=None
 if kind!='prism':
  tangent=np.array([0,math.cos(a-i),-math.sin(a-i)])
  phase=(GEOM.get('order',-1)*L*1e-6*GEOM.get('density',600.))[...,None]*tangent
 return refract(inside,N2,n,phase)
'''
p.write_text(s[:start]+new+s[end:],encoding='utf-8')