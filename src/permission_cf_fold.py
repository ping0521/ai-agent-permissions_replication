"""Train, calibrate and score LightGCN on a shared replication fold."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from evaluation_utils import calculate_metrics, save_metrics
from permission_cf_only import (
    find_optimal_threshold, load_interaction_data, train_lightgcn,
)


def score_requests(model, data, requests):
    users = requests["userID"].map(data.user2id)
    items = requests["itemID"].map(data.item2id)
    known = users.notna() & items.notna()
    scores = pd.Series(np.nan, index=requests.index)
    user_ids = users[known].astype(int).unique()
    if len(user_ids):
        matrix = model.score(user_ids.tolist(), remove_seen=False)
        positions = {uid: pos for pos, uid in enumerate(user_ids)}
        scores.loc[known] = matrix[
            users[known].map(positions).astype(int), items[known].astype(int)
        ]
    return scores.where(np.isfinite(scores))


def run_fold(fold):
    manifest = pd.read_csv("../data/folds.csv")
    requests = load_interaction_data(include_request_fields=True).merge(
        manifest.rename(columns={"user_id": "userID"}),
        on=["userID", "query_id"], how="outer", validate="many_to_one",
        indicator=True,
    )
    if not requests["_merge"].eq("both").all():
        raise ValueError("Survey and manifest scenario keys differ")

    validation_fold = fold % 5 + 1
    training = requests.loc[
        ~requests["test_fold"].isin([fold, validation_fold]) & requests["rating"].eq(1),
        ["userID", "itemID", "rating"],
    ]
    validation = requests.loc[requests["test_fold"].eq(validation_fold)]
    test = requests.loc[requests["test_fold"].eq(fold)].copy()

    model, data = train_lightgcn(training)
    try:
        validation_scores = score_requests(model, data, validation).dropna()
        validation_labels = validation.loc[validation_scores.index, "rating"]
        if validation_labels.nunique() != 2:
            raise ValueError("Threshold calibration requires scored validation examples of both classes")
        threshold = find_optimal_threshold(validation_labels, validation_scores)
        test["cf_score"] = score_requests(model, data, test)
    finally:
        model.sess.close()

    scored = test.dropna(subset=["cf_score"])
    metrics = calculate_metrics(
        scored["rating"], scored["cf_score"].ge(threshold).astype(int),
        "CF Only (shared fold)", threshold,
    )
    metrics.update(
        fold=fold, validation_fold=validation_fold, n_train_positive=len(training),
        n_validation_scored=len(validation_scores), n_test=len(test),
        n_unscored=len(test) - len(scored), coverage=len(scored) / len(test),
    )
    keys = ["fold", "user_id", "query_id", "receiver", "data_type", "cf_score"]
    output = test.rename(columns={"test_fold": "fold", "userID": "user_id"})
    if output.duplicated(keys[:-1]).any():
        raise ValueError("Duplicate CF request keys")
    results = Path("../results")
    results.mkdir(exist_ok=True)
    output[keys].to_csv(results / f"cf_fold_{fold}_scores.csv", index=False)
    save_metrics(metrics, results / f"cf_fold_{fold}_metrics.json")
    print(metrics)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fold", type=int, choices=range(1, 6), required=True)
    run_fold(parser.parse_args().fold)
