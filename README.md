# Zairyo

[日本語ガイド](https://ks250206.github.io/zairyo/) · [English guide](https://ks250206.github.io/zairyo/en/) · [API リファレンス](https://ks250206.github.io/zairyo/reference/zairyo/) · [設計と移行](DESIGN.md)

Shiki（式）で実験データを解析し、材料の構造や物性を計算するライブラリです。名前は「材料」から取りました。以前の名前は `matlib` です。

## 最初の計算

[Shiki CLI 0.14.0](https://github.com/ks250206/shiki-lang/releases/tag/v0.14.0)（Edition 2026）と Git を使います。`matlib` を使っているアプリは、[名前の変更](#matlib-から移行する)の手順で更新してください。

```sh
shiki new demo
cd demo
shiki add zairyo --git https://github.com/ks250206/zairyo.git --branch main
```

`src/main.shiki` に次のコードを保存し、`shiki run` を実行します。Cu Kα₁ 線の回折ピークから装置幅を補正して見積もった結晶子サイズは `35.9 nm` です。

```shiki
import zairyo.xrd

fn main() -> Result[Unit, String] effects { Console } {
  let peak = xrd.Peak { two_theta_deg: 30.0, fwhm_deg: 0.25, instrument_deg: 0.10 }
  let size = xrd.scherrer_nm(peak, xrd.cu_ka1())?
  println(size.to_fixed(1).unwrap_or("?") + " nm")
  Ok(())
}
```

作図用の `plot` は自動で取得します。アプリから直接 `import plot` する場合は、型が一致するように [shiki.toml](shiki.toml) と同じ参照先を指定します。

```sh
shiki add plot --git https://github.com/ks250206/shiki-ext.git --rev 2706d8481b64353dbedae9495392818fda92e801 --subdir plot
```

## `matlib` から移行する

名前だけの変更で、関数と型は同じです。

1. `shiki.toml` の `matlib = { git = "https://github.com/ks250206/matlib.git", ... }` を、`zairyo = { git = "https://github.com/ks250206/zairyo.git", ... }` に変える。`rev` を使う場合は、名前を変えた後のコミットを指定します。
2. コードの `import matlib.xrd` を `import zairyo.xrd` に変える。
3. `shiki lock` を実行する。

依存の別名を `matlib` のままにすると、ライブラリ内の `import` を解決できずエラーになります。[shiki-ext に含まれていた版](https://github.com/ks250206/shiki-ext/tree/2706d8481b64353dbedae9495392818fda92e801/matlib)から移る場合も、手順は同じです。

## 分野別ガイド

- [材料分析](docs/src/content/docs/guide/materials.md) · [電池](docs/src/content/docs/guide/battery.md) · [作図](docs/src/content/docs/guide/plot.md)
- [原子シミュレーション](docs/src/content/docs/guide/atomistic.md) · [状態図と凝固](docs/src/content/docs/guide/calphad.md) · [フェーズフィールド](docs/src/content/docs/guide/phasefield.md)
- [拡散と析出](docs/src/content/docs/guide/kinetics.md) · [強度と寿命](docs/src/content/docs/guide/reliability.md) · [集合組織](docs/src/content/docs/guide/texture.md) · [高圧](docs/src/content/docs/guide/pressure.md)

![充放電曲線、寿命、微分容量、拡散係数、導電率、Ragone プロット](docs/public/battery_suite.svg)

## 測定の不確かさと検証データ

XRDML の測定条件を確認するには `xrd.parse_xrdml_strict` を使います。`xrd.scherrer_estimate` と `xrd.weighted_hall` は線幅の標準不確かさを考慮します。[使い分けと前提](validation/README.md) に、電池・XPS・ラマン・EIS・原子モデルの入力条件と、他のソフトウェアとの[数値比較](validation/results.json)をまとめました。

## 開発と検証

リポジトリのルートで実行します。ガイドの検証には Python 3.11 以降、サイトのビルドには Node.js 24 を使います。

```sh
shiki lock
shiki fmt --check .
shiki check
shiki lint
shiki test --timeout-ms 180000
python3 scripts/reference.py
python3 scripts/check_guides.py
cd docs
npm ci
SHIKI_BASE=/zairyo/ npm run build
```

結晶データの再生成だけは、隣に置いた shiki-ext で `compat/build.sh` を実行してから、ここで `python3 scripts/settings.py` を実行します。

[MIT](LICENSE) · Wyckoff データの再配布には [spglib のライセンス表示](LICENSES/spglib.txt) を同梱してください。
