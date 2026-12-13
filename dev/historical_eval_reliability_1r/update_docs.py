from pathlib import Path
root=Path('/home/zhang/code/kaggle/the-pokemon-company')
p=root/'README.md';s=p.read_text()
add='''

## HISTORICAL-EVAL-RELIABILITY-1R（2026-12-13）

```text
B. STATISTICS_RECOVERED_NO_REEVALUATION_WARRANTED
```

- E01 PPO-FORMAL 恢复：−0.227pp CI [−2.659,+2.250]，INCONCLUSIVE。
- E02 PPO-DETACHED 恢复：+1.31pp CI [−0.694,+3.333]；seed +0.83/+2.58/+0.50。
- 三个 Detached candidate 参数身份已确认；`0009_after.pt` 与 `seed0_candidate.pt` 参数相同，文件封装不同。
- NEXTGEN-1B 未复用 1A 数据，1B 采集路径无确认共享 Opp；1A 仍为状态污染。
- 0 新对局；短名单 V2 = 0；不重评/训练/部署。
'''
if 'HISTORICAL-EVAL-RELIABILITY-1R' not in s:s=s.rstrip()+add+'\n'
p.write_text(s)
p=root/'AGENTS.md';s=p.read_text()
add='''

## HISTORICAL-EVAL-RELIABILITY-1R（2026-12-13）

- `HISTORICAL-EVAL-RELIABILITY-1R = B`；E01/E02 已实际恢复，结论不变。
- E01 −0.227pp [−2.659,+2.250]；E02 +1.31pp [−0.694,+3.333]；per seed +0.83/+2.58/+0.50。
- Detached candidate 参数身份：22f013/7ccb/38dd；0009_after 与 seed0_candidate 参数相同，文件 hash 不同。
- 1A 污染确认；1B 每 task 新建 Opp，未复用 1A 数据；Q 负结果保留。
- MODEL-SELECT/Mixed League 未完成，UNVERIFIED；不能宣称历史排名仍可信或已失效。
- 短名单 V2 = 0；0 new games/forward；不重评/训练/部署。
'''
if '## HISTORICAL-EVAL-RELIABILITY-1R' not in s:s=s.rstrip()+add+'\n'
p.write_text(s);print('1R docs updated')
