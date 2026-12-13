# HISTORICAL-EVAL-RELIABILITY-1 REPORT

日期：2026-12-13  
状态：**A. HISTORICAL_EVAL_DEFECTS_CONFIRMED_REEVALUATION_WARRANTED**  
范围：高价值历史评估 12 项；0 新对局 / 0 forward / 0 optimizer / remote OFF

## 0. 最终分维度裁决

```text
HISTORICAL_EVAL_COVERAGE = 12 high-value evals; not exhaustive
CONFIRMED_EXECUTION_DEFECT_SCOPE = E04 NEXTGEN-1A, E07 KT01-2U-R1, E08 budget stop
CONFIRMED_STATE_LEAKAGE_SCOPE = E04, E07
PAIRING_VALIDITY_SCOPE = E01, E02, E06 invalid; E03 unverified
RECOVERABLE_EVAL_COUNT = 2（E01, E02；尚未实际重算）
INVALID_EVAL_COUNT = 4（E04, E06, E07, E08）
UNVERIFIED_EVAL_COUNT = 4（E03, E09 partial, E11, E12）
VERIFIED_EVAL_COUNT = 2（E05 scope, E10）
RESEARCH_CLOSURE_IMPACT = PPO-FORMAL/DETACHED、NEXTGEN-1A 关闭证据被削弱
MODEL_REEVALUATION_CANDIDATES = 1
```

总体：

```text
A. HISTORICAL_EVAL_DEFECTS_CONFIRMED_REEVALUATION_WARRANTED
```

## 1. 直接回答

1. **最早可追溯版本**：当前可核验源是 R1/NEXTGEN-1A 使用的 `mixed2_collect_worker.Opp`；Git 对相关文件无提交历史，精确历史 epoch 为 `UNKNOWN`。
2. **确认使用了问题路径**：E04 NEXTGEN-1A、E07 KT01-2U-R1。E08 是预算停止。
3. **确认不存在该问题**：E10（ResetOpp）、E09（ResetOpp）、E05（每 task 新建 Opp）；E01/E02 当前源未发现共享 Opp 泄漏，但历史版本未完全证明。
4. **版本缺失**：E03、E11、E12。
5. **其他映射错误**：未发现新的 winner/seat 映射错误；R1 的 seat=1 全胜由 opponent 状态复用与执行路径解释。
6. **只能确认分块匹配**：E01/E02 不是真正初始状态配对；E06 无对局。
7. **可重新统计恢复**：E01/E02 可以作为独立/分层样本重算；本阶段未完成。
8. **必须作废**：E04、E06、E07、E08 的正式实战结论。
9. **失去关键实战证据的关闭路线**：PPO-FORMAL、PPO-DETACHED、NEXTGEN-1A。
10. **仍有充分关闭依据**：BC/human-supervised、P6、NEXTGEN-1B-A、Search/SWA/fusion。
11. **是否有重评候选**：有 1 个。
12. **最优先**：PPO-DETACHED seed20261213-0009；预注册首 seed，paired CI 无效但点估计 +1.31pp。
13. **是否需要重训**：不需要；先适配并重评已有 checkpoint。
14. **最小合理成本**：Stage 1 320 局筛查 + Stage 2 3,200 局独立确认（草案，未授权）。

## 2. 确认缺陷

### E07 R1

```text
Opp 复用，deck_request 不重置 InfoTracker
learner reset 正确，opponent 不重置
4,794 valid 结果作废
seat=1 2,397/2,397 全胜
```

### E04 NEXTGEN-1A

```text
nextgen1a_run.py 在 play 外创建 opps 字典
128 局复用同一组 Opp
```

结果：`CONFIRMED_STATE_LEAKAGE`；1A 不能作为无污染资格证据。

### E08 R2

`ResetOpp` 修复方向有效，但 debug 64 > 授权 32；停止，无正式结果。

## 3. 配对

