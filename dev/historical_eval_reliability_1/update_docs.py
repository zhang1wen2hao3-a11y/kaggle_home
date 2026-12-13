from pathlib import Path
root=Path('/home/zhang/code/kaggle/the-pokemon-company')
p=root/'README.md';s=p.read_text()
add='''

## HISTORICAL-EVAL-RELIABILITY-1（2026-12-13）

```text
A. HISTORICAL_EVAL_DEFECTS_CONFIRMED_REEVALUATION_WARRANTED
```

- 审计 12 个高价值历史评估；确认 E04 NEXTGEN-1A、E07 KT01-2U-R1 对手状态复用；E08 预算违规。
- E01 PPO-FORMAL、E02 PPO-DETACHED 的 paired 设计无 Engine 初始状态资格；可尝试独立重算，未完成。
- 模型资产：165 个 checkpoint 文件 / 98 unique hash；1 个重评候选（Detached seed20261213-0009，partial asset）。
- 0 new games/forward；不自动重评/训练/部署。
'''
if 'HISTORICAL-EVAL-RELIABILITY-1' not in s:s=s.rstrip()+add+'\n'
p.write_text(s)
p=root/'AGENTS.md';s=p.read_text()
add='''

## HISTORICAL-EVAL-RELIABILITY-1（2026-12-13）

- `HISTORICAL-EVAL-RELIABILITY-1 = A`；确认 E04 NEXTGEN-1A、E07 KT01-2U-R1 opponent 跨局状态泄漏；E08 预算违规。
- E01 PPO-FORMAL / E02 PPO-DETACHED 的 paired 统计无 Engine 初始状态资格；原 CI 不可按 paired 使用。
- 可恢复/待重算：E01/E02；未实际重算，不伪造 corrected CI。
- 关闭路线：PPO-FORMAL/DETACHED/NEXTGEN-1A 证据削弱；BC/P6/1B/Search 仍支持；KT01 证据不足。
- 模型：165 files / 98 unique；shortlist 1 = Detached seed20261213-0009，hash b705a1ab…，asset partial。
- 0 new games/forward；不自动重评/训练/部署。
'''
if '## HISTORICAL-EVAL-RELIABILITY-1' not in s:s=s.rstrip()+add+'\n'
p.write_text(s);print('historical docs updated')
