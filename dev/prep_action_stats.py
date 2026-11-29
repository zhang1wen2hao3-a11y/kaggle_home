import json
from collections import Counter

c = Counter()
for line in open("data/26c6_prep_labels_human.jsonl", encoding="utf-8"):
    r = json.loads(line)
    if not r["prep_avail"]:
        continue
    c["prep_states"] += 1
    key = "taken" if r["prep_taken"] else "not_taken"
    c[key] += 1
    c[key + "_attack1"] += int(r["attack_1"])
    c[key + "_attack_this"] += int(r["attack_this"])
for k in ("prep_states", "taken", "not_taken"):
    print(k, c[k])
for k in ("taken", "not_taken"):
    print(k, "attack_next", f"{c[k+'_attack1']/max(c[k],1)*100:.1f}%", "attack_this", f"{c[k+'_attack_this']/max(c[k],1)*100:.1f}%")
