# Route A sources

- `work/01_simulation_models/optiland_three_routes_20261114_v1/dispatch/COMMON_CONTRACT_v1.md` and `dispatch/ROUTE_A_v1.md`: frozen gates and Route A scope.
- `work/01_simulation_models/optiland_three_routes_20261114_v1/route_A/executor/results/routeA_native_postprocess_v2.json`: actual raw/checkpoint SHA audit, full-NA power ledger source, sampled CCD receipt, A2 point-spacing and possible q interval.
- `work/01_simulation_models/optiland_three_routes_20261114_v1/review/route_A_adjacent_order_alias_audit_v2.json`: independent adjacent-order same-pixel witness for d25 q=+1.
- `work/01_simulation_models/optiland_three_routes_20261114_v1/review/route_A_cross_branch_alias_audit_v1.json`: independent q0/q1 and q2/q1 positive geometric overlap witnesses.
- `work/01_simulation_models/optiland_three_routes_20261114_v1/review/route_A_d50_adjacent_order_alias_audit_v1.json`: d50 q=+1 adjacent-order witness.
- Native model/code/raws/checkpoints/logs and reproduced artifacts: `work/01_simulation_models/optiland_three_routes_20261114_v1/route_A/executor/`.
- Vendor context for any future efficiency estimate: Corning CaF2 Code 9575 datasheet, https://www.corning.com/media/worldwide/csm/documents/DE05B274-7588-4CB0-83AB-99CE391DDE31.pdf ; Plymouth Grating Laboratory diffraction-efficiency note, https://www.plymouthgrating.com/guidance/technical-notes/fundamentals/diffraction-efficiency/ . These sources do not specify the actual candidate coating, CaF2 grade/path, groove profile or detector QE, so no absolute throughput is inferred.
