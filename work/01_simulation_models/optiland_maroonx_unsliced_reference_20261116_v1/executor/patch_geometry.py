from pathlib import Path
p=Path('work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/executor/geometry_models_v1.py')
s=p.read_text(encoding='utf-8')
s=s.replace("for q in range(-int(g*600e-6+4),int(g*600e-6+5)):","qmin=math.floor(g*200e-6*(math.sin(math.radians(alpha))-1))-1\n qmax=math.ceil(g*200e-6*(math.sin(math.radians(alpha))+1))+1\n for q in range(qmin,qmax+1):")
s=s.replace("vals=[]\n  for L in band:\n   sb=q*L*1e-6/d-sa\n   vals.append(abs(sb)<=1)\n  if any(vals):out.append({'q':q,'propagates_somewhere_200_600':True})", "valid=[]\n  for L in band:\n   sb=q*L*1e-6/d-sa\n   if abs(sb)<=1:valid.append(float(L))\n  if valid:out.append({'q':q,'lambda_sample_min_nm':min(valid),'lambda_sample_max_nm':max(valid)})")
p.write_text(s,encoding='utf-8')
