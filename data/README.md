# Data

The Yelp Open Dataset is intentionally not included in this repository. The original course
specification also prohibited committing raw data.

Download the dataset from the [official Yelp Open Dataset page](https://www.yelp.com/dataset) and extract these files into
`data/raw/`:

- `yelp_academic_dataset_business.json`
- `yelp_academic_dataset_review.json`
- `yelp_academic_dataset_user.json`
- `yelp_academic_dataset_checkin.json`
- `yelp_academic_dataset_tip.json`

Run `yelp-benchmark prepare-sample` to create a reproducible, relationally coherent 20% sample
under `data/processed/`. Both `raw/` and `processed/` are excluded from Git.
