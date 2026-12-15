# Screwdriving inspection capacity

Habib Hamam · Version 1.0.0

How does a limited inspection queue change the value of measuring head seating in self-tapping screw assembly? This repository contains the analysis code, processed study dataset and results for the corrected s04 reconstruction. It includes an offline replication of the capacity curves and an executable notebook for rebuilding the scores from raw traces.

## Quick start

Use Python 3.12. Download the release source and extract it. In its top-level folder run

    python -m pip install -r requirements.txt
    python reproduce.py

The second command needs no network connection. It checks file hashes, extracts data-results.zip into reproduced/Analysis, reruns the 3,000-replicate workpiece bootstrap and aggregate sensitivity calculations, regenerates vector graphics and compares seven CSV outputs. Rerunning replaces generated files in reproduced/. The reference archive remains unchanged.

## Data and primary outputs

The archive contains 4,307 accepted runs from 2,313 workpieces. The remaining 693 controller rejections in the original 5,000-run scenario are excluded from this secondary screening dataset. The positive outcome denotes a deliberately varied condition, not verified mechanical damage.

- features.npz contains X and run_id. Zero-based column ranges are 0–17 physical descriptors, 18–273 whole-curve torque, 274–337 torque over the last 400 degrees and 338–529 phase-aligned torque.
- all_predictions.csv contains condition labels, workpiece identifiers, outer folds, raw ranking scores and calibrated ranks. Match by run_id. Lower calibrated ranks indicate more unusual observations.
- capacity.csv and selections.csv give the 50 review budgets and individual decisions at four budgets. family_yield.csv gives counts of detected deviations by family. The physical score found 414 versus 420 for basic measurements at 428 reviews, and 1,146 versus 1,043 at 1,290 reviews.
- The other CSV files cover group withholding, control exclusions, action counts, workpiece maxima, descriptors and cost calculations. The notebook contains the fitting and evaluation definitions.

## Rebuild from the source archive

Open PyScrew_DTSA.ipynb in Jupyter and run the cells in order in a separate working directory. The notebook downloads the upstream s04 ZIP and verifies the version-specific MD5. Raw archive SHA-256 is bd8ac6e17b93398d7e40c095e7a991bd360cc0e7ce80154a2e011b640463fb8c. The supplied features can be regenerated after the notebook with

    np.savez_compressed(out/'features.npz', X=X, run_id=df.run_id.to_numpy())

The six-scenario historical benchmark is represented by rounded input summaries in sensitivity.py. The earlier fits and local communication tests are outside the released reconstruction.

## Credit and licensing

Software and notebook code by Habib Hamam, MIT license. The processed dataset and tabular results are distributed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The raw controller archive is hosted separately by the original creators.

Based on N. West and J. Deuse, [Industrial screw driving dataset collection: Time series data for process monitoring and anomaly detection, v1.2.4](https://doi.org/10.5281/zenodo.23853641), scenario s04, CC BY 4.0. Changes include selecting accepted runs, extracting descriptors and interpolated curves, assigning grouped folds, and adding model scores, inspection decisions and aggregate results. No endorsement by the source authors is implied.
