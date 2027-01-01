# 測定と数値検証

## 測定値の解釈

- XRDML の `parse_xrdml_strict` は最初の走査の 2Theta、線源、強度単位を確認します。cps からの換算には正の共通計数時間が必要です。二重線の場合は 2 本の波長と正の強度比が必要です。強度を表す `counts` 要素は生カウントとして、位置単位の省略は度として扱います。従来の `parse_xrdml` でも明示された他軸は 2Theta に読み替えません。無名軸、計数時間省略などを含む旧データには従来の関数を使えます。
- `MeasuredPeak` は観測幅と装置幅の標準不確かさを度で受け取ります。両者を独立として装置補正後の幅へ一次伝播します。角度、形状因子、波長は固定です。Gaussian と Lorentzian に対応します。装置分解能の近傍では線形近似が崩れるため、数値の解釈に注意してください。
- `weighted_hall` は補正幅から得た β cos θ の分散の逆数で重み付けします。ピーク間で共通の校正誤差は含みません。傾き・切片の標準誤差、共分散、χ² と自由度を返します。`bootstrap_mean_size` は独立した繰り返し測定から求めたサイズの平均に対するパーセンタイル法の 95% 区間です。
- `xrd.screen_phases` は同じ波長の回折ピーク位置を一対一に対応させた F1 スコアで候補を並べます。参照パターンは利用者が指定します。強度、配向、混合相の定量には別途精密化が必要です。
- `regression.diagnose` は列スケーリング後に QR 分解を使い、係数、標準誤差、相関行列、スケール後の条件数を返します。フルランクと等分散を仮定します。Shiki 0.14.3 の密行列 QR の上限は 1,024 行、65,536 要素です。
- `xps.fit_shared_states` は複数領域で状態の係数を共有します。感度を反映した参照波形を領域ごとに同じエネルギー軸で用意し、背景を除去してください。解に負の係数がある場合はエラーを返します。`raman.map_pca` は同じ波長・シフト軸を持つスペクトルを列ごとに標準化し、入力順で主成分得点を返します。
- `eis.rank_circuits` は実部と虚部に独立等分散の誤差を仮定し、候補回路を AICc で比較します。収束失敗時にはエラーを返します。`drt_noise_sigma` は正則化を固定して実部・虚部に指定した標準偏差の正規雑音を加え、係数ごとの標準偏差を推定します。
- `battery.cycling.parse_arbin_csv` は先頭行に Test_Time(s)、Current(A)、Voltage(V) がある単純な数値 CSV 用です。元データの充電正を放電正に変換します。引用符付き複数行データや時刻リセットを含むデータは対象外です。
- `atomistic.lammps.write_atomic` は軸に沿う直方体セルの `units metal`、`atom_style atomic` 向けです。原子 ID は入力順に 1 から採番します。境界条件とポテンシャルは LAMMPS の入力で設定してください。

[実行テスト](../src/measurement_test.shiki) · [XRDML](../src/powder_test.shiki) · [DRT](../src/impedance_test.shiki)

## 外部ソフトウェアとの比較

[入力と計算](src/main.shiki) · [比較プログラム](compare.py) · [記録](results.json)

Linux x86_64、Shiki 0.14.3、Python 3.12 でリポジトリ直下から実行します。Python は参照値の生成に使います。

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r validation/requirements.txt
git clone --filter=blob:none --no-checkout https://github.com/AdvancedPhotonSource/GSAS-II.git ../GSAS-II
git -C ../GSAS-II checkout --detach dba7ffb13acc41c1d2d8d054c3c0351710fb7b93
export SHIKI_FRONTEND=stage0
shiki lock validation
PYTHONPATH=../GSAS-II python validation/compare.py
```

| 参照先 | 比較量 |
| --- | --- |
| pymatgen | 六方晶 (123) 面間隔 |
| GSAS-II | その面間隔に対する波長 1.5406 Å の回折角。純 Python の getPeakPos を使用 |
| spglib | Fm-3m の Hall 番号 523 に対する対称操作の数 |
| ASE | 4.2 Å 離れた Ar 2 原子の Lennard-Jones エネルギー。カットオフでのシフトを補正 |
| impedance.py | 並列 RC 回路の 5 Hz における複素インピーダンス |
| PyBaMM | 1.25 A の定電流放電を 1,800 秒積分した電気量 |
| pycalphad | 仮想二元理想溶液の 1,000 K におけるモル混合自由エネルギー |

相対許容差は 1e-9、絶対許容差は 1e-12 です。気体定数が異なる pycalphad のみ相対 1e-5 です。GSAS-II の粉末プロファイル用バイナリは使いません。これらは小規模な比較問題です。実測データの妥当性やモデル全体の同等性を保証するものではありません。

CI では比較用の Shiki プログラムの実行時間に 60 秒、子プロセスの最大 RSS に 1 GiB の上限を設けました。コンパイルを含む単発実行の回帰検知用で、任意の環境・入力での速度保証には使えません。`MAX_SECONDS` と `MAX_RSS_KIB` で変更できます。公開宣言の削除・変更は生成済み英語版リファレンスの宣言ブロックを比較して検出します。挙動の互換性には別途テストが必要です。
