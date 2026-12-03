# Dataset Links

## NSL-KDD

| Item | Details |
|------|---------|
| Source | [University of New Brunswick](https://www.unb.ca/cic/datasets/nsl.html) |
| Format | CSV (train + test splits) |
| Size | ~1 MB |
| Features | 41 original features → 42 after one-hot encoding |
| Usage | Edge tier (d=42), Shadow tier (surrogate training + attacks) |

The NSL-KDD dataset is loaded directly from CSV at runtime by the shadow tier
training and attack scripts.

## UNSW-NB15

| Item | Details |
|------|---------|
| Source | [UNSW Canberra](https://research.unsw.edu.au/projects/unsw-nb15-dataset) |
| Format | CSV (multiple parts) |
| Size | ~100 MB |
| Features | Mapped to shared 12-dim overlap space for MCU tier |
| Usage | MCU tier (INT8 specialists, gate, baselines) |

Preprocessing pipeline: `mcu/scripts/map_features.py` →
`mcu/scripts/unify_categoricals.py` → `mcu/scripts/fit_unified_scaler.py` →
`mcu/scripts/downselect_dims.py`.

## Feature Overlap Space

The MCU tier operates on a **shared 12-dimensional overlap space** mapped from
both NSL-KDD and UNSW-NB15 features. This mapping preserves the Edge tier's
`d=42` semantic structure at MCU scale (`d=12`).

The dimension selection is performed by `mcu/scripts/downselect_dims.py` using
a structure-probe surrogate to retain the most discriminative dimensions.

## Data Not Shipped

Raw datasets are not included in the artifact to comply with size limits. They
are freely available from the sources above. The MCU pipeline scripts implement
the full preprocessing pipeline from raw data to the shared overlap space.