```text
E01 PPO-FORMAL   PAIRING_INVALID
E02 PPO-DETACHED PAIRING_INVALID
E06 KT01-2       PAIRING_INVALID, 0 games
E03 P6           INDEPENDENT_OR_UNVERIFIED
E07/E04/E05      INDEPENDENT_DESIGN
```

`pair_id`、同 seed、同 seat/first 都不是 Engine 初始状态匹配证明。

## 4. 可恢复性

E01/E02 的原 CI 不应按 paired 使用；  
但原始 raw 结果存在，可能可做独立游戏重算：

```text
RECOVERABLE_AS_INDEPENDENT_PENDING
RECOVERY_COMPLETED = 0
```

本阶段不伪造 corrected CI。

## 5. 研究关闭影响

```text
BC/human-supervised         STILL_SUPPORTED
P6-T1-I01                   SUPPORTED_BY_NON_EVAL
PPO-FORMAL                  EVIDENCE_WEAKENED
PPO-DETACHED                EVIDENCE_WEAKENED
NEXTGEN-1A                  EVIDENCE_WEAKENED
NEXTGEN-1B-A                STILL_SUPPORTED
KT01                        INSUFFICIENT
Search/SWA/fusion           SUPPORTED_BY_NON_EVAL
```

不自动重开任何路线。

## 6. 模型资产

```text
build/agents model.pt files   165
unique hashes                 98
extra checkpoints              4
```

PPO-FORMAL iter10、P6、Base、cand0904R1、KT01 身份较完整。  
Detached `after.pt` 的 hash 与报告模型 hash 不一致，标记 partial。  
REP3_R1_D hash 与 Base 相同，不能当独立模型。

## 7. 重评候选

```text
PPO-DETACHED seed20261213-0009
sha256 b705a1abe82609daed634d184fa1358d032a24bd8f318295ac185418fe581efa
```

不选三个 seed 中最高者；固定预注册首 seed。  
需要 NormalAgent 适配；不需要 KT01/SearchBegin。

## 8. 资源

```text
new games 0
battle_start 0
model forward 0
optimizer 0
remote OFF
scanned 165 checkpoints
wall/cpu/rss NOT_MEASURED
```

## 9. 交付索引

- [INVENTORY](</home/zhang/code/kaggle/the-pokemon-company/docs/HISTORICAL_EVAL_INVENTORY.md>)
- [CODE LINEAGE](</home/zhang/code/kaggle/the-pokemon-company/docs/HISTORICAL_EVAL_CODE_LINEAGE.md>)
- [STATE LEAKAGE](</home/zhang/code/kaggle/the-pokemon-company/docs/HISTORICAL_STATE_LEAKAGE_AUDIT.md>)
- [PAIRING](</home/zhang/code/kaggle/the-pokemon-company/docs/HISTORICAL_PAIRING_AUDIT.md>)
- [TRUST MATRIX](</home/zhang/code/kaggle/the-pokemon-company/docs/HISTORICAL_EVAL_TRUST_MATRIX.md>)
- [CLOSURE REVIEW](</home/zhang/code/kaggle/the-pokemon-company/docs/HISTORICAL_RESEARCH_CLOSURE_REVIEW.md>)
- [MODEL ASSETS](</home/zhang/code/kaggle/the-pokemon-company/docs/EXISTING_MODEL_ASSET_INVENTORY.md>)
- [SHORTLIST](</home/zhang/code/kaggle/the-pokemon-company/docs/MODEL_REEVALUATION_SHORTLIST.md>)
- [PROTOCOL DRAFT](</home/zhang/code/kaggle/the-pokemon-company/docs/MODEL_REEVALUATION_PROTOCOL_DRAFT.md>)
- [FINAL AUDIT](</home/zhang/code/kaggle/the-pokemon-company/docs/HISTORICAL_EVAL_RELIABILITY_1_FINAL_AUDIT.md>)

不自动启动重评、训练、部署。
