# Slowking rollout 标签实验记录（2026-11-30）

## 结论先行

**下次真人帧训练完成后，从 44% 的 long-horizon rollout 基线开始，不要从 16% 的 explicit-reward 版本开始。**

44% 仍然低于 50%，不能直接训练 Q；但它已经是目前最高的 attack-vs-play 方向，适合作为下一轮对照基线。

## 数据

- 人类 26c6 replay：20 局
- 关键状态：attack + play 同时可用的 50 个状态
- 每个状态：base/human/attack/play 动作
- 标签：`(file, step, seat, action, type, q)`

## 三种 rollout 结果

| 方法 | 状态/配对 | attack 高于 play | PLAY mean Q | ATTACK mean Q | 文件 |
|---|---:|---:|---:|---:|---|
| leaf V（短） | 98 对 | **28.6%** | — | — | `pair_labels_short.jsonl` |
| long horizon V（30，跑过对手） | 50 对 | **44.0%** | 0.906 | 0.888 | `long_labels_44pct.jsonl` |
| explicit reward（prize+攻击+terminal） | 50 对 | **16.0%** | 0.945 | 0.936 | `reward_labels.jsonl` |

短 leaf V 详细：284 标签，PLAY mean 0.632，ATTACK mean 0.487。

## 失败原因

1. continuation policy 用 base，base 不会打攻击后的 loop；
2. 短 horizon / leaf V 低估攻击；
3. explicit reward 饱和，prize diff 区分不开；
4. 单次 rollout 方差大；
5. 不是“模拟最终结果”就等于客观 counterfactual。

## 下次直接接 44% 的方法

脚本：

```text
dev/rollout_pairs_long.py
```

运行参数：

```bash
ROLL_HORIZON=30
ROLL_STATES=50
```

逻辑：

```text
attack/play 状态
→ SearchStep(action)
→ 跑过对手/下一回合
→ _rollout horizon=30, stop_turn=None
→ q
```

对应标签：

```text
dev/rollout_results/long_labels_44pct.jsonl
```

## 真人帧训练完后要做

1. 用训练后的 policy 替换 base，作为 continuation policy；
2. 保持同一批 50 个 attack/play 状态；
3. 重跑 long rollout；
4. 目标：
   - `Q(attack) > Q(play)` ≥ 60–70%；
   - 再看 pairwise accuracy / calibration；
5. 通过后才训练 Q / 开 beam。

## 不要做

- 不要用 16% 的 explicit-reward 标签训练 Q；
- 不要用 28.6% 的短 leaf V 标签训练 Q；
- 不要把 rollout 的 q 当真实 counterfactual。

## 产物

```text
dev/rollout_results/
  pair_labels_short.jsonl
  long_labels_44pct.jsonl
  reward_labels.jsonl
```

脚本：

```text
dev/rollout_pairs.py
dev/rollout_pairs_long.py
dev/rollout_reward.py
dev/rollout_pilot.py
```
