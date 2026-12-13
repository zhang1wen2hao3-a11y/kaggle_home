# HISTORICAL EVAL TRUST MATRIX

日期：2026-12-13

## 分级

```text
A VERIFIED
B RECOVERABLE
C UNVERIFIED
D INVALID
```

## 矩阵

| eval | execution | state | model | deck | seat/first | outcome | stats | pairing | trust |
|---|---|---|---|---|---|---|---|---|---|
| E01 PPO-FORMAL | PASS/UNVERIFIED | no confirmed leak | hash | hash | recorded | winner index | paired invalid | PAIRING_INVALID | B |
| E02 PPO-DETACHED | PASS/UNVERIFIED | no confirmed leak | hash | hash | recorded | winner index | paired invalid | PAIRING_INVALID | B |
| E03 P6 | lifecycle missing | unverified | hash | hash | recorded | winner | independent/unknown | unverified | C |
| E04 NEXTGEN-1A | opponent reuse | LEAK | hash | hash | recorded | winner | descriptive | independent | D |
| E05 NEXTGEN-1B-A | per-game Opp | no leak found | head-only | hash | recorded | score | screen | independent | A-scope |
| E06 KT01-2 | no games | n/a | hash | hash | planned | n/a | n/a | invalid | D |
| E07 KT01-2U-R1 | opponent leak | LEAK | hash | hash | recorded | winner | valid stats, invalid execution | independent | D |
| E08 KT01-2U-R2 | budget stop | fixed, untested formal | hash | hash | qualification only | no results | n/a | independent | D |
| E09 CAPABILITY-1 | modified contracts | ResetOpp | hash | hash | recorded | score | descriptive | independent | B-partial |
| E10 INFRA-1R | V1 qualified | ResetOpp | hash | hash | recorded | score | qualification | independent | A |
| E11 BTI | unknown | unknown | unknown | unknown | unknown | unknown | matched | unverified | C |
| E12 MIXED2 | no games | unknown | unknown | unknown | unknown | n/a | n/a | unverified | C |

## 计数

```text
VERIFIED = 2（E05 scope, E10）
RECOVERABLE = 2（E01, E02；尚未重算）
UNVERIFIED = 4（E03, E09 partial, E11, E12）
INVALID = 4（E04, E06, E07, E08）
```

`E09` 是 B partial，不进入 A。  
`E05` 只是 Q screen，不是战力评价。

机器可读：

```text
data/historical_eval_reliability_1/trust_matrix.json
```
