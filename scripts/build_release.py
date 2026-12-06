import os
import glob
import shutil
import zipfile
import datetime

PROJECT = os.environ.get("IAUDIT_ROOT", "/content/drive/MyDrive/ECG_Inflation_Journal")
RES = f"{PROJECT}/results"
CODE_ZIP = f"{PROJECT}/ecg-inflation-audit-code.zip"
INCLUDE_CROSS = True
INCLUDE_MODELS = False
STAGE = "/content/release" if os.path.isdir("/content") else f"{PROJECT}/_release_stage"
OUT_ZIP = f"{PROJECT}/ecg-inflation-audit-release.zip"

root = f"{STAGE}/ecg-inflation-audit"
shutil.rmtree(STAGE, ignore_errors=True)
os.makedirs(root)
if os.path.exists(CODE_ZIP):
    with zipfile.ZipFile(CODE_ZIP) as z:
        z.extractall(STAGE)
else:
    print("Code zip not found; building a results-only release.")

out = f"{root}/results"
os.makedirs(out, exist_ok=True)
for f in ["REPORT.md", "splits.json", "tuned_configs.json", "incart_patient_groups_v2.flag"]:
    if os.path.exists(f"{RES}/{f}"):
        shutil.copy2(f"{RES}/{f}", out)
for sub in ["tables", "figures", "nn"] + (["cross"] if INCLUDE_CROSS else []) + (["models"] if INCLUDE_MODELS else []):
    if os.path.isdir(f"{RES}/{sub}"):
        shutil.copytree(f"{RES}/{sub}", f"{out}/{sub}", dirs_exist_ok=True)
os.makedirs(f"{out}/runs", exist_ok=True)
for f in glob.glob(f"{RES}/runs/*"):
    if f.endswith((".npz", ".row.json", ".history.json")):
        shutil.copy2(f, f"{out}/runs/")
if os.path.exists(f"{RES}/logs/run_log.txt"):
    os.makedirs(f"{out}/logs", exist_ok=True)
    shutil.copy2(f"{RES}/logs/run_log.txt", f"{out}/logs/")
os.makedirs(f"{out}/data_summary", exist_ok=True)
for f in glob.glob(f"{PROJECT}/data/prepared/*_meta.json") + glob.glob(f"{PROJECT}/data/prepared/*_RECORDS.txt"):
    shutil.copy2(f, f"{out}/data_summary/")

n = sum(len(fs) for _, _, fs in os.walk(root))
with zipfile.ZipFile(OUT_ZIP, "w", zipfile.ZIP_DEFLATED) as z:
    for d, _, fs in os.walk(root):
        for f in fs:
            p = os.path.join(d, f)
            z.write(p, os.path.relpath(p, STAGE))
print(f"{datetime.datetime.now():%Y-%m-%d %H:%M} wrote {OUT_ZIP}: {n} files, {os.path.getsize(OUT_ZIP) / 1e6:.1f} MB")
