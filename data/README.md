# Data

No raw ECG data are stored in this archive. The notebook downloads the following PhysioNet databases automatically with the `wfdb` package on its first run.

| Database | PhysioNet identifier | Records used | Lead | Sampling rate |
|---|---|---|---|---|
| MIT-BIH Arrhythmia Database | `mitdb` (doi:10.13026/C2F305) | 44 (paced records 102, 104, 107, 217 removed) | MLII | 360 Hz |
| St Petersburg INCART 12-lead Arrhythmia Database | `incartdb` (doi:10.13026/C2V88N) | 75 records, 32 patients | II | 257 Hz, resampled to 360 Hz |
| MIT-BIH Supraventricular Arrhythmia Database | `svdb` (doi:10.13026/C2V30W) | 78 | ECG1 | 128 Hz, resampled to 360 Hz |

Preparation, applied identically to every database:

- zero-phase fourth-order Butterworth band-pass filter, 0.5 to 40 Hz, per record
- 256-sample window around each annotated R-peak (90 samples before, 166 after), z-scored per beat
- AAMI classes N, S, V and F, with Q beats and beats at record edges removed
- six RR features: the previous, next and local mean intervals and three ratios

Patient grouping: MIT-BIH records 201 and 202 belong to one person. INCART records are grouped by the patient number in each record header (32 patients). SVDB records are treated as separate patients.

`results/data_summary/` lists the beat counts of every record and the grouping used.

Please cite PhysioNet (Goldberger et al., Circulation 2000) and each database as requested on its PhysioNet page.
