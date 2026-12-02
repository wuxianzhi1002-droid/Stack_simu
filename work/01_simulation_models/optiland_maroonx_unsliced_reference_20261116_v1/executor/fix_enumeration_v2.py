from pathlib import Path
p=Path('work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/executor/stage_a_scan_v2.py')
s=p.read_text(encoding='utf-8')
start=s.index('def parasitic_orders(');end=s.index('\ndef prism_map',start)
s=s[:start]+'''def parasitic_orders(g,alpha_deg):
 # Union of integer q with some propagating wavelength in 200-600nm; include q=0.
 d=1/g;sa=math.sin(math.radians(alpha_deg));qmin=math.floor(g*200e-6*(sa-1))-1;qmax=math.ceil(g*200e-6*(sa+1))+1;out=[]
 for q in range(qmin,qmax+1):
  vals=[]
  for lam in (200.,600.):
   sb=q*lam*1e-6/d-sa
   if abs(sb)<=1:vals.append(lam)
  # For linear q(lambda), propagation interval can be solved from endpoint inequalities.
  lo=max(200.,d*(sa-1)*1e6/q) if q>0 else 200.
  hi=min(600.,d*(sa+1)*1e6/q) if q>0 else 600.
  if q<0:
   lo=max(200.,d*(sa+1)*1e6/q);hi=min(600.,d*(sa-1)*1e6/q)
  if q==0:lo,hi=200.,600.
  if hi>lo:out.append({'q':q,'lambda_min_nm':lo,'lambda_max_nm':hi})
 return out
''' + s[end:]
s=s.replace('range(-3,4)','range(-20,21)').replace("'scope':'transmission grating geometry; no efficiency/order sorting'","'classification':'bare_transmission_reference; not a two-glass-face grism and not VPH; efficiency/order sorting unmodeled'")
# FSR science is included in full propagating set by construction; fix relay and compression relations.
s=s.replace('NAout=na_f(Fin)/pc; M=NAACC/NAout;core=CORE*M;pitchi=pitch*M;a=math.radians(blaze)','NAout=na_f(Fin); M=NAACC/NAout;core=CORE*M;pitchi=pitch*M;a=math.radians(blaze)')
s=s.replace('pcNA=min(.999,pc*NAout);Dcompressed=beam/pc;Fcam=Fcamno*Dcompressed','pcNA=min(.999,pc*NAout);Dcompressed=beam/pc;Fcam=Fcamno*Dcompressed')
s=s.replace("'science_orders_key':f'{g}_{blaze}','propagating_orders_key':f'{g}_{blaze}_{blaze}'","'science_orders_key':f'{g}_{blaze}','propagating_orders_key':f'{g}_{blaze}'")
p.write_text(s,encoding='utf-8')
