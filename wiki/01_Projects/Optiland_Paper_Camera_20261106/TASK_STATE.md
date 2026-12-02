# TASK_STATE

Task: TASK_OPTILAND_PAPER_CAMERA_20261106_01.
Source human turn01a1af07-5e09-76a1-a1cc-6229a7db27b6; message01a1af07-5e4a-7291-adac-3bbdd2319136.
Target local/01a1a760-57c7-7fd3-9af7-a5c64904f62b: scientific execution turn01a1af14-bd1e-77a1-a858-674b43245463; final archival turn01a1af39-be52-7a51-bcd2-9b62e167d8fc completed without error, thread idle at final snapshot revision191. Current phase: completed for the requested camera/order-separation stage.

## Goal and selected design
Design an actual camera after the accepted prism, have the existing target simulate, independently audit focal separation. HANDOFF.md contains full coordinates. Native conic R=-597.9513383087916mm,k=-1,parent f298.975669mm,offset35mm,D68mm,prism-to-camera350mm. One fixed2048-square13.5um detector;20x30um slit and30x50um comparison;ideal fcol300mm input boundary.

## Completed
- Independent actual conic design screening saved in CAMERA_SCREENING.md/v2.md; target implemented actual native sequential intersections/reflection and fixed CCD.
- Corrected initial target source-field double rotation, matrix normalization, and physical obstruction interval; old coarse outputs not accepted as final evidence.
- Independent reconstruction from1496cases x125rays x6faces =187000native rays saved in INDEPENDENT_CAMERA_REVIEW_v1.md with executable code/output. Raw NPZ SHA256 c3f931aa3ddb6718e578dea93e11ec270f574e1b66d93539c2f0cb0df92368fb. Source-field rotation exact once; all intersections/refractions/reflection/detector reconstruction agree to4.24e-13mm or better; all rays finite/positive and no sampled physical obstructions.
- Local adjacent-wavelength swept polygon union avoids filling the hollow space of curved bands. All87 represented adjacent supports disjoint by exact convex SAT.17nodes x25pupil worst44/45 gap32.174219um; pixel-square-expanded gap18.553199um.9nodes gives31.886503um /18.330792um. These are sampled piecewise geometric evidence, not formal continuous optical proof.
- Native weighted profiles on44/45: primary20x30um already shows geometric+slit+pixel width~0.06685nm at588.388647nm; original0.04nm target not passed. No wave PSF in this model.

## Final completed work and conclusions
- Target finished local44/45 pupil25/73/145 refinement and oldslit comparison. Native145pupil gap31.939846um; pixel-square-expanded18.272694um. Old30x50slit pixel-expanded−3.226285um cannot guarantee pixel isolation.
- Root independent108160ray profile reconstruction/pixel weighting agrees to6.17e-13mm and exactly reproduces pixel energies; single primary44order588.388647nm width0.067087393nm, so0.04nm not accepted.
- Root analytic44/45wavelength17/33/65refinement at145pupil remains positive and is explicitly not additional native output.
- Corrected export variable bug was actually rerun successfully. Six source files/six frozen inputs/45manifest outputs hashes checked; final manifestSHA256 b4f9262d0e29747eb63318edea48f25292dd9492ffaff418e176ef817427e9e7 remains unchanged after target completion.
- Actual final Chinese PNGs visually checked; HTML offline static checks passed, browser runtime not tested. Final root report REVIEW_REPORT.md; actual code/output audits INDEPENDENT_CAMERA_REVIEW_v1.md, INDEPENDENT_PROFILE_REVIEW_v1.md, INDEPENDENT_WAVELENGTH_REFINEMENT_v1.md, FINAL_ARTIFACT_AUDIT_v2.md.
- Target wiki TASK_STATE.md/sources.md/log.md all exist. Model code and reproduction live in the target camera directory. Root only wrote Markdown in this review directory. No upstream/model environment changes by root.
- No remaining work within this stage. Original0.04nm whole-instrument design, diffraction and physical crosstalk are unresolved future stages; do not auto-start them.

## Validation boundary
L1 native execution/control and raw-data integrity verified. L2 independent geometry and represented local-support separation verified with explicit sampling limits. L3 whole instrument /0.04nm resolution /diffractive crosstalk unqualified. Do not report geometric disjointness as zero physical crosstalk.
