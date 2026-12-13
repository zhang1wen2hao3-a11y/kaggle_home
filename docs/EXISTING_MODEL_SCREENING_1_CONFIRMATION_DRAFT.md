# EXISTING-MODEL-SCREENING-1 CONFIRMATION DRAFT

日期：2026-12-13  
状态：**DRAFT / NOT AUTHORIZED / NOT EXECUTED**

## 1. 只有 C 进入确认

```text
candidate C = cand9D6ER4 + 9d6e deck
reference A = cand0904R1 + 0904 deck
```

D `SCREEN_NEGATIVE`，B 为弱基线；不进入确认。  
C 的 `SCREEN_POSITIVE` 仅代表值得独立确认。

## 2. 设计

```text
independent games
4 fixed opponents: 7e39S, E1D7R4, 9D6ER4, 3EAAR1
4 seat × first cells
150 games/cell/arm
2,400 per arm
4,800 total
```

依据本次实际方差粗估：C−A 的 800/arm CI 半宽约 4.6pp；  
以 +3pp、80% 功效约需 2,400/arm；不机械沿用 3,200。

## 3. 预注册

```text
primary: four-opponent/four-cell equal draw-half score
target: +3pp
CI: game-level stratified bootstrap
success: CI lower > 0 and point >= +3pp
report all four opponent strata and MATCHUP_RISK
stop: fixed 4,800; no optional stopping
```

## 4. 风险

C 在本次筛选：

```text
vs 7e39  +25.5pp
vs E1D7  +23.0pp
vs 9D6   −23.0pp (mirror)
vs 3EAA  −12.5pp
```

确认必须保留四对手等权；不能删掉 9D6/3EAA 来提高效应。  
镜像局必须标记，不可把镜像结果当独立对手泛化。

## 5. 资格

新阶段必须重新：

```text
- 冻结模型/卡组 hash
- 确认 V1 运行范围
- 双方 reset 验证
- actual seat/first 验证
- 新独占目录
- 新预算授权
```

## 6. 不执行

```text
new games = 0
no training
no deployment
no automatic continuation
```

本筛选数据不能作为确认数据。
