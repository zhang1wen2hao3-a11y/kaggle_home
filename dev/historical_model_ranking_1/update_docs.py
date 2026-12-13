from pathlib import Path
root=Path('/home/zhang/code/kaggle/the-pokemon-company')
p=root/'README.md';s=p.read_text()
add='''

## HISTORICAL-MODEL-RANKING-1（2026-12-13）

```text
B. EXISTING_MODEL_SCREENING_WARRANTED
```

- E01/E02 的 pair-cluster 与 arm-independent 交叉验证结论不变：INCONCLUSIVE。
- MODEL-SELECT-1：1500 局、0 invalid、seat 750/750；每 task 新建 learner/Opp；first_player 全为0，不能分离 seat/first。
- 15×17 255 格：37 table-recoverable、87 unverified、131 init/missing、0 fully verified；不是全局模型排名。
- 筛选名单：Track A=0；Track B=2 exploratory（cand9D6ER4、candf5f8E）。
- 0 new games；不自动筛选/训练/部署。
'''
if 'HISTORICAL-MODEL-RANKING-1' not in s:s=s.rstrip()+add+'\n'
p.write_text(s)
p=root/'AGENTS.md';s=p.read_text()
add='''

## HISTORICAL-MODEL-RANKING-1（2026-12-13）

- `HISTORICAL-MODEL-RANKING-1 = B`；历史排名不是全局模型强度排名。
- PPO E01/E02 pair-cluster 与 independent crosscheck 均 INCONCLUSIVE；worker cluster NOT_IDENTIFIABLE。
- MODEL-SELECT-1：1500 局，每 task 新建 Opp，无共享污染；first_player 1500/1500=0，seat/first 混杂。
- 15×17 255 格：37 table-recoverable、87 unverified、131 init/missing、0 fully verified。
- Track B exploratory 2：cand9D6ER4 + 9d6e、candf5f8E + f5f8；不是已确认强模型。
- 0 new games；不自动筛选/训练/部署。
'''
if '## HISTORICAL-MODEL-RANKING-1' not in s:s=s.rstrip()+add+'\n'
p.write_text(s);print('ranking docs updated')
