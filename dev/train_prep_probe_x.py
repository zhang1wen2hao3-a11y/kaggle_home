import json

import numpy as np
import torch
import torch.nn as nn

z = np.load("data/bc_26c6_top.npz")
X = np.memmap("data/bc_26c6_top.f32", dtype=np.float32, mode="r", shape=(len(z["y"]), 10944))
lab = {}
for line in open("data/26c6_prep_labels_human.jsonl", encoding="utf-8"):
    r = json.loads(line)
    lab[(r["file"], int(r["step"]), int(r["seat"]))] = float(r["attack_2"])
keys = list(zip(z["src_file"], z["step"].astype(int), z["seat"].astype(int)))
y = np.array([lab.get(k, -1) for k in keys], np.float32)
ok = y >= 0
idx = np.where(ok)[0]
y = y[idx]
files = np.array([k[0] for k in keys])[idx]
uf = sorted(set(files.tolist()))
rng = np.random.default_rng(0)
rng.shuffle(uf)
val = set(uf[: max(1, len(uf) // 5)])
tr = np.array([i for i, f in zip(idx, files) if f not in val])
va = np.array([i for i, f in zip(idx, files) if f in val])
print("frames", len(idx), "train", len(tr), "val", len(va), "pos", float(y.mean()))
net = nn.Sequential(nn.Linear(10944, 64), nn.ReLU(), nn.Linear(64, 1))
opt = torch.optim.Adam(net.parameters(), lr=1e-4)
pos = float(y.mean())
w = torch.tensor([(1 - pos) / max(pos, 1e-6)])
for ep in range(8):
    perm = np.random.permutation(len(tr))
    for i in range(0, len(tr), 1024):
        sel = tr[perm[i:i + 1024]]
        xb = torch.from_numpy(np.asarray(X[np.sort(sel)]))
        yb = torch.from_numpy(y[np.sort(sel)])
        loss = nn.functional.binary_cross_entropy_with_logits(net(xb).squeeze(1), yb, pos_weight=w)
        opt.zero_grad(); loss.backward(); opt.step()
    print("epoch", ep + 1, flush=True)


def pred(ix):
    out = []
    with torch.no_grad():
        for i in range(0, len(ix), 2048):
            out.append(torch.sigmoid(net(torch.from_numpy(np.asarray(X[np.sort(ix[i:i + 2048])]))).squeeze(1)).numpy())
    return np.concatenate(out)


def auc(yy, p):
    o = np.argsort(p); yy = yy[o]; r = np.arange(1, len(yy) + 1)
    npos = yy.sum(); nneg = len(yy) - npos
    return float((r[yy == 1].sum() - npos * (npos + 1) / 2) / max(npos * nneg, 1))


p = pred(va)
print("val_auc", f"{auc(y[va], p):.3f}")
