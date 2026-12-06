# ECG arrhythmia classifier inflation audit

Code and results for the article "Quantifying patient leakage and oversampling inflation in electrocardiogram arrhythmia classifiers: a multi-database audit with strong honest baselines" (submitted to *Intelligence-Based Medicine*).

The study measures how much of a reported ECG beat classification score reflects skill that carries to new patients. It crosses beat-wise and patient-wise splits with three SMOTE practices on three PhysioNet databases, adds strong honest references, a nearest-neighbour mechanism test and cross-database transfer. It reports paired record-level bootstrap statistics.

The GitHub repository holds the code only. The complete archive with all results (about 640 MB) is on Zenodo: [DOI to be added].

## Repository layout

```
ecg-inflation-audit/
  README.md                  this file
  LICENSE                    MIT licence for the code
  CITATION.cff               how to cite this archive
  .zenodo.json               metadata used by Zenodo
  requirements.txt           Python packages
  notebooks/
    ECG_Inflation_Audit.ipynb    the complete pipeline (Run all in Google Colab)
  scripts/
    make_paper_figures.py    rebuilds Figures 1 to 7 of the article from results/tables
    build_release.py         assembles this archive from a finished Colab run
  data/
    README.md                where the databases come from and how they are prepared
  docs/
    results_index.md         which file supports which table and figure of the article
  results/
    REPORT.md                every result table in one readable file
    splits.json              records in every patient-wise split
    tuned_configs.json       tuned configuration chosen on validation records
    tables/                  all result tables as CSV (T01 to T15, all_runs.csv)
    figures/                 notebook figures
    runs/                    per-run test predictions (.npz), run summary (.row.json), training history (.history.json)
    nn/                      1-NN lookup predictions
    cross/                   cross-database predictions
    data_summary/            per-record beat counts and patient grouping
    logs/                    training log
```

## Reproducing the results

1. Open `notebooks/ECG_Inflation_Audit.ipynb` in Google Colab and select a GPU runtime (an NVIDIA T4 is enough).
2. Choose Runtime, then Run all. The notebook mounts Google Drive, downloads the three databases from PhysioNet on the first run and writes everything to `MyDrive/ECG_Inflation_Journal/results/`.
3. The run resumes automatically after a disconnection: run all cells again.
4. The full plan (591 runs) took roughly 15 to 20 GPU hours on a T4.
5. To rebuild the article figures from the tables:

```
pip install -r requirements.txt
python scripts/make_paper_figures.py results paper_figures
```

The analysis cells can be run on the archived `results/` folder without retraining: place the folder at `MyDrive/ECG_Inflation_Journal/results/` and set `RUN_TRAINING = False` in the first cell.

## Data

The MIT-BIH Arrhythmia Database, the St Petersburg INCART 12-lead Arrhythmia Database and the MIT-BIH Supraventricular Arrhythmia Database are publicly available from PhysioNet and are not redistributed here. See `data/README.md`.

## Licences

Code: MIT licence. Result files in `results/`: CC BY 4.0. The source databases remain under their PhysioNet licences.

## Citation

Please cite the article (reference to be added on acceptance) and this archive (DOI to be added).
