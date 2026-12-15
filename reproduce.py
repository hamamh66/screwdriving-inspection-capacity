"""Validate and rerun the packaged monitoring study without a network connection."""
from pathlib import Path
import hashlib, shutil, sys, subprocess, zipfile
import pandas as pd
import numpy as np
base=Path(__file__).resolve().parent
for line in (base/'SHA256SUMS').read_text().splitlines():
    digest,fn=line.split(maxsplit=1)
    assert hashlib.sha256((base/fn).read_bytes()).hexdigest()==digest,fn
root=base/'reproduced'
work=root/'Analysis'
for folder in (work,root/'Figures',root/'Submission'):
    folder.mkdir(exist_ok=True,parents=True)
with zipfile.ZipFile(base/'data-results.zip') as archive:
    assert all(s.startswith('s04_results/') and '..' not in s.split('/') for s in archive.namelist())
    archive.extractall(work)
D=work/'s04_results'
p=pd.read_csv(D/'all_predictions.csv')
x=np.load(D/'features.npz')
assert x['X'].shape==(4307,530) and np.array_equal(x['run_id'],p.run_id)
assert p.workpiece_id.nunique()==2313 and p.scenario_condition.eq('faulty').sum()==1978
for script in ('capacity.py','sensitivity.py','figures.py'):
    shutil.copyfile(base/script,work/script)
    subprocess.run([sys.executable,script],cwd=work,check=True)
with zipfile.ZipFile(base/'data-results.zip') as archive:
    for fn in ['capacity','family_yield','selections','seating','policies','alerts','family_bounds']:
        with archive.open('s04_results/'+fn+'.csv') as src:
            expected=pd.read_csv(src)
        dst=D if fn not in ['policies','alerts','family_bounds'] else work
        pd.testing.assert_frame_equal(expected,pd.read_csv(dst/(fn+'.csv')),rtol=1e-8,atol=1e-8)
print('Verified 4307 feature rows and seven regenerated result tables.')
