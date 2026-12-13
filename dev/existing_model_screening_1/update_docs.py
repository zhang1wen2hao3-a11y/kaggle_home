from pathlib import Path
root=Path('/home/zhang/code/kaggle/the-pokemon-company')
p=root/'README.md';s=p.read_text()
add='''

## EXISTING-MODEL-SCREENING-1（2026-12-13）

```text
A. EXISTING_MODEL_SCREEN_POSITIVE
```

- 3,200 局正式筛选完成，0 invalid；四模型各800局，64 个 model×opponent×cell 格各50局。
- A cand0904R1 59.38%；B cand26c6M 25.94%；C cand9D6ER4 62.63%；D candf5f8E 50.75%。
- C−A +3.25pp，CI [-1.38,+7.75]；2 对手分层为正，但 9D6 −23.0pp / 3EAA −12.5pp，`MATCHUP_RISK=true`。
- D−A −8.63pp；C 仅进入独立确认草案，不部署。
- 3,265 new battle_start；global 8,479/8,510；remote OFF。
'''
if 'EXISTING-MODEL-SCREENING-1' not in s:s=s.rstrip()+add+'\n'
p.write_text(s)
p=root/'AGENTS.md';s=p.read_text()
add='''

## EXISTING-MODEL-SCREENING-1（2026-12-13）

- `EXISTING-MODEL-SCREENING-1 = A`；固定四模型×四对手×四 seat/first；3,200 局，0 invalid。
- A 59.38%、B 25.94%、C 62.63%、D 50.75%；C−A +3.25pp CI [-1.38,+7.75]。
- C 满足探索性 SCREEN_POSITIVE，但 9D6 −23.0pp、3EAA −12.5pp，MATCHUP_RISK=true；D SCREEN_NEGATIVE。
- 每局新建 learner/Opp，reset both=1；actual seat/first 0 mismatch；worker cluster NOT_IDENTIFIABLE。
- 3,265 new battle_start；global 8,479/8,510；remote OFF；不训练/部署/自动确认。
'''
if '## EXISTING-MODEL-SCREENING-1' not in s:s=s.rstrip()+add+'\n'
p.write_text(s);print('screening docs updated')
