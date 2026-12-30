---
title: Materials science with Zairyo
description: Analyze experimental data and inspect fit residuals in Shiki.
template: splash
hero:
  title: Zairyo
  tagline: 'Estimate crystallite size and microstrain from peak widths. Follow four reflections from measured data to a fitted line and its residuals.'
  image:
    html: '<img src="../wh.svg" width="800" height="710" alt="Williamson–Hall fit of four reflections with residuals" />'
  actions:
    - text: First calculation
      link: ./guide/start/
      icon: right-arrow
    - text: Materials analysis
      link: ./guide/materials/
      variant: secondary
---

## Choose a guide

- [Materials analysis](./guide/materials/) lists units, assumptions and fit windows.
- [Battery analysis & modeling](./guide/battery/) covers cycle splitting, GITT/PITT, LLI/LAM degradation diagnostics, ECM/EKF/SPM, battery EIS and plotting.
- [Atomistic simulation](./guide/atomistic/) builds explicit atoms, relaxes them, runs molecular dynamics and analyzes trajectories.
- [Phase diagrams](./guide/calphad/), [microstructures](./guide/phasefield/) and [diffusion and precipitation](./guide/kinetics/) help to design alloys and heat treatments.
- [Strength and life](./guide/reliability/), [EBSD and texture](./guide/texture/) and [pressure](./guide/pressure/) evaluate measurements.
- [Plotting](https://ks250206.github.io/shiki-ext/en/guide/plot/) renders observations, predictions, general 1D/2D charts and publication SVG/PDF/PNG figures.

- [Materials plots](./guide/plot/)

## API reference

Each reference page includes install commands, a runnable quickstart example, a Shiki type primer, module summaries, and parameter/return/field tables.

| Package | Highlights |
| --- | --- |
| [zairyo](./reference/zairyo/) | XRD, XPS, EIS, Raman, crystals, optics, thermo, kinetics, mechanics, reliability, texture, microscopy, batteries, atomistic simulation (`zairyo.atomistic`), CALPHAD phase diagrams/solidification (`zairyo.calphad`), 2D phase-field (`zairyo.phasefield`) |
| [plot](https://ks250206.github.io/shiki-ext/en/reference/plot/) | Major journal presets, general 1D/2D scientific charts, colormaps, PDF/EPS/PNG export |

[Shiki guide](https://ks250206.github.io/shiki-lang/en/)
