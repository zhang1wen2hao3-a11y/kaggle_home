# PPO-DETACHED MODEL IDENTITY

日期：2026-12-13  
状态：**PARAMETER_CONTENT_IDENTICAL / FILE_HASH_DIFFERS**

## 1. 正式候选

| seed | candidate | file SHA256 | txn |
|---|---|---|---|
| 20261213 | `seed20261213/seed0_candidate.pt` | `22f013ed47ad9c8396933106fdefe4cde37c19c2df69421ed7614547b6169c7d` | seed20261213-0009 |
| 20261214 | `seed20261214/iter2_model.pt` | `7ccbfe8deeb25dab315ad090daad1ef2d898d77aacf1e1a09b0fd21e46c1f34f` | seed20261214-0010 |
| 20261215 | `seed20261215/seed2_candidate.pt` | `38dd3ec4b815773e7c422db4747d8202b959e9e4b5a2b0e1df3b6c892f261ef0` | seed20261215-0008 |

这与历史报告中的三个 model hash 一致。

## 2. after.pt 比较

每个 after.pt 是：

```text
{
  model: 127 tensors,
  optimizer,
  rng_*,
  policy_version,
  meta
}
```

与对应 candidate 的 127 个 model tensors 比较：

```text
seed20261213: parameter_content_identical = true
seed20261214: parameter_content_identical = true
seed20261215: parameter_content_identical = true
```

参数内容 hash：

```text
20261213  02763d0b4496bb6a483c8d468bfa29c458778c8da7635f04d5e2d1bcc9ab429f
20261214  a13b3f907e58ad9dbac9e0ae5921b222ee1a4321cb86af519b9c1ed1187b53bd
20261215  522c45d1c2364b02351067650af119525d995f9e4df4ec08428c53a3dade23fa
```

## 3. 结论

```text
seed20261213 candidate == txn1/0009 after.pt parameters
seed20261214 candidate == txn1/0010 after.pt parameters
seed20261215 candidate == txn1/0008 after.pt parameters
```

文件 hash 不同是因为 after.pt 封装了 optimizer/RNG/meta，candidate 是纯 model state_dict；  
**参数内容相同**。

因此早先 shortlist 中使用的 `0009_after.pt` 不是正式评价模型文件，但其参数身份可确认与 `seed0_candidate.pt` 一致。  
后续重评应以 `seed0_candidate.pt` 为正式候选，而不是 after.pt。

## 4. 限制

```text
127 keys 全部逐 tensor equal
未执行 forward
未修改权重
```

机器可读：

```text
data/historical_eval_reliability_1r/detached_identity.json
```
