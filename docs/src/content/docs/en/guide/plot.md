---
title: Materials plots
---

See the [plot guide](https://ks250206.github.io/shiki-ext/en/guide/plot/) for general plotting and export. Run the gallery commands in [shiki-ext](https://github.com/ks250206/shiki-ext).

To run the examples in your own app, follow the [setup instructions](../start/) for both `zairyo` and `plot`.

## Reproduce the moonMatlib figures

The [examples and data sources](https://github.com/ks250206/shiki-ext/tree/main/manual) use 183 mm pages and synthetic data. The XRD, XPS, EXAFS, XRR, EIS and Raman panels reuse reference fit samples to isolate rendering. The other six panels are calculated in Shiki. The EXAFS amplitude follows commit 0aaf477 and differs from the older manual image.

```sh
shiki run manual -- rietveld_xps > render/work/p25.svg
shiki run manual -- crystal_tem_pdf > render/work/crystal.svg
shiki run manual -- characterization_suite > render/work/suite.svg
```

<img src="../../../rietveld_xps.svg" alt="P25 Rietveld refinement and Ti 2p XPS" />

<img src="../../../crystal_tem_pdf.svg" alt="Anatase, Si SAED, stereogram and rutile pair distribution" />

<img src="../../../characterization_suite.svg" alt="EXAFS, XRR, RSM, AFM, EIS and Raman" />

## Diffraction

Run `shiki run examples > wh.svg` from the root of [shiki-ext](https://github.com/ks250206/shiki-ext).
```shiki title="examples/src/main.shiki"
import zairyo.xrd
import zairyo.xrd.plot as diffraction
import plot

fn main() -> Result[Unit, String] effects { Console } {
  let peaks = [
    xrd.Peak { two_theta_deg: 28.44, fwhm_deg: 0.25, instrument_deg: 0.10 },
    xrd.Peak { two_theta_deg: 47.30, fwhm_deg: 0.30, instrument_deg: 0.10 },
    xrd.Peak { two_theta_deg: 56.12, fwhm_deg: 0.33, instrument_deg: 0.10 },
    xrd.Peak { two_theta_deg: 69.13, fwhm_deg: 0.38, instrument_deg: 0.10 },
  ]
  let result = xrd.williamson_hall(peaks, xrd.cu_ka1())?
  let figure = diffraction.williamson_hall_figure(result)?
  let style = plot.PlotStyle.from_preset(plot.JournalPreset.NatureSingle, None)
  println(plot.compose_figure_svg([figure], 1, style, 0.0)?)
  Ok(())
}
```

<img src="../../../wh.svg" alt="Williamson–Hall fit with residuals" />

The example uses synthetic widths. The chart displays mrad while the fit retains radians. Check residuals for structure. [Domain panels](../../reference/zairyo/) live under each domain, including `zairyo.eis.plot` for Nyquist and Bode plots and `zairyo.xps.plot` for reversed binding energy.

## Plot an AFM height map

This synthetic surface has two bumps and a periodic ripple. The 96 by 64 pixels span 240 by 160 nm. The scale bar represents 60 nm and the color bar shows height.

```shiki
import zairyo.afm
import zairyo.afm.plot as surface

fn main() -> Result[Unit, String] effects { Console } {
  let mut z: Array[F64] = []
  for row in 0..<64 {
    for col in 0..<96 {
      let x = col.to_f64()
      let y = row.to_f64()
      let a = (x - 30.0).hypot(y - 26.0)
      let b = (x - 65.0).hypot(y - 40.0)
      let ripple = 0.2 * (0.6 * x + 0.2 * y).sin()
      z = z.push(5.0 * (-a * a / 180.0).exp() + 3.0 * (-b * b / 90.0).exp() + ripple)
    }
  }
  let im = afm.AfmImage.new(96, 64, 240.0, 160.0, z)?
  println(surface.render_afm_svg(im, surface.AfmPlotConfig.default())?)
  Ok(())
}
```

<img src="../../../surface.svg" alt="Synthetic height map with Sa 0.720 nm and Sq 1.013 nm" />

Read experimental data with `afm.parse_gsf_bytes` or `afm.from_ascii_grid`. To report roughness after removing tilt, pass `afm.level_plane(im)?` to the renderer.

For SEM, pass the encoded image and pixel pitch in nm to `SemImage.from_image_bytes` in `zairyo.sem`. Remove instrument annotations with `exclude_bottom_bar` before thresholding. The `analyze_particles` function labels four-connected pixels. You can overlay equivalent-area circles centered on the particles with `zairyo.sem.plot.render_sem_svg`.

Both renderers use `plot.raster` and return an SVG string with embedded images. Save the example as `src/main.shiki` and run `shiki run > surface.svg`.

## Map reciprocal space

The synthetic substrate gives the sharper upper peak and the film the wider lower peak. The horizontal and vertical axes are in-plane and out-of-plane scattering vectors in Å⁻¹ including 2π. Color represents log₁₀ intensity. Set `RsmPlotConfig.floor` before log conversion. For experimental scans, use `rsm_from_scans`. Pixels without contributions receive zero.

```shiki
import zairyo.xrd
import zairyo.xrd.plot as plots

fn main() -> Result[Unit, String] effects { Console } {
  let sub = xrd.EpitaxialPeakSpec.from_lattice("Substrate", 3.905, 3.905, 1, 0, 3, 500.0, 90.0, 0.006, 0.012, 0.025, 0.01)?
  let film = xrd.EpitaxialPeakSpec.from_lattice("Film", 3.97, 4.01, 1, 0, 3, 30.0, 90.0, 0.009, 0.025, 0.3, 0.02)?
  let x = xrd.rsm_q_grid(1.53, 1.66, 131)?
  let z = xrd.rsm_q_grid(4.55, 4.95, 201)?
  let map = xrd.simulate_epitaxial_rsm(x, z, [sub, film], 1.54056, 5.0, 0.001)?
  println(plots.render_rsm_svg(map, plots.RsmPlotConfig.default())?)
  Ok(())
}
```

<img src="../../../rsm.svg" alt="Reciprocal-space map of substrate and film" />

## Crystal, elasticity and phases

<img src="../../../structure.svg" alt="Body-centered iron with eight nearest neighbors and a coordination outline" />

`zairyo.crystal.plot` projects body-centered iron with a lattice constant of 2.866 Å. The distance cutoff is 2.6 Å. `PolyhedronSpec` shades the outline of the coordination shell. Ligands beyond the selected bounds are excluded.

<img src="../../../polar.svg" alt="Young modulus in the (001) plane of a cubic crystal" />

`zairyo.mechanics.plot.render_elastic_polar_svg` shows Young’s modulus for cubic stiffnesses 243, 146 and 116 GPa. The 0° axis is [100] and the 90° axis is [010].

<img src="../../../ternary.svg" alt="Illustrative four-phase Li–Fe–O system" />

This `zairyo.thermo.plot.render_ternary_phase_svg` example assigns zero energies to the elements and −1 eV/atom to LiFeO₂. The four illustrative entries are insufficient to determine the actual Li–Fe–O stability regions.

## Domain options

| Goal | Module | Function |
| --- | --- | --- |
| Compare observations with a model using equal scales | `zairyo.eis.plot` | `render_eis_nyquist_svg` |
| Display individual Raman contributions | `zairyo.raman.plot` | `render_raman_svg` |
| Reverse the binding energy axis | `zairyo.xps.plot` | `plot_xps_svg` |
| Offset diffraction scans | `zairyo.xrd.plot` | `plot_xrd_stack_svg` |
| Multiply reflectivity by q to the fourth power | `zairyo.xrr.plot` | `render_xrr_svg` |
| Show relative spot intensity or a Wulff net | `zairyo.tem.plot` | `render_saed_svg`, `render_stereogram_svg` |

The domain configs default to Nature single-column sizing. XPS displays up to eight component curves. Each series holds at most 65,536 points. A smaller XPS `max_points` requests uniform thinning, which may miss narrow features. Consider cropping to the analysis window first.
