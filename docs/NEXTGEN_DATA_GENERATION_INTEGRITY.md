# NEXTGEN DATA GENERATION INTEGRITY

日期：2026-12-13  
范围：NEXTGEN-1A / 1B-A 数据生成路径

## 1. 1A

```text
dev/nextgen1a_run.py
opps = {o: Opp(...)} 创建于 play() 外
128 局复用
```

`mixed2_collect_worker.Opp.deck_request` 不重置 Tracker。

裁决：

```text
DATA_GENERATION_DEFECT_CONFIRMED
```

1A 的 128 局不能作为无污染对手行为/资格证据。

## 2. 1B-A

```text
dev/nextgen1b_collect.py
op = Opp(...) 每个 task 内创建
```

未发现跨局共享 Opp。  
1B 的 3,136 局使用独立采集路径；本阶段没有发现 1A 数据被复用为 1B 训练数据。

```text
DATA_GENERATION_VERIFIED_WITHIN_SCOPE
```

限制：

```text
随机分配完整性未重新验证
对手行为分布未重新估计
终局标签逐局未重算
```

## 3. Q 结果

```text
Q_INCREMENTAL_RULE_VALUE_NOT_SUPPORTED
```

保留。  
1A 污染削弱的是 1A 资格链，不是 1B 的 Q 负结果；  
1B 的 Q 负结果仍可作为该 screen 的证据，但不能推广为所有 action-value 方法。

## 4. 不启动

```text
NEXTGEN-1B-B
不重训 Q
不追加 1B 样本
```

机器可读：

```text
data/historical_eval_reliability_1r/nextgen_generation_audit.json
```
