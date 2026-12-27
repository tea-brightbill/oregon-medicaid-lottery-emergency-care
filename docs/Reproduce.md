# Reproducing Study 10 v1.0

Start at the repository root. Keep one untouched extraction for integrity checks. Use separate working copies for the supplement and for any original data refit. None of the programs needs network access once its inputs and dependencies are available. Use ordinary Python with assertions enabled.

## 1. Checks from released aggregates

```text
python -B verify.py
```

Python 3.12 or later is sufficient. This checks strict membership, the final SHA-256 manifest, both protocol records, preservation of the initial scientific files, Markdown navigation and the original arithmetic. It also calls [verify_caps.py](../verify_caps.py), which directly sums signed threshold terms and covariance entries and approximates t quantiles with a third-order large-sample expansion. Run that program separately to isolate the supplement.

These checks reconstruct estimates, SEs and intervals from the stored primitive coefficients and joint covariance. They cannot assess participant matching or reconstruct original regression scores. Stored R check summaries are validated, but R does not run in this step. To rerun R independently without the NBER archive, use step 2.

## 2. Rebuild the supplement and final reports using aggregates only

Start with an unmodified working copy of this release. The supplementary Python code requires the accepted inputs to match the archived checksums exactly. The original 13 CSVs and five figures must be present. The supplemental program writes only in supplement/results. The R program uses base R. Use the scientific Python interpreter for numerical work and the reporting interpreter for PDF and HTML generation. The command name `python-report` below means the latter interpreter.

```text
python -B code/supplement.py
Rscript --vanilla code/verify_caps.R
python -B verify_caps.py
python -B code/figure_caps.py
python -B code/supplement_summary.py
python-report -B code/report.py
python-report -B code/check_editions.py
```

These commands regenerate three supplementary Python CSVs, the independent R check CSV, the counting-limit figure, the supplementary summary and the final editions. R constructs all values independently before comparing Python rows by key. It can also be run on its own against the shipped outputs in a working copy. For the simultaneous comparisons the tail area on each side is 0.05/24. The original study models, covariates and interval designations remain unchanged.

`code/report.py` is a v1.0 report renderer with release-specific prose and checks. Cross-check any changed inputs against the text. The edition checker compares visible text, table values, PNG pixels, HTML anchors and every displayed cap result. PDF byte identity across software or font versions is not required for numerical agreement.

## 3. Original participant-level analysis (separate, authorized access only)

Read the [NBER conditions and source citation](https://www.nber.org/research/data/oregon-health-insurance-experiment-data) and use the authorized public-use ZIP download. A MyNBER login may be needed. Use HTTPS. Keep the file in a private directory outside the analysis copy. Do not email or commit source files.

The source ZIP used here is 13,056,879 bytes with SHA-256 `7f30dc04b675b2ea7e4e04ec406bc4d8d67311b02cbf7dc086e83c51605fa4f7`. The [source record](../evidence/sources.json) also identifies individual file hashes. The Python loader verifies the distribution and analytical files. A different download may be a revised archive. Document differences and obtain the matching version before claiming exact replication. The owner and time-specific sign-in details are deliberately omitted.

### Refit in another working copy

Reference environments are listed below. Paths to external executables and to the ZIP are supplied by the analyst. Use an existing local environment or install the pinned direct dependencies into isolated environments. The examples use `python` for scientific Python and `python-report` for the reporting interpreter. A single compatible environment can serve both roles. The reference run limited BLAS, OMP, MKL and NumExpr to one thread each.

```text
python -B code/analyze.py "/path/to/oregon_puf.zip"
Rscript --vanilla code/verify.R "/path/to/oregon_puf.zip"
python -B code/figures.py
```

Use the true local path to the ZIP in both commands. Python reads three members directly in memory. R independently extracts only those three tables to the session's local temporary area and uses the foreign package. Keep execution and temporary files on a private machine. Both implementations write aggregate CSVs only to results. Keep protocol and source fingerprints unchanged. Run in order. Abort on an error. This step reproduces the original 13 results CSVs and first five figures. Preserve the accepted aggregates in a different copy for step 2.

No stochastic resampling, random seeds, external callouts, Stata runtime or model training are needed. The model comparisons are deterministic. Linear algebra libraries can cause tiny differences. Recheck numerically using the tolerances in [the protocol](Protocol.md). Regenerated CSV bytes, figure encodings and PDF bytes may vary with software, platform and fonts. Preserve the original manifest for the original files.

For calculations on regenerated aggregates only, run `python -B -c "import verify; verify.effectchecks()"`. The strict original membership check must be run on the untouched copy. The text describes this specific study and includes release-specific observations. The report program deliberately checks key estimates. Review its narrative and confirm values again before using a different data version.

## 4. Runtime record

| Work | Reference software |
|---|---|
| Analysis and figures | 64-bit Python 3.13.17, NumPy 2.5.5, SciPy 1.18.1, pandas 3.1.1, Matplotlib 3.11.2 |
| Second implementation | R 4.3.3, foreign 0.8-86, base R linear algebra |
| Report and comparison | Python 3.12.14, ReportLab 4.4.9, Pillow 13.0.0, pypdf 6.21.4 |
| Optional HTML testing | Node.js 24.24.0, Playwright 1.62.1, local Chrome |
| Development environment | Windows x64, PowerShell, Poppler page inspection |

For the optional automated browser test run `node code/check_html.cjs` where Playwright resolves and Chrome is installed. This test disables network access in each browser context. It checks the HTML report at widths 1366 and 390, its figure tables, keyboard access, navigation, image loading and horizontal page fit. To review manually, open [the HTML report](../report/Study.html), follow the page links, expand each image's numerical table and compare the table with the estimate and interval drawn above it.
