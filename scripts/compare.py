"""Baseline keyword overlap vs hybrid matcher on the golden set."""
import json
import math
import re
from pathlib import Path

from matcher.ranking.hybrid_matcher import rank

GOLDEN = Path(__file__).resolve().parents[1] / "eval" / "golden_v1.jsonl"


def words(text):
    return set(re.findall(r"[a-z0-9+#]+", text.lower()))


def baseline_order(job, candidates):
    wanted = words(job["description"])
    return sorted((c["candidate_id"] for c in candidates),
                  key=lambda cid: (-len(wanted & words(next(
                      c["resume_text"] for c in candidates if c["candidate_id"] == cid))), cid))


def precision_at(labels, k=5):
    return sum(label >= 2 for label in labels[:k]) / k


def ndcg_at(labels, k=10):
    def dcg(values):
        return sum((2 ** v - 1) / math.log2(i + 2) for i, v in enumerate(values[:k]))
    best = dcg(sorted(labels, reverse=True))
    return dcg(labels) / best if best else 0.0


def evaluate():
    rows = [json.loads(line) for line in GOLDEN.read_text(encoding="utf-8").splitlines()]
    jobs = {r["job"]["job_id"]: r["job"] for r in rows}
    totals = {"Baseline": [0.0, 0.0], "Hybrid": [0.0, 0.0]}
    for job_id, job in jobs.items():
        group = [r for r in rows if r["job"]["job_id"] == job_id]
        candidates = [r["candidate"] for r in group]
        label = {r["candidate"]["candidate_id"]: r["label"] for r in group}
        orders = {"Baseline": baseline_order(job, candidates),
                  "Hybrid": [r["candidate_id"] for r in rank(job, candidates)]}
        for name, order in orders.items():
            labels = [label[cid] for cid in order]
            totals[name][0] += precision_at(labels) / len(jobs)
            totals[name][1] += ndcg_at(labels) / len(jobs)
    return totals


if __name__ == "__main__":
    print("| Method | Precision@5 | NDCG@10 |\n| --- | --- | --- |")
    for name, (p, n) in evaluate().items():
        print(f"| {name} | {p:.3f} | {n:.3f} |")
