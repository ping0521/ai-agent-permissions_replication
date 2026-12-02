# Results Directory

Output files from the three permission prediction methods.

## Files

### CF Only (Collaborative Filtering)
- `cf_only_predictions.json` - Test predictions with ground truth
- `cf_only_metrics.json` - Performance metrics
- `cf_scores.csv` - CF scores for all user-query pairs (required by IC+CF)

### IC Only (In-Context Learning)
- `ic_only_predictions.json` - LLM predictions with ground truth
- `ic_only_metrics.json` - Performance metrics

### IC+CF (Hybrid Approach)
- `ic_cf_predictions.json` - LLM predictions with CF context
- `ic_cf_metrics.json` - Performance metrics

## Metrics Format

Each metrics file contains:
- `method` - Method name
- `accuracy`, `precision`, `recall`, `f1` - Performance metrics
- `fpr`, `fnr` - False positive/negative rates
- `n_predictions` - Number of predictions

## Usage

From the `src/` directory:

```bash
# 1. Generate CF-only results (required first for IC+CF)
python permission_cf_only.py

# 2. Generate IC-only results
python permission_ic_only.py

# 3. Generate IC+CF results (requires cf_scores.csv)
python permission_ic_cf.py
```

All results are automatically saved to this directory.

## Shared fold CF and IC+CF prompt check

Run from `src/` using the project's virtual environment:

```powershell
$env:PYTHONUTF8 = '1'
python permission_cf_only.py 2>&1 | Tee-Object ../results/cf_original.log
python permission_cf_fold.py --fold 1
python permission_ic_cf.py --preview-prompt ../results/cf_fold_1_scores.csv P129 ../results/ic_cf_fold_1_P129_prompt.txt
```

The original CF script uses one 80/20 interaction split and selects its
threshold on the test labels. The shared-fold script trains the same LightGCN
configuration on positive decisions in folds 3–5, calibrates the threshold by
minimizing the FPR/FNR gap on fold 2, and reports test metrics on fold 1.
It runs without periodic evaluation during training. For other test folds,
the next fold cyclically serves as validation.

`cf_fold_1_scores.csv` has one row per binary test decision. Join on
`fold,user_id,query_id,receiver,data_type`. Receiver and data type preserve
the survey request wording. A blank `cf_score` means the training graph
could not score that request. `cf_fold_1_metrics.json` reports coverage and
computes the classification metrics over the scored requests.

The prompt preview checks the participant's CSV keys against the held-out
survey requests and captures the prompt at the inference boundary locally.
The hybrid formatter uses the five highest available scores for that
participant and uses the receiver and data type from each CSV row.
