from pathlib import Path
import json
b=Path('work/01_simulation_models/optiland_three_routes_20261114_v1');w=Path('wiki/01_Projects/Optiland_Three_Routes_Review_20261114');d=json.loads((b/'review/completion_requirements_v2.json').read_text(encoding='utf-8'))
u={
'A_ROUTE':'INCOMPLETE: density25 q0/+1/+2 and density50 q+1 each1496 native conditions exist; SHA checked, bounded75/100 pilots underway. Full layouts/figures/final A1–A7 delivery missing.',
'A_ORDERS':'INCOMPLETE: current density25 q0/q2->q1 same-pixel positive geometry witnesses proven in route_A_cross_branch_alias_audit_v1.json; 22 harmonic pairs not sufficient; actual efficiencies/order-sorting full-band prescription pending.',
'B_ROUTE':'INCOMPLETE: simultaneous3-channel1628 native conditions complete; all SHA and v2 overlay samples verified. Current wide physical-blocker layout gives zero CCD all channels; improved finite layout search active. Final complete model/images/table pending.',
'C_ROUTE':'INCOMPLETE: actual intact-fiber reformatter port/routing geometry established; corrected pilot3 conditions exists; full88-order trace not delivered.',
'C_GEOM':'PARTIAL: 0.45mm ports,132x10x10mm routing candidate, minimum cladding-gap geometric lower48.869um and bend radius lower1800.834mm verified. Required order spacing/CCD budget still pending; UV/FRD not modeled.',
'A1':'INCOMPLETE gate reporting: current A25 and A50 FAIL witnessed at1.90496um and8.53197um same CCD pixels across orders44/45 and fibers; other route full results/worst-envelope comparisons missing.',
'A3':'INCOMPLETE: B current wide layout FAIL all CCD zero after overlays; C corrected pilot UV F4/F5 CCDzero. A all nodes receive positive weights but continuous coverage not proven; required FSR/stitch/holdout tables pending.',
'A4':'INCOMPLETE: no full-field PSF/detector/convergence-backed0.04nm qualification. Near-Littrow full-core size/acceptance analytical bottleneck exists, limited screening only.',
'REVIEW':'PARTIAL: independent common baseline archive/population audits, A25/50 input hashes + finite ray invariants, A multiorder pixel witnesses, B v2 all inputs +3 overlay matrix checks, C corrected-port transform and routing bounds. Final route deliveries/figures/metrics not yet available.',
'FAIL_RELAX':'PARTIAL: near-Littrow source/40% acceptance/150mm screening saved (f~1254mm/projected grating~507mm for unsliced600nm0.04nm in that restricted model). Not universal design lower bound; actual route sensitivities/full synthesis pending.'}
for r in d['requirements']:
 if r['id'] in u:r['current_evidence_status']=u[r['id']]
d['objective_complete']=False;d['client_date']='2026-11-16';d['latest_current_registry']='dispatch/thread_registry_v6.json';d['independent_resume_review']='wiki/01_Projects/Optiland_Three_Routes_Review_20261114/RECOVERY_REVIEW_20261116_v1.md';(b/'review/completion_requirements_v3.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
md='# 完整目标核验 v2 — 2026-11-16\n\n全部原始25要求保持，不将已有部分工作定义为完成。合法负结果须有对应实际追迹、指标与交付；缺失交付仍未完成。\n\n| ID | 要求 | 当前证据与缺口 |\n|---|---|---|\n'
for r in d['requirements']:md+='|'+r['id']+'|'+r['requirement']+'|'+r['current_evidence_status'].replace('|','/')+'|\n'
(w/'COMPLETION_AUDIT_v2.md').write_text(md,encoding='utf-8');print('25 requirements retained; objective incomplete; completion audit v2 saved')
