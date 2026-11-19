import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import csv

# Gather success % for each condition, split by own-IP (direct) vs shared
data = {}
with open("live-summary.csv") as f:
    for row in csv.DictReader(f):
        key = f"{row['workload']}-{row['limiter']}"
        data.setdefault(key, {})[row["path"]] = float(row["success_pct"])

conditions = list(data.keys())
direct_vals = [data[c]["direct"] for c in conditions]
shared_vals = [data[c]["shared"] for c in conditions]

x = range(len(conditions))
width = 0.35

plt.figure(figsize=(11, 5))
plt.bar([i - width/2 for i in x], direct_vals, width, label="Own IP")
plt.bar([i + width/2 for i in x], shared_vals, width, label="Shared IP")

plt.ylabel("Legitimate request success %")
plt.title("Shared-IP users lose requests under rate limiting")
plt.xticks(list(x), conditions, rotation=45, ha="right")
plt.ylim(0, 105)
plt.legend()
plt.tight_layout()
plt.savefig("success_chart.png")
print("Saved success_chart.png")
