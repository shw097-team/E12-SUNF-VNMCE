# 基線改版 delta 重驗觸發

- 目前引用：baseline-v1.1，pack `sha256:80472a081d961ea1f811ca2cc6c3e2aa1e59f8737e355a82b20b812dbc343a89`，manifest `dcc90b0d2624438b9245ff48e3c693f6bca6550d0d0e27a016f1ed9fc6eadf1a`
- 觸發：pack/manifest/HANDOFF/TRACK2 interface/Owner acceptance digest 任一變動；306 收養、21 衝突、172411 PROVENANCE_ONLY 邊界變動；或後續版被 Owner 接受。
- 一經觸發，所有引用 baseline-v1.1 的 supply/GATE/shadow/S3 標 `STALE_REVALIDATION_REQUIRED`，依序重驗 concept 對位、GATE、mutation/shuffle/diversity、shadow envelope、S3 對帳；不得靜默覆寫舊收據。
- 觸發器位置：`fabric/BASELINE-DELTA-REVALIDATION-TRIGGER.json`；HANDOFF 同步列示。
