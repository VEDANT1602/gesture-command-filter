"""Plot observations and commands in the test episode where a gesture was missed."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
from core import pinch_ratio

root = Path(__file__).resolve().parent
rows = json.loads((root / "results/decisions.json").read_bytes())
miss = next(row for row in rows if row["filtered"]["missed_gestures"])
episodes = json.loads((root / "data/dataset.json").read_bytes())["episodes"]
frames = next(e["frames"] for e in episodes if e["id"] == miss["id"])
fig, ax = plt.subplots(figsize=(8.4, 3), layout="constrained")
ax.plot([f["time"] for f in frames], [pinch_ratio(f) for f in frames],
        color="#44566c", marker=".", linewidth=.8, label="Observed pinch ratio")
for i, (start, end) in enumerate(miss["gesture_windows"]):
    ax.axvspan(start, end, color="#c2dfd6", alpha=.6, label="Gesture window" if i==0 else None)
for name, label, y, color in [("raw_edges","Raw command",-.05,"#9c5420"),
                               ("filtered","Filtered command",-.11,"#1a6c63")]:
    times = miss[name]["events_seconds"]
    ax.scatter(times, [y]*len(times), color=color, marker="|", s=100, label=label)
ax.set(xlabel="Fixture time (seconds)", ylabel="Pinch ratio", ylim=(-.16,.75))
ax.legend(loc="upper center", ncols=2, fontsize=8)
fig.savefig(root / "docs/missed-gesture.png", dpi=130)
