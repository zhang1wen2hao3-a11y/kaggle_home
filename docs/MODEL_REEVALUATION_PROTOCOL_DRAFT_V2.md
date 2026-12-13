# MODEL REEVALUATION PROTOCOL DRAFT V2

日期：2026-12-13  
状态：**NO CANDIDATE / NOT AUTHORIZED / NOT EXECUTED**

## 结论

E01/E02 恢复后没有模型达到重新评价的优先级门槛：

```text
PPO-FORMAL        INCONCLUSIVE
PPO-DETACHED      INCONCLUSIVE, +3pp not met
P6                INCONCLUSIVE, lifecycle gap
KT01              no valid gameplay
```

因此不设计具体对局预算，不启动新评价。

## 如果未来重新开启

必须：

- 固定 checkpoint，不以 seed 最高值选择；
- 独立游戏，不宣称真配对；
- 4 对手 × 4 seat/first cells；
- Base 为同卡组固定 reference；
- 主要指标 cell-equal score difference；
- 先冻结 +1/+2/+3/+5pp 的样本量与停止规则；
- 筛选和确认数据分离；
- 多重比较校正；
- 运行前做 V1/适配器资格。

## 为什么当前不做

```text
没有独立正效应
没有明确信息价值
没有需要解决的模型选择歧义
```

重新评价已有模型不能把 `INCONCLUSIVE` 变成 positive；  
重新训练也不被本阶段授权。

不自动执行。
