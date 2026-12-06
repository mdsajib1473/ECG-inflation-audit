# Where each result in the article comes from

Table numbers refer to the article. S numbers refer to its Supplementary Material.

| Article item | Content | File in `results/` |
|---|---|---|
| Table 1 | Databases and main patient-wise split | `tables/T01_datasets.csv`, `tables/T02_patient_splits.csv`, `splits.json` |
| Table 3, Figures 2 and 3 | Paired split and SMOTE effects, SMOTE gain decomposition | `tables/T03_effects.csv` |
| Section 3.1, Supplementary S6 | Gap by model | `tables/T04_gap_by_model.csv` |
| Section 3.2 | SMOTE exposure | `tables/T13_exposure.csv` |
| Table 4, Figure 4 | Strong honest references | `tables/T14_strong_references.csv`, `tables/T15_tuning_grid.csv`, `tuned_configs.json` |
| Figure 5 | 1-NN lookup | `tables/T08_nn_lookup.csv`, `nn/` |
| Table 5, Figure 7 | Cross-database transfer | `tables/T09_cross_database.csv`, `tables/T10_cross_paired.csv`, `cross/` |
| Table S3 | Always-N baseline | `tables/T05_always_N.csv` |
| Table S4 | Robustness to patient-wise split | `tables/T07_alt_splits.csv`, `tables/T07b_alt_split_range.csv` |
| Figure 6, Table S5 | Per-class results and AUROC | `tables/T06_per_class.csv` |
| Table S6 | RR features | `tables/T11_rr.csv` |
| Supplementary S6 | Test-set epoch selection | `tables/T12_peeking.csv` |
| All | Every run with its settings and scores | `tables/all_runs.csv`, `runs/` |

Each `runs/*.npz` file holds, for one run, the test record index (`rec`), true class (`y`), predicted class (`pred`), class probabilities (`prob`, order N, S, V, F), a synthetic-beat flag (`syn`) and the beat index (`beat`, -1 for synthetic beats). Run names follow `database__model__cell__split__seed`.
