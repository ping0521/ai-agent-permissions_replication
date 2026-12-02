# Data Documentation

Anonymized data from our user study on data-sharing preferences in AI agents.

## Files

### 1. `data_types.csv`
Catalog of 77 data types across categories: Personal, Health, Finance, Location, Smart Home, etc.

### 2. `user_study.json`
Anonymized responses from 203 participants.

**Structure:**
```json
{
  "uuid": "P001",
  "education": "Master's",
  "aiFamiliarity": "4",
  "aiTrust": "3",
  "privacyImportance": "4",
  "concern_domain": ["Finance", "Health & Fitness"],
  "task1": [...],  // App selection
  "task2": [...],  // Data selection
  "task3": [...]   // Permission preferences
}
```

### 3. `processed_dataset.json`
Processed dataset with 181 filtered participants (≥5 "always share" or "never share" decisions).

**Structure:**
```json
{
  "P001": {
    "bio": {...},
    "ai_experience": {...},
    "training": [...]
  }
}
```

## Data Schema

### Shared replication folds (`folds.csv`)

Run `python src/make_folds.py` from the repository root to regenerate the
manifest. It uses seed 42, shuffles the eligible scenarios within each
participant, and assigns them in round-robin order across folds 1–5.

Each row identifies one participant (`user_id`) and one survey scenario
(`query_id`, corresponding to `task3[].id`). Join on both columns. All
permission fields in the same scenario use the same assignment. Only
`Yes, always share` (positive) and `No, never share` (negative) count toward
evaluation. The released filtered participant IDs match the independently
reconstructed roster of users with binary decisions in at least five scenarios.

In run `k`, rows with `test_fold == k` are held out for testing. Use
`test_fold == (k % 5) + 1` for CF threshold validation and fit the threshold
selection model on the other three folds. Build IC-only and IC+CF history
from the same non-test scenarios. The outer five-fold manifest is a new
replication split. The inner validation rule is an additional replication
setting for threshold selection.

Test decision counts by fold:

- Fold 1 — 1,061 allow, 465 deny
- Fold 2 — 970 allow, 447 deny
- Fold 3 — 1,036 allow, 469 deny
- Fold 4 — 1,063 allow, 479 deny
- Fold 5 — 1,114 allow, 459 deny

Total — 181 participants, 2,578 participant-scenario pairs, and 7,563 binary
decisions (5,244 allow and 2,319 deny).

### queries.json (in root directory)

65 study scenarios with ground truth labels.

**Key fields:**
- `query`: User request text
- `domain`: Health, Finance, Shopping, Travel, Work, Entertainment, Social, Smart Home
- `datatype`: List of necessary data types
- `tool1`, `tool2`: Required applications
- `id`: Query identifier (0-64)

### Permission Levels

- `"Yes, always share"` - Grant automatically
- `"Yes, but ask me first"` - Ask before sharing
- `"No, but ask me first"` - Deny but allow override
- `"No, never share"` - Always deny

## User Study

**Participants:** 203 (via Prolific)

**Tasks:**
1. Select apps needed for each query
2. Identify necessary data types
3. Set data-sharing preferences

**Domains:** Health & Fitness, Finance, Shopping, Travel, Work, Entertainment, Social, Smart Home

See `website.pdf` in root for interface screenshots.

## Anonymization

- All Prolific IDs replaced with P001-P203
- No personally identifiable information
