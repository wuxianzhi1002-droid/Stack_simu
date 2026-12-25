# Material Property References - Lumerical STACK Project

This document tracks the sources and assumptions for the material refractive indices (n, k) used in the simulation.

## 1. HSQ (Hydrogen Silsesquioxane)
- **Model**: Cauchy Approximation ($n = A + B/\lambda^2$)
- **Parameters**: n ~ 1.41, k ~ 0 (Visible range 400-800nm)
- **Reference**: 
  - Dow Corning XR-1541 HSQ technical datasheet.
  - "Refractive index of HSQ thin films", Journal of Vacuum Science & Technology B, 2000s.
- **Notes**: HSQ has very low dispersion in the visible spectrum, hence the initial constant approximation. A small Cauchy B coefficient (~0.003) can be added for higher precision.

## 2. PSS (Polystyrene Sulfonate / PEDOT:PSS)
- **Model**: Constant or Drude-Lorentz (Simplified)
- **Parameters**: n ~ 1.50, k ~ 0.05
- **Reference**: 
  - "Optical properties of PEDOT:PSS conductive polymer films", Thin Solid Films.
  - Typical values used in e-beam lithography conductive top-coat modeling (e.g., E-spacer or AR-PC 5090).
- **Notes**: PSS acts as a conductive discharge layer. Its index is dominated by the polymer matrix (~1.5).

## 3. SOC (Spin-On Carbon)
- **Model**: Cauchy Approximation
- **Parameters**: n = 1.55 + 0.005 / lambda^2 (um)
- **Reference**: 
  - Common industrial standards for hardmask materials (e.g., Brewer Science or Shin-Etsu SOC types).
  - High-carbon content films typically range from 1.5 to 1.8.

## 4. TiO2 (Titanium Dioxide)
- **Model**: Cauchy Approximation
- **Parameters**: n = 2.4 + 0.02 / lambda^2 (um)
- **Reference**: 
  - Siefke et al., "Materials for the visual spectrum: Titanium Dioxide", 2016.
  - Palik, "Handbook of Optical Constants of Solids".

## 5. HfO2 (Hafnium Dioxide)
- **Model**: Cauchy Approximation
- **Parameters**: n = 2.0 + 0.015 / lambda^2 (um)
- **Reference**: 
  - Al-Kuhaili, "Optical properties of hafnium oxide thin films", 2004.
  - Wood et al., "Evaluation of HfO2 as a high-k dielectric material".

## 6. Substrate / Background (Cu, Si3N4, Cr)
- **Source**: Lumerical Built-in Material Database (CRC, Palik, or Johnson & Christy).

## 7. PMMA wavelength-transfer baseline (2026-12-16)

- Verification B uses PMMA/PSS/SOC/TiO₂/Cu for wavelength transfer, with film thicknesses 30/10/40/40 nm and central cavity length 100 µm. The archived HSQ material model and the v1–v5 results remain traceable through [the PMMA experiment](../../04_Experiments/PMMA_Wavelength_Transfer_And_NIR_Feasibility_20261216_v1.md).
- PMMA dispersion is $n^2=1+1.1819\lambda_{\mu\mathrm{m}}^2/(\lambda_{\mu\mathrm{m}}^2-0.011313)$. The calibration interval is 0.437–1.052 µm. The simulation extrapolates on both sides and assigns $k=0$ for channel centers at or above 250 nm, including the narrow quadrature shoulder around 250 nm. Actual PMMA films absorb below 240 nm. Resist formulation, residual solvent and film preparation can alter the absorption tail. [Sultanova, Kasarova and Nikolov (2009)](https://doi.org/10.12693/aphyspola.116.585), [measured PMMA-film UV spectrum](https://www.hajim.rochester.edu/optics/sites/boyd/assets/pdf/publications/Chang_JMO_2006.pdf).
- The comparison model retains frozen PSS and SOC as composition-dependent proxies, replaces the Cu substrate with room-temperature evaporated-film optical constants, and uses 350 nm ALD TiO₂ dispersion as a separate specimen proxy. DeVore's ordinary and extraordinary rutile indices provide an in-range phase sensitivity check over 430–1530 nm. The 40 nm project film's phase, deposition details and optical constants remain to be established. [Johnson and Christy (1972)](https://doi.org/10.1103/PhysRevB.6.4370), [Siefke et al. (2016)](https://doi.org/10.1002/adom.201600250), [DeVore (1951)](https://doi.org/10.1364/JOSA.41.000416).
- The ordered multilayer interface accepts a BARC entry with an explicitly supplied position in the list, thickness and complex refractive index. The current baseline specifies no BARC.

## 8. Organic DUV/i-line BARC Comparison Model (2026-12-16)

- **Stack Role**: Optional 5th comparison layer inserted directly beneath PMMA (`PMMA 30 / BARC 50 / PSS 10 / SOC 40 / TiO2 40 nm / Cu`, nominal thickness 50 nm, bounds 30–70 nm, upgraded to 9-parameter joint inversion). See [PMMA+BARC 9-Param Comparison Report](../../04_Experiments/PMMA_BARC_9Param_Comparison_20261216_v1.md).
- **Model**: 5-oscillator positive-damped Kramers–Kronig causal Lorentz model ($\varepsilon(E) = \varepsilon_\infty + \sum_{m=1}^{5} f_m / (E_{0,m}^2 - E^2 - i\gamma_m E)$, $E = 1239.841984/\lambda_{\mathrm{nm}}$), fitted over 248–606 nm to typical organic DUV/i-line BARC target values ($n \approx 1.65\text{–}1.76$, $k \approx 0.21\text{–}0.31$ across 250–400 nm; weak visible tail $k \to 0.02\text{–}0.05$ at 500–600 nm).
- **Coefficients**: $\varepsilon_\infty = 1.7372017$; $(f_m\ [\mathrm{eV}^2],\ E_{0,m}\ [\mathrm{eV}],\ \gamma_m\ [\mathrm{eV}]) =$ `(0.3111536, 3.0739899, 0.2511412)`, `(0.7340384, 3.3922649, 0.4297401)`, `(1.4926408, 3.8602791, 0.6837722)`, `(3.2599213, 4.5442911, 1.0021210)`, `(14.2253804, 5.6801830, 0.3994561)`.
- **Notes & Calibration Boundary**: Constructed synthetic literature proxy (referencing EPO §0051 and US patent ellipsometry examples for typical DUV/i-line organic BARCs). Real product calibration requires separate spectroscopic ellipsometry of the actual BARC formulation, spin/bake thickness, and measurement environment.


