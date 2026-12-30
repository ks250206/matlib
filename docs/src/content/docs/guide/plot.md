---
title: 材料データを図にする
---

汎用の作図とファイル出力は [plot ガイド](https://ks250206.github.io/shiki-ext/guide/plot/) を参照してください。図の再生成コマンドは [shiki-ext](https://github.com/ks250206/shiki-ext) のルートで実行します。

自分のアプリで試す場合は、[導入手順](../start/) に沿って `zairyo` と `plot` を追加してください。

## moonMatlib の図を再現する

[作例のコードと数値の出典](https://github.com/ks250206/shiki-ext/tree/main/manual) に従い、3図を 183 mm 幅で組版しました。すべて合成データです。XRD、XPS、EXAFS、XRR、EIS、ラマンは描画を比較するために参照例の数値を固定し、残りの6パネルは式で計算しています。EXAFS は参照コード 0aaf477 の振幅を採用しており、旧掲載図と縦軸の値が異なります。

```sh
shiki run manual -- rietveld_xps > render/work/p25.svg
shiki run manual -- crystal_tem_pdf > render/work/crystal.svg
shiki run manual -- characterization_suite > render/work/suite.svg
```

<img src="../../rietveld_xps.svg" alt="P25 Rietveld refinement and Ti 2p XPS" />

<img src="../../crystal_tem_pdf.svg" alt="Anatase, Si SAED, stereogram and rutile pair distribution" />

<img src="../../characterization_suite.svg" alt="EXAFS, XRR, RSM, AFM, EIS and Raman" />

## 回折幅から描く

[shiki-ext](https://github.com/ks250206/shiki-ext) のルートで実行します。

```sh
shiki run examples > wh.svg
```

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

<img src="../../wh.svg" alt="4 本の反射の回帰と残差" />

図の縦軸は mrad、解析結果の配列は rad です。上段で直線に見えても、下段で残差の偏りを確認してください。図のデータは説明用です。

`zairyo.eis.plot` は Nyquist と Bode、`zairyo.xps.plot` は高結合エネルギーを左側にしたスペクトルを返します。`optics`、`sorption`、`thermal`、`mechanics`、`electrochem`、`xafs` でも、各モジュールの下の `.plot` を読み込みます。[関数と引数](../../reference/zairyo/)

## AFM の高さを描く

2 つの突起と周期的な凹凸を持つ合成データです。96 × 64 画素の領域を 240 × 160 nm として表示します。下の線は 60 nm、右のカラーバーは高さです。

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

<img src="../../surface.svg" alt="合成表面の高さと粗さ。Sa は 0.720 nm、Sq は 1.013 nm" />

実測値の読み込みには `afm.parse_gsf_bytes` または `afm.from_ascii_grid` を使えます。傾斜を除いた表面粗さを表示する場合は `afm.level_plane(im)?` を描画関数に渡します。

SEM は `zairyo.sem` の `SemImage.from_image_bytes` に画像と 1 画素の長さ（nm）を渡します。スケール表示などが写っていたら、しきい値処理の前に `exclude_bottom_bar` で切り取ります。`analyze_particles` は上下左右で接する画素を 1 粒子として数えます。`zairyo.sem.plot.render_sem_svg` には、各粒子の重心と面積から等価円を重ねる設定があります。

両者は `plot.raster` を使い、画像を埋め込んだ SVG 文字列を返します。上の例をアプリの `src/main.shiki` に保存して `shiki run > surface.svg` で出力できます。

## 逆格子マップを描く

下は薄膜と基板の合成例です。横軸は面内、縦軸は面外の散乱ベクトル（2π を含む Å⁻¹）、色は強度の常用対数です。上側の鋭いピークが基板、下側の広いピークが薄膜です。`RsmPlotConfig` の `floor` は対数を取る前の下限です。実測値には `rsm_from_scans` を使います。測定点が届かない画素には 0 が入ります。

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

<img src="../../rsm.svg" alt="基板と薄膜の逆格子マップ" />

## 結晶・力学・相図

<img src="../../structure.svg" alt="体心立方鉄の単位胞。中心の鉄原子と最近接 8 原子の結合と配位領域" />

`zairyo.crystal.plot` で格子定数 2.866 Å の体心立方鉄を投影した例です。中心と頂点を 2.6 Å のしきい値で結び、`PolyhedronSpec` で配位領域を着色しています。表示範囲外の配位原子は含まれません。

<img src="../../polar.svg" alt="立方晶の (001) 面内のヤング率。45 度の方向で大きい" />

`zairyo.mechanics.plot.render_elastic_polar_svg` で、立方晶の弾性定数を 243、146、116 GPa としたときの面内ヤング率を描きました。0° は [100]、90° は [010] です。

<img src="../../ternary.svg" alt="Li、Fe、O と LiFeO₂ の仮想的な三元相図" />

`zairyo.thermo.plot.render_ternary_phase_svg` の説明用に、単体のエネルギーを 0、LiFeO₂ を −1 eV/atom とした 4 相だけの例です。実在する Li–Fe–O 系の安定領域を表すものではありません。

## 分野別の表示設定

| 目的 | モジュール | 関数 |
| --- | --- | --- |
| 測定点とモデルを同じ縮尺の複素平面で比較する | `zairyo.eis.plot` | `render_eis_nyquist_svg` |
| ラマンの成分ごとの寄与を表示する | `zairyo.raman.plot` | `render_raman_svg` |
| 結合エネルギーの高い側を左にする | `zairyo.xps.plot` | `plot_xps_svg` |
| 回折パターンを上下にずらす | `zairyo.xrd.plot` | `plot_xrd_stack_svg` |
| 反射率に q の 4 乗を掛ける | `zairyo.xrr.plot` | `render_xrr_svg` |
| スポットの相対強度やウルフネットを表示する | `zairyo.tem.plot` | `render_saed_svg`、`render_stereogram_svg` |

設定型の `default()` は Nature の 1 段幅です。XPS では成分曲線を最大 8 本表示します。系列の点数の上限は 65,536 です。XPS で `max_points` を小さくすると等間隔の間引きが入り、狭いピークを取りこぼす可能性があります。描画前に解析窓で切り出す方法もあります。
