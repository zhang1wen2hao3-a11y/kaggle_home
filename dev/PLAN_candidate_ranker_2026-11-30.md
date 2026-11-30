# Slowking 下一阶段路线（2026-11-30 确认）

## 五条硬结论

1. **1000 局人类数据够做 imitation / ranking，不需要再大量下载才能开始。**
   - 先把现有 1000 局 26c6 用满；
   - top10 缺口是多样性/eval 问题，不是当前 blocker。

2. **先学 candidate ranker，不是 Q。**
   - 输入 `(s, candidate_action)`，输出相对分数；
   - 用人类选择做 positive，其他合法 MAIN 动作做 negative；
   - 先 GBDT LambdaRank / pairwise MLP，不先做 Q/rollout。

3. **MAIN 和 target 分开。**
   - MAIN = 做什么（PLAY/ATTACH/EVOLVE/ABILITY/RETREAT/ATTACK/END）；
   - target = 对谁做（CARD/ENERGY/...）；
   - 不同 head、不同数据、不同评估；
   - beam/search 只对 MAIN；target 用 base 或单独 target head。

4. **用自对弈 / teacher 扩状态。**
   - 人类 replay 只给实际动作，覆盖有限；
   - teacher/自对弈生成 15k–30k 局，覆盖模型会走到的状态；
   - 标签来自环境/teacher，不来自模型 V。

5. **search 要建立在可用 BC policy 上，不是拿 V 硬覆盖。**
   - 先有可用的 BC candidate ranker/policy；
   - 再做 bounded search/beam；
   - 不要用 state V 直接覆盖 base action。

## 立即执行顺序

1. 全量 1000 局人类 26c6，只取 MAIN 单 pick。
2. 构造 candidate 数据：
   - state features；
   - action features；
   - human positive / 其他 negative。
3. 训练 candidate ranker（先 GBDT LambdaRank）。
4. 按 game 切分评估：
   - top1 / top3 / MRR；
   - attack vs play / retreat vs play。
5. 目标：
   - top1 ≥ 75%；
   - attack/play pairwise ≥ 65%。
6. 通过后接 beam/search；target 暂不混入。

## 不要做

- 不要继续用 16% / 28.6% / 44% 的 rollout 标签训练 Q；
- 不要用 state V 直接排序动作；
- 不要把 target 选择混进 MAIN ranker；
- 不要在全帧上跑 Search 调参；
- 不要在 candidate ranker 没通过前开大 beam。

## 参考

- 24th place：人类/leaderboard replay 做 GBDT LambdaRank，自对弈扩数据，MAIN 与其它 select 分开。
- Ketchum：BC policy + search + opponent modeling，sequence-sensitive。
- 本仓库 `dev/rollout_results/README.md`：44% long-horizon rollout 作为下一轮对照基线。
