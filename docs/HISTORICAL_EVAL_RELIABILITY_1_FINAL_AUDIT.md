# HISTORICAL-EVAL-RELIABILITY-1 FINAL AUDIT

日期：2026-12-13  
总体：**A. HISTORICAL_EVAL_DEFECTS_CONFIRMED_REEVALUATION_WARRANTED**

## 1. 范围

```text
evals audited        12 high-value
games rerun          0
battle_start         0
model forward        0
optimizer            0
remote               OFF
checkpoints scanned  165 files / 98 unique
```

## 2. 确认缺陷

```text
E04 NEXTGEN-1A      CONFIRMED_OPPONENT_STATE_LEAKAGE
E07 KT01-2U-R1      CONFIRMED_OPPONENT_STATE_LEAKAGE + INVALID RESULTS
E08 KT01-2U-R2      CONFIRMED_BUDGET_VIOLATION (64>32)
```

## 3. 配对

```text
E01 PPO-FORMAL      PAIRING_INVALID
E02 PPO-DETACHED    PAIRING_INVALID
E06 KT01-2          PAIRING_INVALID / 0 games
E03 P6              INDEPENDENT_OR_UNVERIFIED
```

## 4. 计数

```text
VERIFIED       2（E05 scope, E10）
RECOVERABLE    2（E01, E02; pending）
UNVERIFIED     4（E03, E09 partial, E11, E12）
INVALID        4（E04, E06, E07, E08）
```

## 5. 研究关闭

```text
PPO-FORMAL      EVIDENCE_WEAKENED
PPO-DETACHED    EVIDENCE_WEAKENED
NEXTGEN-1A      EVIDENCE_WEAKENED
BC/P6/1B/Search STILL_SUPPORTED
KT01            INSUFFICIENT
```

## 6. 模型

```text
unique checkpoints 98
shortlist 1:
PPO-DETACHED seed20261213-0009
sha256 b705a1abe82609daed634d184fa1358d032a24bd8f318295ac185418fe581efa
```

Delta candidates：

```text
seed20261214/15 not selected (avoid seed shopping)
REP3_R1_D = alias of Base
P6 no +3pp
KT01 R3 unauthorized
```

## 7. 恢复统计

```text
corrected_statistics = NOT_COMPUTED
reason = separate frozen recomputation not performed in this phase
```

不提供伪 corrected CI。

## 8. 资源

```text
wall/cpu/rss = NOT_MEASURED
```

## 9. 最终

```text
HISTORICAL_EVAL_COVERAGE = PARTIAL_HIGH_VALUE
CONFIRMED_EXECUTION_DEFECT_SCOPE = E04/E07/E08
CONFIRMED_STATE_LEAKAGE_SCOPE = E04/E07
PAIRING_VALIDITY_SCOPE = E01/E02/E06 invalid
RECOVERABLE_EVAL_COUNT = 2
INVALID_EVAL_COUNT = 4
UNVERIFIED_EVAL_COUNT = 4
VERIFIED_EVAL_COUNT = 2
RESEARCH_CLOSURE_IMPACT = weakened for PPO-FORMAL/DETACHED/NEXTGEN-1A
MODEL_REEVALUATION_CANDIDATES = 1
```

不自动启动重评、训练或部署。
