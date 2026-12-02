"""Generate the shared five-fold manifest from the released survey."""

import csv
import json
import random
from collections import Counter
from pathlib import Path


DATA = Path(__file__).resolve().parents[1] / "data"
SEED = 42
FOLDS = 5
ALLOW = "Yes, always share"
DENY = "No, never share"


def main():
    raw = json.loads((DATA / "user_study.json").read_text(encoding="utf-8"))
    processed = json.loads((DATA / "processed_dataset.json").read_text(encoding="utf-8"))
    users = {}
    for participant in raw:
        scenarios = {}
        for response in participant["task3"]:
            counts = Counter(response.get("answer", {}).values())
            if counts[ALLOW] or counts[DENY]:
                query_id = str(response["id"])
                scenarios.setdefault(query_id, Counter()).update(counts)
        if len(scenarios) >= FOLDS:
            users[participant["uuid"]] = scenarios

    if users.keys() != processed.keys():
        raise ValueError("Eligible survey participants differ from the released filtered roster")

    rows = []
    counts_by_fold = [Counter() for _ in range(FOLDS)]
    rng = random.Random(SEED)
    for user_id, scenarios in sorted(users.items()):
        query_ids = sorted(scenarios)
        rng.shuffle(query_ids)
        for query_id in query_ids:
            fold = len(rows) % FOLDS + 1
            rows.append((user_id, query_id, fold))
            counts_by_fold[fold - 1][ALLOW] += scenarios[query_id][ALLOW]
            counts_by_fold[fold - 1][DENY] += scenarios[query_id][DENY]

    totals = sum(counts_by_fold, Counter())
    if (len(users), totals[ALLOW], totals[DENY]) != (181, 5244, 2319):
        raise ValueError("Survey counts differ from the paper")

    with (DATA / "folds.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("user_id", "query_id", "test_fold"))
        writer.writerows(sorted(rows))

    print(f"{len(users)} users, {len(rows)} scenarios, {totals[ALLOW] + totals[DENY]} decisions")
    for fold, counts in enumerate(counts_by_fold, 1):
        print(f"Fold {fold}: {counts[ALLOW]} allow, {counts[DENY]} deny")


if __name__ == "__main__":
    main()
