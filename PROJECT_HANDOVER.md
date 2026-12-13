# Project handover

Last updated: 12 December 2026.

Added same-stem Excel companions only for galaxy manifests with more than
100 data rows, excluding the header: nine in PythonScripts and nine in
Dropbox MSc Research. This includes the S4G geometry manifest and the
DR1 all-qualifying detail and summary, each with 166,553 data rows.
Verified saved row counts where available, sample cell values and types,
and text preservation for long identifiers. Removed all 1,424 out-of-scope
companions from the interrupted broader pass, including its empty partial
file. Verified that all 18 newly created companion workbooks meet the rule.
Existing CSVs and pre-existing workbooks were preserved.

Saved `Shoulder_Recognition_Erwin/Objective_1/Objective 1 Work Sequence and
Progress Tracker.docx` in Dropbox research. Preserved all 32 Work Sequence
sentences, six stages and timings from the existing Programme of Work.
Added per-task completion evidence, status and evidence locations,
stage checks and weekly update lines. Statuses reflect saved evidence
reviewed on 11 December. Verified task wording, rendered all six pages
in Word and verified the Dropbox copy by hash.
Added explicit yellow-highlighted outstanding actions for all 29 open
tasks and highlighted the six stage summaries. Preserved task wording
and evidence, checked all six rendered pages and verified the saved copy.

Added Cohen’s kappa in place to the four Erwin Objective 1 Word results
reports, the classifier confusion matrices workbook (12 square matrices),
and the five-galaxy example workbook (live pairwise worked calculation).
Kappa for SRA versus the visual majority is 0.467 on the common 171 rows.
ML reports use mean split kappa versus majority and pooled matched kappa
at 75% training. Verified old content, workbook formulas and kappa values,
rendered the four added Word pages, and verified all six Dropbox copies.

Saved `Erwin bar-profile classification agreement - Peak+Sh and SRA.docx`
in Dropbox research `Shoulder_Recognition_Erwin/Objective_1`. On the 171
galaxies rated by all four, SRA had 88 positive calls versus 53 PE, 56 VPD
and 60 GB. SRA called shoulders on 39 visual-majority Other cases and
missed 7 visual-majority Peak+Sh cases. Used the saved SRA run. Recomputed
from galaxy labels, rendered both Word pages, and verified the saved copy.

Reran the two-class ML experiment as Peak+Shoulders versus Other bar
types, with 62 and 119 usable galaxies. The pilot script now accepts
target and seed options. Ran grouped with seed 20261210 and 20 splits
at each training share. Logistic balanced accuracy was 89.9–91.6% and
forest 90.9–91.8%. Visual reviewers led all matched comparisons.
Saved outputs in research `Shoulder_Recognition_Erwin/Objective_1/bar_profile_ml_grouped`
and `Erwin bar-profile machine learning - two classes.docx` in Objective 1.
Verified held-out predictions and both rendered Word pages.

Added a grouped profile table to `Shoulder_Recognition_Erwin/Objective_1/Erwin
bar-profile classification agreement.docx`. Recomputed from the visual
labels. Peak+Shoulders has 175 matching pairs, 93.1% class agreement and 56
unanimous galaxies. Grouped Other bar types has 343, 96.3% and 112.
Rendered and checked both Word pages and verified the saved copy.

Saved `Shoulder_Recognition_Erwin/Objective_1/Erwin class agreement examples.xlsx`
in Dropbox research. Simplified in place to five example galaxies, three
editable vote columns, one type selector and two calculated results.
The default P+Sh example gives five matching pairs and 62.5% agreement.
Tested the type selector and checked the rendered layout and saved copy.
Column E now calculates the matching pairs for each galaxy, and B10
sums E4:E8. Verified the saved example still totals five pairs and 62.5%.
Column F now shows the per-galaxy denominator, F10 totals it, and F11
shows the votes in matching pairs. B11 divides F11 by F10. Added and
verified a text box explaining both metrics. The default result is 10/16.
Simplified column F to twice the selected type's vote count, assuming
all three votes are filled in. Updated the text box and verified 10/16.

## Euclid supervisor progress report — 8 December 2026

Saved `Euclid/Codex Documentation/Euclid research progress - December 2026.docx`
in the established documentation folder. It summarises Q1 sample construction,
geometry and visual review, foreground masking, the DR1 candidate pilot and the
Spitzer comparisons, with the existing NGC 0986 triptych. Checked key counts
against the Dropbox Euclid manifests and run summaries, and rendered and
visually checked all three pages in Word. No science processing was rerun.
Revised the report throughout into impersonal academic prose at the user's
request. Verified the text contains no first-person pronouns and visually
checked all three revised pages in Word.
Saved a separate two-page `Euclid/Codex Documentation/Euclid research progress - supervisor summary.docx`
with one-sentence points on the Q1 work, DR1 pilot, Spitzer comparison and
next scientific checks. Rendered and visually checked both pages in Word.

Completed the scikit-learn S4G profile pilot in
`Shoulder Recognition Erwin/Run Bar Profile ML Pilot.py`. The script extracts
WCS-corrected three-pixel cuts, resamples log intensity and asymmetry in
units of catalogue bar radius, and predicts a two-of-three PE/VPD/GB vote.
NGC4303 lacked positive profile coverage. Usable samples were 179 for the
four types and 181 with Flat-top and Two-slope grouped into Exp. Logistic
regression, random forest and a majority baseline used identical random
stratified splits per task, 20 at each of 25%, 50% and 75% training.
At 75% training, balanced accuracy was 66.3% logistic and 56.7% forest for
four types, versus 90.3% and 92.0% grouped. Only six Two-slope consensus
labels were available. Saved and verified split scores, held-out predictions,
pooled matrices, coverage and a learning-curve PNG in Dropbox research
`Shoulder_Recognition_Erwin/Objective_1/bar_profile_ml_pilot`. The study
estimates agreement within S4G using catalogue bar geometry. External
validation and a bar-presence classifier remain untested.
Saved the three-page `Shoulder_Recognition_Erwin/Objective_1/Erwin bar-profile
machine learning report.docx` in Dropbox research. Compared each model to
each visual classifier on identical held-out predictions using only the
other two agreeing visual classifiers as the reference. Visual classifiers
scored higher on ordinary and balanced agreement at all three training
fractions on these matched subsets. At 75% training, grouped forest scores
were 93.1–95.3% balanced against 96.7–97.6% visual. Rendered and inspected
all three pages in Word and verified the saved copy by hash.

Completed GB labels were read from the active Erwin classification workbook
(182 entries, including one Unclear). Saved
`Shoulder_Recognition_Erwin/Objective_1/Erwin classifier confusion matrices.xlsx`
under Dropbox research. The workbook has 18 pairwise matrices across separate
profile types, combined Exp family and binary shoulders, with an auditable
galaxy-level input tab. The 182 workbook SRA statuses match the saved
`shoulder_classifications.csv` (11 Too Noisy). No new SRA run was used.
Verified all matrices independently against the source labels and checked
the exported workbook, formulas and Dropbox file hash.
Saved the two-page Word summary `Shoulder_Recognition_Erwin/Objective_1/Erwin
bar-profile classification agreement.docx` alongside the matrices. It reports
pooled class agreement, pairwise and unanimous visual agreement, and the
direction of SRA disagreements. Recomputed counts from the galaxy labels,
rendered both pages in Microsoft Word and verified the Dropbox copy.

Erwin Figures 4–5 comparison identified a plate-scale error in the current
gallery. The manifest builder copies PXSCAL2, which is 1.223284 arcsec/pixel
for 50 of 182 FITS files, including NGC5669 and NGC3319. Linear celestial
WCS gives 0.750 arcsec/pixel in both axes for all 182. The gallery stretches
the cut radii by 1.631 for those 50 while the catalogue bar-end radii stay in
arcseconds. Read-only re-extraction at the WCS scale recovers NGC5669's
roughly 1 mag drop at the bar end and moves NGC3319's steep fall inwards.
NGC0600 already uses 0.750. A one-pixel cut at the published geometry with
an independently estimated sky of 0.086 MJy/sr gives a 3.04–3.14 mag drop
at 40 arcsec, versus 2.38–2.43 in the gallery. Erwin's exact sky-subtracted
FITS for these three examples were not used.

The gallery plotter `Erwin_s4g_image_downloader/plot_s4g_isophote_axes.py`
now takes its scale from the FITS celestial WCS. The right panel compares
the solid blue one-pixel cut with the dotted orange three-pixel average
using the same input image and geometry, alongside dashed bar-end markers.
The left-hand S4G image retains both axes. The geometry manifest and its
downstream consumers still need a separate scale audit. No new sky
subtraction was applied to this cut-width comparison. For the 182
manifest distances, Anderson's 2 kpc simulation strip corresponds to
about 22–162 S4G pixels in the face-on equivalent (median 29).
Replaced all 182 individual PDFs in research `Erwin/isophote_output/individual`
and the combined `s4g_isophote_axes_all.pdf` at their existing paths.
Checked both cut labels and geometry headers on every individual and
combined page, preserved the combined page order, visually checked NGC5669,
NGC3319 and NGC0600, and verified these three PDFs via the live gallery.

Original blind visual classifier located in
`Shoulder Recognition Erwin/Build Bar Profile Visual Gallery.py`, with
Desktop/Laptop BAT launchers. Verified 182 classification workbook rows and
182 individual profile PDFs under research `Erwin/isophote_output/individual`.
The server can reveal prior classifiers and saves to the GB columns by
default. At the user's request, cleared all 182 GB classifications in the
active `Shoulder_Recognition_Erwin/PE_VPD_galaxy_classifications_with_definitions.xlsx`.
GB notes were already empty. Verified all other cells matched and Excel
reopened the workbook. Rebuilt the adjacent HTML gallery with all 182 GB
rows blank and changed the default gallery's browser storage prefix to
avoid reloading previous GB labels. Restart the server and reload the page
if an older instance was open. The picker now offers P&Sh, Exp, Flat-top
(FT), Two-slope (2S), Other Bars, No Bars and Unclear. P&Sh is canonicalized
to Peak+Sh for agreement analysis. Saved GB calls were preserved by hash.
Tested save/reload for all four restored options on a disposable workbook,
refreshed static HTML, and restarted the live gallery on port 8899.
Both BAT launchers use the new Q1-style PowerShell launcher, which
checks the repo and bundled Python environments for openpyxl, waits for
localhost health, and opens the browser only after it connects. Verified
the Desktop BAT and live production gallery on port 8899 with 182 PDFs and
blank GB records. Tested PDF retrieval and each of the three save/reload
paths on a disposable workbook. Regenerated the static HTML gallery.
The Laptop launcher uses the same script but was not run on the laptop.

## Independent Q1 bar geometry on Spitzer — 4 December 2026

Replaced the existing workbook, guide and 182 PNGs in
`Shoulder_Recognition_Erwin/Objective_1/geometry_comparison_20261203`.
There is one workbook and one guide in that folder. Current bar-run evidence
is `q1_bar_geometry.csv` and `Q1 bar profiles/`. The older
`geometry_results.json` and `Profiles/` are inputs for the retained disc and
centre fits. They do not describe the new bar fits.

New runner `Erwin_s4g_image_downloader/compare_spitzer_q1_bars.py` reuses
`Euclid/adaptive_MER_VIS/fit_adaptive_MER_VIS_geometry.py` for fitting,
isophote acceptance and the extracted Q1 plateau selector. Tested the
extracted selector against its original inline form in 100 cases.
Spitzer adapts the target crop, sky and neighbour-mask preparation. Uses
the catalogue centre to locate the galaxy, and image moments for the
starting ellipticity/angle. Published bar PA and radius are comparison
values only. The red bar radius is the last selected plateau ellipse.
The angular half-range uses the selected plateau's shortest axial offsets.
Centre spread is reprojected into the new bar frame.

152 candidates passed (126 A, 26 B), 30 returned no geometry, and 138 have
cross-bar centre spreads. NGC5042 passed A with three isophotes at
6.11–7.67 arcsec, PA 44.22° and half-range 3.36°. The reference radius
is 19.7 arcsec, so the shorter detected plateau needs image review before
adopting it as physical bar length. The same qualification applies to the
other unreviewed candidates. Excel reopened the workbook and recalculated
the paired summaries. Checked workbook values, all linked PNGs, the three
rendered guide pages and all 184 replaced-file hashes.

Regenerated all 182 linked PNGs from the saved Q1 profiles. The middle
panel has a vertical green hatch from zero to the published projected
bar radius, with the original horizontal PA lines and local grey intervals.
The short-lived horizontal PA hatching was removed at the user's correction.
Visually checked NGC5042, verified decoding and links, and matched all
updated PNG hashes in Dropbox.

Compared alternative bar-end rules on the saved Q1 profiles. Of 152 fitted
radii, 47 are >20% short, 24 are less than half the reference, and 37 are
>20% long. Median Q1/reference is 1.045 (1.055 on 142 catalogue-only pairs).
Tested a sustained 10° axial PA departure and first post-plateau minimum
of the 3-point median ellipticity profile after a drop of at least 0.05.
Both used saved accepted isophotes and excluded transitions with adjacent
radii >1.5 times apart. No published size was used by the estimators.
On the 74 galaxies with both indicators, the earlier radius had median
absolute error 8.72 arcsec versus Q1's 4.83 arcsec on the same galaxies.
NGC5042 minimum is 18.98 arcsec (reference 19.7), but its first sustained
PA departure is 9.38 arcsec. NGC0701 improves from 4.75 to 14.74 arcsec
(reference 13.4). These automatic extensions were not adopted. Review
endpoint morphology blind to the reference for the large discrepancies.

Updated the Objective 1 programme and the PNG guide in place. The programme
specifies published geometry for the primary SRA benchmark and labelled
catalogue substitutes. Page 4 of the guide gives the separate 12-galaxy
endpoint review protocol (four short, four long, four close), records both
ends before revealing the reference, and varies radius, PA and centre
separately when checking the SRA. Refreshed the guide figures to show the
published radial hatch. Checked all seven rendered pages and both saved
hashes. The review and SRA sensitivity tests remain to be run.

## Bar cut uncertainty — 4 December 2026

Updated the workbook, Word guide and all 182 linked PNGs under research
`Shoulder_Recognition_Erwin/Objective_1/geometry_comparison_20261203`.
The workbook's Cut uncertainty tab is linked from Geometry comparison and
has 182 verified relative PNG links beside the IDs, frozen with the galaxy
names for horizontal scrolling. Methods and sources defines the SIP flag.
Excel reopened the revised workbook and the uncertainty values matched.
It reports the axial PA half-range and signed limits for 157 fitted bars,
and the cross-bar centre half-span plus cross/along limits for 146 galaxies.
The centre limits are P16–P84 of accepted inner-ellipse offsets in native
FITS pixels. The implemented full-range fallback for 3–4 points was unused.
These are spreads across fitted isophotes. Noise/mask/refit uncertainty
and shoulder sensitivity remain to be tested.

`compare_spitzer_geometry.py --cut-spread-output` reconstructs accepted sets
from the saved radial and targeted profiles, removes duplicated targeted
points when the main CSV repeats them, and checks against saved fit values.
The plots show the PA span and a dotted centre ellipse with a magnified
inset. The ellipse draws the two projected spans without a joint confidence
level. Verified all 182 PNGs decoded, Excel reopened the updated workbook,
all calculation rows and links matched, and all three guide pages rendered
correctly. Verified all 184 Dropbox replacements by hash.
The guide now states that the bar PA band uses 45–85% of the published
projected bar radius. Added NGC5042 as the example of sensitivity to the
outer limit (11.97° half-range across eight isophotes in 8.87–16.75 arcsec).
Visually checked all three revised guide pages and verified the copy by hash.

## Objective 1 Spitzer baseline programme — 3 December 2026

Full-sample geometry comparison saved under research
`Shoulder_Recognition_Erwin/Objective_1/geometry_comparison_20261203`.
`Spitzer geometry comparison.xlsx` links 182 green-reference/red-Photutils
`PNG/` overlays and tabulates sources, measurements and fit diagnostics.
The adjacent `Guide to the Spitzer geometry PNGs.docx` explains all three
panels, line styles, accepted/rejected dots and fit bands using NGC0701 and
NGC0986. Revised the guide to name the sources for each green metric, distinguish
published figure values from catalogue defaults, and identify the sources for
both worked examples. Both revised pages were visually checked and the saved
copy verified by hash.

Added paired difference statistics to the Geometry comparison sheet, with a
jump link at E3 and the summary at X2:AG17. Bar radius labels spell out
arcsec. Centre statistics cover 154 pairs in native FITS pixels, with median
total offset 0.38 px, P95 2.20 px and maximum 3.19 px. Signed x and y shifts
are also summarised. All 63 updated summary cells matched after LibreOffice
recalculation. Column AG reports sample standard
deviations of the signed paired differences, verified against Python and in
the rendered summary. Angular differences are shortest
signed offsets modulo 180°. Compared the fitted bar radius with both the visual
reference and catalogue ellipticity-peak radii. Paired counts are 109 disc PA,
157 bar PA, 120 visual-radius and 108 peak-radius comparisons. Light yellow
flags values strictly above the metric's absolute P95 (22 unique rows).
Rendered the summary and a flagged row, matched all 32 summary values after
LibreOffice recalculation, and verified the original data and 182 PNG links.
Fixed out-of-order worksheet cells that triggered an Excel repair prompt.
Excel 16 saved and reopened the repaired copy in normal mode. Verified the
summary, 182 relative PNG links, frozen panes, and conditional formatting
after the Excel save, then replaced the Dropbox workbook and matched its hash.
Kept the 10 in-sample figure examples from the original a7cd6f5 notebook,
with figure pixel centres separate from the native FITS frame. The public
sources do not identify all 26 bar PA and 35 centre revisions. Green uses
explicitly sourced catalogue values where a paper value is unavailable.
NGC3185 uses labelled FITS CRPIX because Salo's centre is outside the image.

Batch source in `Erwin_s4g_image_downloader/compare_spitzer_geometry.py`.
Used free-centre isophotes, axial PAs, thin-disc inclination and a bracketed
bar ellipticity maximum. Verified that the legacy Salo range fields labelled
`_pix` actually contain arcseconds and used the catalogue units. Retried
sparse PA intervals at seven targeted radii using `--reuse-profiles`.
Results are provisional: 109 disc PAs, 157 bar PAs, 120 peak radii and 154
centres, with all four available for 77 galaxies. No manual masks applied.
The peak radius is a proxy and is compared separately with Herrera-Endoqui's
peak radius and visual bar radius. Review sparse/unstable fits and obtain
the remaining adopted geometry before locking the Objective 1 inputs.

Verified 1,272 catalogue values against cached source tables, 182 IDs
against `scrambled_map.txt`, every comparison value and PNG link, all PNG
files decoding, and worksheet order/formula checks. Inspected all four
workbook tab previews and representative overlays. Workbook builders:
`build_geometry_workbook.mjs` and `finalize_geometry_workbook.py` alongside
the fitter. Keep the XLSX and its PNG folder together to retain relative links.

Verified galaxy list provenance. Local `Erwin_barprofiles_paper_GB_working_copy/data/scrambled_map.txt`
matches all 182 rows and the header of `perwin/barprofiles_paper:data/scrambled_map.txt`
after Windows line-ending normalization (Git blob `1462082aced79b8f0938cb8b1768221de57e34ca`).
Earliest file-history commit is Peter Erwin's `61f0d77` (21 December 2022).
His `a7cd6f5` update added the final mapping row, ID 181 for NGC4535.
Paper Section 3.2 describes randomized IDs for blind PE/VPD classification.
The commit establishes upstream provenance. The paper gives no individual
attribution for running the randomization.

Geometry provenance and two-galaxy Photutils pilot: GitHub `s4gbars_table.dat`
has inclination (header credits Muñoz-Mateos) and bar sizes, with no PA columns.
Erwin et al. Section 2.2 credits Salo for extraction disc geometry and gives
IC0796 disc PA 144° versus Salo's 137°. Herrera-Endoqui measured the visual
bar axis and radius interactively, with ellipticity-peak radii as a separate
proxy. Erwin et al. revised 26 bar PAs. Do not equate the mixed-source local
manifest to adopted paper geometry.

Pilot plots, CSVs and summary: research
`Shoulder_Recognition_Erwin/Objective_1/geometry_pilot_20261203_143840`.
Reused `Euclid/masking_review/masking_core.py:fit_geometry` on NGC0986 and
NGC0701 Spitzer FITS. Fixed catalogue centres, catalogue-seeded free PA and
ellipticity, non-finite pixels masked plus sigma clipping, bar interval
0.45–0.85 and trial disc interval 1.5–2.5 times the catalogue visual bar radius.
Bar PAs 63.3°/63.0° versus 59°/62°. Trial disc PAs 30.4°/48.2° versus
107.6°/44.7°. Visually checked both overlays; NGC0986 twists across the trial
disc interval. Inclinations and peak radii remain provisional. NGC0986 WCS
warned about inconsistent SIP metadata. Plot title 'Approved mask' is inherited
from the reused function; no reviewed foreground mask was used. Next compare
using Salo radial ranges and inspect masks and WCS before expanding the sample.

Word programme saved beside the RPA in research
`Research Programme Approval/Objective 1 Programme of Work.docx`.
Rendered and visually checked all three pages. Verified the saved copy by hash.

Source: research `Research Programme Approval/Gordon_Bowser_RPA_v3_Bare.docx`,
Section 3, Objective 1. Reviewed both `Erwin_*` folders and the adjacent
`Shoulder Recognition Erwin` pipeline. Verified 182 local Spitzer FITS files
and 182 manifest rows. Existing Dropbox `Shoulder_Recognition_Erwin` batch has
88 shoulder, 83 no-shoulder and 11 too-noisy calls. The repository agreement
report gives 48 TP, 7 FN, 39 FP and 76 TN on 170 comparisons against its
historical human reference. Its four-class mode picks the first mode in ties.

Proposed order: audit adopted Erwin geometry and raw PE/VPD/GB labels, freeze
a reproducible default SRA run, compare GB and SRA separately against the same
published references, then tune smoothing/detection/noise on development
galaxies and evaluate once on held-out galaxies. The downloader README flags
26 bar PA, 35 centre and one disc PA revisions that may differ from the
catalogue manifest. The current v0.69 script reads paper input from a separate
Dropbox copy and writes to historical output paths. Give benchmark reruns
explicit pinned inputs and a new run directory before execution.

Screen existing DR1_R2 pairs in research
`Euclid/comparisons/spitzer_peak_shoulders` using linear FITS and bar-footprint
quality checks. All six were selected as shoulder candidates and H has
documented defects. Screen non-shoulder controls separately. Follow with
Spitzer PSF/noise degradation, geometry refit and SRA recovery for the
provisional Objective 3 quality criterion. Save new run evidence under
research `Shoulder_Recognition_Erwin/Objective_1`. This was a planning and
static evidence review. No pipeline rerun, tuning or resolution result yet.

## Working across computers

The user works in VS Code on a desktop PC and a laptop. Codex conversations are
separate on the two machines. This file is the shared project context: read it
before work and update it before finishing. Repository-level `AGENTS.md` makes
this an ongoing instruction.

Git transfers tracked files after commit, push and pull. It does not transfer
Python environments, external scientific images or ignored local results.
The handover and instruction files have been created locally; their creation
does not mean they have been committed or pushed.

## Euclid DR1 ASTRA viability review — 29 November 2026

Reviewed the White paper, Madrid hackathon brochure and intro deck, and Dell
specification in Dropbox. Live Windows inventory confirmed the Ultra 9 285K
(24 cores), about 64 GiB RAM and RTX A1000. A CPU-only pilot is plausible with
the public baseline's NumPy/SciPy/scikit-learn tabular detector. The 89.9 million
source hackathon search used an L4 and archive-mounted mosaics. Full local image
scoring and a native ASTRA review GUI were not established.

Verified public GitHub trees and heads: `Tilanthi/ASTRA_baseline` at
`875329da052a77f6c83e7f375e5e394dad17bd02` (26 Nov), and `Tilanthi/ASTRA` at
`f78e93b7da3366e7086b814ee40bca5dec424c5f` (22 Oct, v14.21 in commit message).
The baseline README identifies the newer private `Tilanthi/ASTRA-dev`.
The public baseline includes `astra_core/tests/test_calibrated_outliers.py`
and the CPU detector. The public trees did not expose the Madrid team workflow
or named Case 6/SDSS reproduction bundles. Exact replication requires the team's
commit, notebook/config, input selection/model and evaluation artefacts.
Proposed first validation is the pinned detector test, followed by a small
tile-stratified Euclid shortlist and blind cutout review against AnomalyMatch.
No checkout, package installation, detector execution or data download performed.

Follow-up: `web3guru888/ASTRA` is a historical copy at `378bb72` (4 April
2026), a commit also visible upstream. Its `RASTI_paper/Example6` preserves
the galaxy discovery notebook and synthetic SDSS-like CSV. Static review
confirmed the notebook uses scikit-learn Isolation Forest with fixed 5%
contamination. No Madrid workflow or GUI surfaced in the public tree.
Use the notebook as a CPU workflow example and the pinned baseline for the
calibrated detector. No notebook or detector was executed.

RPA applicability assessment: ASTRA is a proposed optional CPU-only review
ranking for Objective 4, using profile coverage, geometry changes, and
residuals from the existing masking/refit pipeline. Compare against simple
quality rules on held-out galaxies at equal review effort using injections
and visual verdicts. Keep score-driven review separate from Objective 6
sample eligibility. No RPA changes, implementation or validation performed.

Notebook setup: installed scikit-learn 1.9.1 with uv in the repository-local
Python 3.13 environment at `.venv/Scripts/python.exe`. Verified import and a
CPU IsolationForest fit/predict smoke test. Added ipykernel 7.4.0 with uv
and verified a local Jupyter kernel executed `import sklearn` and printed
1.9.1. Select this interpreter as the VS Code notebook kernel. ASTRA was
not installed.

## Pension Simulator widget warning — 29 November 2026

`Pension_Simulator/app.py` now initializes Ann's contribution mode and other
default-checked controls through session state. The projection and gift year
controls use the same approach for Evelyn presets. Streamlit was logging a full
stack when Ann's checkbox received a default alongside session state.
`Pension_Simulator/tests/test_app.py` verifies startup and preset switching
produce no duplicate-widget-default warning. The 17 app and results-manager
tests passed, and the updated warning regression passed separately.

The stochastic controls now use the calibrated historical standard deviation
shown in the Custom caption when switching back from a zero-volatility run.
Stochastic inputs at zero display a warning and a button to restore that
standard deviation alone. Completed stochastic runs at zero identify their
volatility below the Run button. AppTest verified the default matches the
source and that ten paths diverge in year two after restoring volatility.
The app/results-manager suite passed (17 tests), and three volatility tests
passed after the final change to match the historical value exactly.

## Repository maintenance ZIP reconciliation - 23 November 2026

User requested all ZIPs in laptop research `Repository_maintenance` unpacked,
with source in Git and large/generated outputs in Dropbox. Verified root:
`C:/Users/gordo/Dropbox/Public Documents/UCLAN/MSc Research`.
Desktop research equivalent remains `D:/Dropbox/Public Documents/UCLAN/MSc Research`.

- Reconciled four ZIPs in `Repository_maintenance/H_Codex_archives_2026-11-17/Archives`:
  DR1_All_Qualifying_Manifests, DR1_Manifests, DR1_Barred_Galaxy_Pilot and
  ESA_Source_Extraction_Pilot. All 437 members have exact SHA256-verified unpacked
  destinations: 420 identical existing files reused, 17 historical variants
  extracted separately. CRC/path validation passed. The four original ZIPs were
  subsequently deleted at the user's explicit request (details below).
- Current DR1 builders, notebook, requirements and guides stay in
  `Euclid/DR1/barred_galaxy_pilot` and its `full_manifest` subfolder. Full-table
  outputs/evidence were already present in the matching Dropbox location and
  byte-identical to the ZIPs; no large duplicate tables were created.
- Moved all 243 generated pilot files (14,694,822 bytes) to research
  `Euclid/DR1/barred_galaxy_pilot`: gallery, benchmark/review CSVs, original hashes,
  preview_results and query_evidence. Each destination hash matched before source
  removal; source removal and all destination hashes rechecked. All 200 gallery
  links resolve; all 100 individual PNGs retained. Ignore rules and current guides
  now reflect these locations. Git shows source-tree deletions for these moved
  outputs; this is intentional, not lost research data.
- Preserved three historical DR1 guides under source `archive_imports`; three
  older ESA Python files under
  `Euclid/Q1/datalabs_MER_VIS/source_extraction_pilot/archive_imports/ESA_Source_Extraction_Pilot`.
  Active code was not replaced; ESA pilot belongs to Q1, not DR1. Ten historical
  CSV variants (line-ending differences only) and one different checksum manifest
  stay in Dropbox `archive_imports` beside their data. READMEs mark historical code.
- Exact member/source/destination hashes and archive hashes:
  research `Repository_maintenance/2026-11-23_archive_import/import_manifest.json`.
  Maintenance audit JSONs, Word pre-edit backups and Git bundle remain in their
  original maintenance folders. Source helper `tools/import_research_archives.py`
  defaults to read-only; explicit `--research-root`, optional `--apply`.
- Validation: all 437 member hashes, 243 relocation hashes/absent old copies,
  four unchanged ZIP hashes, 200 gallery links, 100 PNGs, ten newline-only CSV
  comparisons and 13 Python syntax parses passed; `git diff --check` passed.
  No science processing, catalogue query, runtime revalidation or package install.
  No commit/push performed; Dropbox sync completion unverified. Commit/push these
  source/docs/deletion changes when authorized, then pull on the other computer.

User subsequently requested deletion of the extracted ZIPs. Rechecked all 437
saved member hashes and all four ZIP hashes, then deleted the four named archives
on 23 November 2026 (271,839,407 bytes). Verified their absence; extracted files,
other maintenance records and Git bundle retained. Deletion audit:
research `Repository_maintenance/2026-11-23_archive_import/deleted_verified_zips.json`.
The one-time ZIP importer now requires the original archives to rerun; the saved
import manifest is the inventory of the unpacked files. Dropbox sync completion
remains unverified.

This supersedes older statements below that the 100-object gallery/results
remain in the repository; the full current storage guide is
`Euclid/Codex Documentation/Git_Storage_Guide.md`.

## Active project: Euclid foreground masking and bar analysis

RPA wording revised on 28 November 2026 in research
`Research Programme Approval/Gordon Bowser RPA v2 - masking objective revised.docx`.
Objective 4 now proposes automated MER segmentation screening at survey scale,
pilot tests of SEP and MTObjects with contaminant injection, and acceptance
criteria based on residual contamination, bar coverage and shoulder recovery.
Original proposal retained. Verified the edit is confined to the masking
paragraph and visually checked page 11 from a Word PDF export.
Follow-up clean copy `Research Programme Approval/Gordon Bowser RPA v2 - research plan updated.docx`
updates the page 16 Gantt chart for automated masking and profiles, the masking
pilot, and mask/profile quality checks. Accepted the existing timeline replacement
revision and retained the schedule dates. Verified the rendered page 16 in Word.
Reviewed the three embedded Mark Norris comments and his email against the
user-named `Gordon Bowser RPA v2.docx`. One-page response in research
`Research Programme Approval/RPA response to Mark Norris.docx` records all six
items and page evidence. The three embedded comments are addressed in Objective
1. Figure 1 lacks a separate non-shouldered comparison, and Section 2 could
align its resolution wording more explicitly with RQ2's stretch status.
Visually verified both proposal figures and the response document from Word
exports. No proposal edits made during this review.

Code and user instructions: `Euclid/masking_review/README.md`.
Launch: `Euclid/masking_review/Start Euclid Masking.cmd`.
Main implementation: `masking_core.py`, `reviewer.py`, `deprojection.py`,
`app.js`, `index.html` and `style.css` in that folder.

The workflow is: review foreground masks, accept a mask, independently refit
disc/bar geometry using that mask, deproject the image, then inspect bar-axis
intensity profiles. Original science images and adopted measurements are preserved.

### Agreed behavior and implemented features

- MTO processes the rectangular **Fit galaxy** area at native resolution. The
  user explicitly removed the red area-boundary feature. Display zoom and pan
  do not change the processing crop.
- No galaxy/bar protection region: any segmentation label, including the centre,
  can be masked. Foreground objects can project onto the bar and disc.
- Original + galaxy residual detection adds a second MTO pass on a smoothed-model
  residual. Compact detections inside the galaxy require visual review because
  they may be intrinsic structure. Move alone did not separate the two projected
  sources in test object `-599118107493216367`.
- The projected-source preset loads parameters; Run MTO applies them. Consult the
  current README/UI/code for exact values rather than older chat settings.
- PixInsight-style AutoSTF and gamma affect display only. Bar/disc ellipse overlays
  default to Off. Zoom/pan also apply to all five Move comparison images.
- Deprojection defaults to geometry from the latest masked refit matching the
  accepted mask. Masks propagate through resampling; masked science stays missing.
- Bar major/minor profiles show both sides on signed arcsecond coordinates,
  centred at zero. Mask intersections are highlighted and missing intervals are
  not bridged. A standalone graph resembles the earlier Spitzer presentation.
- Products include `deprojected_bar_aligned.fits`, `bar_profiles.csv`,
  `bar_profile.png` and `bar_axis_profiles.png`, with provenance JSON.

### Validation and cautions

Previous development recorded 20 passing Python tests, passing Node UI tests and
native integration validation. These were not rerun during this handover update.
Node tests use mocked DOM/canvas; browser automation did not establish a full
visual browser verification.

For test object `-599118107493216367`, the chosen disc interval was inside the
bar interval. The app warns about this; the physical interval assignments still
need scientific review. Do not treat numerical fit success as scientific approval.

### Laptop setup

- Install scientific packages from `Euclid/masking_review/requirements.txt` into
  a suitable Python environment. The launcher falls back to root `.venv`.
- The desktop's root `mtobjects` checkout is not Git-tracked. Transfer/install it
  and its Windows-compatible compiled libraries separately. `MTOBJECTS_ROOT` and
  `MTOBJECTS_DLL_DIR` are supported; Windows Python cannot load WSL libraries.
- FITS images live outside Git. Supply `-FitsDir` to the PowerShell launcher if
  the laptop uses another location.
- `Euclid/masking_review/saved_reviews/` and `dependencies/` are ignored by Git.
  Transfer accepted masks/results separately if continuing existing work.
- Laptop execution has not yet been verified. Check dependencies, MTO loading,
  image access and a complete mask/refit/deprojection run there.
- The previous desktop URL was `http://127.0.0.1:57545/`; use the URL printed by
  the launcher. A localhost URL refers to the computer on which it is opened.

## Spitzer / Euclid comparison findings

The actual used Spitzer library has 182 galaxies. Crossmatching it with the
current 2,777-object Euclid selection found no matches within 60 arcsec. A public
Q1 VIS science-mosaic footprint query found no coverage of those 182 centres;
a positive control succeeded. This does not establish absence from all Euclid
releases or all Spitzer observations.

Script: `Euclid/Q1/compare_spitzer_q1_overlap.py`.
Report: `Euclid/comparisons/spitzer_q1_20261029/README.md`.

Existing local images permit comparisons for **NGC1255, NGC1436 and NGC1512**:

- Original Euclid VIS: `D:\Dropbox\Public Documents\UCLAN\MSc Research\Euclid\Euclid Sample Data\bars\`
  (`NGC1255.fits`, `NGC1436.fits`, `NGC1512.fits`).
- Extracted observed/previously aligned images:
  `D:\Dropbox\Public Documents\UCLAN\MSc Research\Euclid\Clean_Galaxy_Output\`.
- Spitzer originals:
  `D:\Dropbox\Public Documents\UCLAN\MSc Research\Erwin\s4g_images_36um\`
  (`<name>.phot.1.fits`).
- Current Q1 cutouts:
  `D:\Dropbox\Public Documents\UCLAN\MSc Research\Euclid\Euclid_MER_VIS_cutouts\`.

The release of the three local Euclid comparison images was not established.
Their existing bar-aligned outputs used Spitzer geometry, so they cannot
independently validate agreement in ellipticity or PA. Fit the observed images
independently in each band before comparing geometry; account for different PSFs,
apertures and wavelengths when comparing profiles.

## Peak & Shoulders Spitzer–Euclid comparisons — 28 November 2026

12 December 2026 stages 1–2. Ran `Euclid/comparisons/prepare_dr1_bars.py`
with Dropbox MSc Research root as argument. In research
`Euclid/comparisons/spitzer_peak_shoulders/projected_geometry` checked
`master_geometry.csv` (6), `centre_and_end_checks.csv` (18) and visually
reviewed six PNGs. Zero-based pixels, PA east of north, provisional 2.25″
full projected width in original run only. No background changes, masks or defect analysis.
All 36 ends in frame, 95–105% radius strips fully finite/nonzero except
NGC1291 H minus end. Compared 4″/9″ rotational symmetry fits (accept
spread ≤0.5″ and displacement ≤1.5″). NGC1808 VIS unstable even at
12–35″, transferred Spitzer centre to VIS and H. Other H centres from
VIS except NGC4133 surrounding light. Spitzer SIP retained despite absent
CTYPE suffix, sensitivity up to 0.85″ at NGC1808. Check before precision work.
In `Shoulder_Recognition_Erwin/Objective_1/geometry_comparison_20261203/geometry_results.json`
all six have catalogue disc PA, Salo ellipticity, projected bar PA and radius,
but null ref_inc. Thin-disc inclinations provisional.

12 December stages 3–4 (historical fixed angular width). Ran `Euclid/comparisons/extract_dr1_bars.py`
with research root and --measure then without flag. Research
`Euclid/comparisons/spitzer_peak_shoulders/projected_profiles` contains
README, comparison.png, six individual PNGs, bar_profiles.csv (11,342
rows checked for means, matched grids and Spitzer/VIS completeness),
compact_sources.csv, resolution_checks.csv and shape_comparison.csv.
Reviewed plots. All six VIS/Spitzer pairs complete through Rbar. H has no
valid centres, keep segments diagnostic only. Gaussian 3″ target, 0.75″
matched spacing, measured Spitzer/VIS cores 2.976–3.033″ using tuning
sources (only one NGC4133 VIS check). Wings and noise unmatched.
Normalisation by each 0.5–0.9 Rbar median anchors shape comparisons.
Replaced all seven single-sided plots via --plots-only with signed
profiles from −1.2 to +1.2 Rbar. Verified PNG integrity, one centre per
curve and visually checked comparison.png. CSVs retain folded statistics.
Replotted all seven PNGs at native resolution only with --plots-only.
Verified PNG integrity, zero Gaussian smoothing in 18 native records,
0.75″ Spitzer and 0.10″ Euclid sampling. native_profiles.csv contains
9,548 rows. Original 2.25″ aperture retained. shape_comparison.csv
still describes the historical matched run. No Stage 5 SRA run yet.
H arc investigation. All six selected H FITS have exact zero at rounded
adopted centre. Algebraic circles fitted to largest connected zero regions
within ±5.5″ of centre give radii 102.1″ (NGC0986), 100.8″ (NGC1350)
and 105.3″ (NGC1640). Consistent with Jahnke et al. 2025 §5.3.5
wheel ghosts (102″), extrapolating stars to nuclei. Polenta et al.
arXiv:2611.16119 p11 says no dedicated DR1 arc masking. Zero-fill
mechanism unconfirmed pending RMS and exposure DQ checks.
Saved `Spitzer and Euclid - Native bar profiles.pdf` in projected_profiles.
Verified seven A4 pages and reviewed rendered thumbnails, comparison first
then the six individual native plots in ascending NGC order.

12 December. Ran `Euclid/comparisons/vis_y_j.py` against research
`Euclid/comparisons/spitzer_peak_shoulders`. Retained only 12 DR1_R2
cutouts and esa_products.csv in VIS_Y_J (NGC1291 Y/J via IRSA, others
ESA). Replaced three-band outputs with VIS_H_Y_J/coverage.csv,
native_profiles.csv (35,776 signed samples), 13 PNGs and two PDFs.
Verified all VIS/Y/J rows unchanged and inspected six landscape image
pages and seven profile pages. VIS versus H, Y and J separately at
adopted VIS sky centres, no smoothing. All 18 infrared
nuclei zero, gaps retained. DQ cause remains unresolved.

Current 12 December standard supersedes fixed angular width above. Re-ran
prepare_dr1_bars.py, extract_dr1_bars.py (native by default), then vis_y_j.py.
Three bilinear samples at −1, 0, +1 mosaic pixels across each bar, full
width 2.25″ Spitzer and 0.30″ Euclid. Same output locations. Prior CSVs
and notes under historical_2p25_arcsec. Verified strip widths on 9,548
and 35,776 rows, unchanged Spitzer samples, consistent VIS, reviewed
20 PDF pages and six overlays. projected_profiles/central_detail.png
marks ±6″ native sampling. shape_comparison.csv now uses folded native
profiles with VIS interpolated at Spitzer radii for statistics only.
Pixel sampling alone does not measure optical resolution.
Checked Spitzer smoothness. All seven embedded PDF images match their
PNGs in RGB. Independently evaluated bilinear FITS weights at 1,190
signed positions, max relative error <0.0002%. Rendered and reviewed
projected_profiles/Spitzer_sampling_check.pdf (also PNG). At 0.3–1.0
Rbar the centre-only bilinear median absolute difference from three
samples is 0.33–0.64% except NGC4133 (2.16%). No profile changes.

- Descrambled the Erwin and Debattista bar-profile files for the 182-galaxy
  Erwin et al. (2023) S4G sample. There are 55 secure P+Sh calls from both
  classifiers, six secure calls from just one, and four tentative-only calls.
- Live ESA MER SCIENCE mosaic centre checks in `dr1.mosaic_product`
  (DR1_R1/DR1_R2) and `q1.mosaic_product` (Q1_R1) passed positive controls.
  Six secure galaxies match DR1_R2 in H and VIS: NGC0986, NGC1291, NGC1350,
  NGC1640, NGC1808 and NGC4133. No candidates match Q1 in either band.
- Research output root: `Euclid/comparisons/spitzer_peak_shoulders` under
  the desktop Dropbox research folder. The candidate CSV, both queries
  and archive responses are saved there. FITS cutouts and comparison PNGs
  belong to the `fits` and `png` subfolders respectively.
- All six final PNGs use DR1_R2 VIS. H cutouts had streaks across the bar or
  missing coverage at the nucleus. VIS mosaic seams remain, most visibly in
  NGC1291, and the Spitzer images of NGC1640 and NGC1808 show detector lines.
  Used ESA cutouts for NGC0986, NGC1640 and NGC4133 and bounded IRSA cloud
  reads for NGC1291, NGC1350 and NGC1808. The final `comparison_manifest.csv`
  records the input FITS, filter, tile, field width, output PNG and limitations.
- Matched angular field and north-up/east-left orientation within each pair
  using FITS WCS. Applied the existing `Galaxy_image_remote.py` PixInsight-style
  AutoSTF (shadows -2.8, target 0.25) separately to each panel. Visually checked
  all six PNGs and verified 2125 × 1216 pixels at 300 dpi, 12 pt Calibri, and
  at least 99.88% finite pixels per panel. Place at 180 mm wide on A4 portrait.
- 12 December. Saved reordered copies under `png_three_panel/VIS_middle`
  with `Spitzer - Euclid VIS - Euclid H.pdf`. Verified panel pixels against
  originals and reviewed all six rendered A4 landscape pages in NGC order.
- Added six three-panel variants under `png_three_panel` in the same research
  folder, with galaxy-name titles and Spitzer 3.6um, Euclid (H), and Euclid (VIS)
  labels. The `three_panel_manifest.csv` records all three input FITS and the
  common field width. Reused the same WCS alignment and AutoSTF, retaining the
  visible archive artifacts. Visually checked all six files and verified
  2125 × 862 pixels at 300 dpi with 12 pt Calibri at 180 mm placement width.

## Next steps

1. Commit/push the handover and repository instructions when authorized, then
   pull them on the laptop along with the current code.
2. Verify the laptop setup and a complete reviewer workflow; record results here.
3. Scientifically review disc/bar intervals and masks before adopting measurements.
4. If proceeding with the three local Spitzer/Euclid pairs, independently fit the
   observed images in each band and compare using matched resolution/apertures.

For the latest source locations and validation, see the folder reorganisation
entry dated 17 November 2026 below.

## Astronomy source catalogue and conservative cleanup 13 November 2026

- Completed a static catalogue of the nine requested astronomy directories and
  additional astronomy source with creation/modification timestamps since 1 June
  2026. The DOCX indexes 807 source/companion files, including 621 .py files and
  754 distinct content hashes. Many August timestamps appear to reflect migration;
  actual post-June authorship is not established. Git-history access was denied.
- Catalogue: `C:\Users\gordo\Documents\Github\PythonScripts\Euclid\Codex Documentation\Astronomy_Scripts_Catalogue.docx`.
  Includes workflow relationships, per-file static evidence, CLI declarations,
  dependencies, launch forms, path checks, uncertainties and cleanup register.
- User authorised a dated archive. Moved 10 confirmed one-off text-patch helpers
  from `Foreground Masking` into `_archive/2026-11-13_catalogue_cleanup/`, preserving
  the original relative structure. `archive_manifest.json` records full hashes,
  original/destination paths and verified target markers; README explains restore.
  No science data, runtime implementations, reviews or provenance backups moved.
- All 807 inspected source hashes were verified unchanged at active/archive paths.
  The S4G manifest has 182 image paths and all exist. The current local Euclid and
  reviewed-adoption manifests have 2777 FITS paths each and all checked paths exist.
  These are existence checks, not scientific or pixel-level validation.
- On this audit host the D:\Dropbox research root exists; the configured Laptop
  C:\Users\gordo\Dropbox research root was not found. Earlier ENVIRONMENT_CHECK.md
  describes another host and its test results were not rerun.
- Found `SRA/Density Shoulder Quantification v1.1.py` dynamically imports the absent
  `SRA - 650stars.py`. `SRA - D650_simulation.py` and D650_stars.npy exist, but no
  repair/substitution was made. Empty placeholders and notebook JSON saved as .py
  are identified in the catalogue. Native .so files have Windows MZ headers;
  native loading was not exercised in this task.
- No scientific processing, package installation, GUI acceptance testing or
  remote catalogue query was performed. No commit or push was requested/performed.

### Catalogue revision requested by user

The 807-file reference was too granular. The replacement is a 17-page catalogue
of 40 top-level programs/workflows, with supporting routines, workers, QA and
maintenance scripts omitted as entries. It uses paths relative to PythonScripts
and focuses on useful CSV/PDF/PNG/FITS/workbook outputs. Revised deliverable:
`C:/Users/gordo/Documents/Github/PythonScripts/Euclid/Codex Documentation/Astronomy_Programs_Catalogue.docx`.
All 40 entry-point source paths and hashes were rechecked. The DOCX was rendered
through Word and all 17 pages checked; no new source changes or archive moves.
## Documentation relocation 16 November 2026

Completed after user confirmed ALL finished documents, including unrelated
reports, and closed the open catalogue. Eight finished files now reside in
`Euclid/Codex Documentation`: both astronomy catalogues, the RPA draft and notes,
both Peru weather reports, and both Peru map PNGs. Source/destination SHA256
checks matched for every move. No finished files remain in the Codex outputs
folders; temporary Office lock files and intermediate work/render data were
excluded. Document contents were not regenerated.

Five builders now save future DOCX files into the same destination:
`work/build_catalogue.py`, `work/build_programs.py`, the Peru weather builder,
RPA `edit_form.py`, and Euclid image-products `build.py`. Their original Codex
work folders and source data remain in place. The catalogue verification script
and handover-generator output reference were also repointed. All six relevant
Python scripts passed syntax parsing. No builder was run to overwrite documents.

## ESA Datalabs MER VIS audit 16 November 2026

Reviewed user-supplied ESA_MER_VIS_review_20261116_111952.zip. All five Python
helpers and both top-level CSV manifests match Euclid/Q1/datalabs_MER_VIS exactly
by SHA256. ESA notebooks differ and contain executed output. Actual filesystem
WORK is /media/user/Euclid_MER_VIS; browser label is /my_workspace/Euclid_MER_VIS.
Exported processing CSV records all 2777 native cutouts existing_verified
(62 partial), checked 16 October 2026. Geometry output has 2208 provisional_fit,
569 fit_failed; 557 successful fits have no quality flags. Optional aligned
run is commented out; no aligned success recorded. Untitled.ipynb is the
packaging launcher, with saved evidence of 30 ZIP batches, 23.41 GiB native FITS.
An empty download_batches today is consistent with cleanup, not proof of deletion.
Guide: C:\Users\gordo\Documents\Codex\2026-11-16\le\outputs\ESA_MER_VIS_Workflow_Guide.md.
No science processing, live ESA inspection or FITS validation performed; FITS
and PNG files were omitted from the review ZIP. Old Datalabs README 'not run'
statements predate these exported runs. No source code changed or commit/push.

## Documentation destination preference 16 November 2026

User explicitly requested all documentation from now on in
C:\Users\gordo\Documents\Github\PythonScripts\Euclid\Codex Documentation.
Save future finished documentation there unless the user specifies otherwise.
ESA_MER_VIS_Workflow_Guide.docx and its Markdown source are now saved there;
the five-page DOCX was rendered through Word and all five page images inspected.
The packaged renderer could not find LibreOffice; Word PDF export was used for QA.
Destination SHA256 checks match the generated files. No code or science data changed.

## ESA source extraction pilot 16 November 2026

No SEP/MTObjects references found in exported ESA Python or notebook source/text
outputs; existing ESA geometry uses Photutils and SciPy connected components.
This does not rule out activity outside the supplied export. Prepared a four-file
notebook pilot in Euclid/Q1/datalabs_MER_VIS/source_extraction_pilot. Upload those
files directly into ESA Euclid_MER_VIS. It installs a workspace private environment
reusing core scientific packages, clones/builds upstream Linux MTObjects, and runs
SEP plus MTO on three finite complete native-sampling crops bounded to 1024 pixels.
Source FITS unchanged; no adopted masks or calibrated photometry. Separate per-run
maps/catalogues/plots/logs, install versions/commit and status CSV are recorded.
Guide: Euclid/Codex Documentation/ESA_Source_Extraction_Pilot_Guide.md.
Transfer ZIP: C:/Users/gordo/Documents/Codex/2026-11-16/le/outputs/ESA_Source_Extraction_Pilot.zip.
All Python and notebook code syntax parsed. Synthetic integration attempt blocked
at Astropy import by Windows Application Control cparser DLL restriction, including
outside sandbox. No image smoke test, ESA install, gcc build or remote trial has
passed yet. User must run notebook and return result ZIP; native modern-Python
compatibility remains unverified. No commit or push.

### ESA pilot GSL correction 16 November 2026

User's first ESA setup confirms SEP 1.4.1 installed and scientific imports passed;
MTObjects commit b38a07a91a39097fdd8b7c40b530757a669533c8 cloned but build failed
at missing gsl/gsl_cdf.h. Installer corrected to install workspace conda-forge GSL,
add include/link/RPATH flags and record native dependencies; syntax checked only.
Replacement outputs/install_pilot.py and refreshed pilot ZIP are available.
User should upload replacement, reload install_pilot, rerun setup, then image trial.
No native MTO import or image trial success yet. Guide appended in Codex Documentation.

### First ESA source extraction image trial reviewed 16 November 2026

User returned results_20261116T115038_525381Z.zip. MTO succeeded for all three
images (471,405,190 objects); SEP succeeded for two (488,195). Middle SEP failed
pilot RMS guard; actual input reproduces 852 nonpositive spatial RMS pixels,
while global RMS is positive. Revised run_pilot.py explicitly logs and uses global
RMS fallback for affected image, saving original/effective noise maps. Local
noise/extraction validation passed all three actual pilot inputs, not full WCS
runner; local labels/counts need not reproduce ESA stack. Full details appended
to Codex Documentation/ESA_Source_Extraction_Pilot_Guide.md. User to upload new
run_pilot.py and rerun image/display/archive cells. No reinstall needed. MTO
native compilation/import and image execution in ESA are now confirmed; no adopted
masks/scientific validation. Visual boundaries alone do not rank detectors.

## Research proposal processing and storage plan 16 November 2026

Read RPA_Gordon_Bowser_v13_2026-11-16.docx from the Dropbox research proposal
folder and mapped all six objectives/RQ1–RQ3 to a proposed bounded ESA workflow.
Saved Euclid/Codex Documentation/Euclid_Research_100GB_Plan.docx and .md.
Seven-page DOCX rendered through Word; page images reviewed, destination hash
verified. Proposed routine category caps sum to 80 decimal GB with 20 GB reserve;
exact masks/profiles/provenance retained, one-galaxy streaming with bounded MTO
scratch, fixed reference images, parent-by-parent recovery trials, and small
verified result exports. Existing Q1 23.41 GiB cache is ~25.14 GB and needs an
inventory/retention transition, not another complete cutout/export batch.
Current scripts need in-memory/accepted-mask adapters, profile/SRA integration,
quota admission and provenance-aware checkpointing. These are proposals only;
no controller implementation, deletion, science processing or proposal edits.
Checked official DR1 Datalabs docs: 100 GB personal storage, 32 GB RAM, 2 cores;
DR1 paths/schema/product availability in user's instance still unverified.
The proposal's ESA-untested statement predates the completed limited Q1 trials.
No commit/push. Next practical task is read-only account inventory and a ten-object
streaming validation, followed by the proposed 50–100-object scientific pilot.

## DR1 provisional barred-galaxy pilot — 2026-11-16
Completed Euclid/DR1/barred_galaxy_pilot: reusable stdlib TAP builder, FITS/AutoSTF PNG runner,
notebook, exact query evidence, 100-object manifest, review CSV, gallery and 100 PNGs.
Guide: Euclid/Codex Documentation/DR1_Barred_Galaxy_Pilot_Guide.md.
User explicitly approved provisional featured/(featured+smooth) because DR1_R2
artifact/star/zoom concentration has zero populated rows in Wide and Deep.
Other three fractions remain >=0.8 (not edge-on, spiral, strong+weak bar).
Q1 training-warning equivalent unavailable; no substitute imposed. Strict builder
is the default; provisional requires --disc-policy provisional-two-answer.
Live counts: Wide 165251, Deep 1302, overlap IDs 0, total166553 qualifying IDs,
before population image coverage or physical-source deduplication. Export bounded
at100; globally first signed IDs, all Wide here, not a representative sample.
100/100 public VIS science cutouts succeeded, WCS centre inside each, all pixels
finite. Four contact sheets visually reviewed: star spikes, neighbours and finite
mosaic-edge padding remain; no masking, geometry, profile or source extraction.
Existing masking_core.preview AutoSTF equality tested synthetically. Mean4.0637s
per object, download4.0439s, stretch0.00360s, PNG0.00906s. Naive sequential full
preview estimate188.0h; Windows HTTP/cache timing, not ESA or full-pipeline timing.
Datalabs mounted-image section mode implemented but unverified on user's account.
Dependencies installed only in workspace task-local directory, not repo env.
Benchmark manifest retained exactly; later runner metadata adds Astropy version
and full header for future runs without changing stretch/timing algorithm.
Review gallery before scaling; validate ESA mount paths and coverage/contamination
quality policy. No population-scale images downloaded, no commit or push.

## Full DR1 barred-candidate manifests — 2026-11-16
Completed Euclid/DR1/barred_galaxy_pilot/full_manifest: detail and compact summary CSVs,
166553 distinct qualifying IDs (Wide165251, Deep1302, overlap0), unchanged approved
provisional four-fraction >=0.8 selection. All have matching ICRS positions and
catalogue corners/planned cutout sizes. No FITS or images downloaded this task.
Guide: Euclid/Codex Documentation/DR1_Full_Manifest_Guide.md.
Photometric records/positive median redshifts158076 (Wide only), missing8477;
153253 records have PHZ flags0. Deep corresponding R2 PHZ/SPE joins returned0,
confirmed by server counts. All missing/flagged objects retained, not excluded.
Rank1 SPE candidates113663 retained with errors/reliability/quality flags; none
had reliability>=0.9. Not automatically accepted over photometric medians.
Planck18 (H0=67.66, Om0=.30966, full Astropy realization) yields comoving,
angular-diameter, luminosity distances, lookback time and proper kpc/arcsec.
PHZ70/90/95 PDF intervals numeric;70% comoving/luminosity/time endpoint ranges
also retained. Distances are estimates and raw quality/classification preserved.
TAP_SCHEMA PHZ classification descriptions reverse star/galaxy labels versus
published documentation: code2 used for galaxy review status only, no ID cut.
Large sync CSV joins silently returned partial data despite HTTP success.
Independent COUNT controls detected it (e.g. photo24577 vs158076). Queued async
jobs were aborted; final incomplete exports rebuilt in bounded direct-ID/range
batches. All final metadata row counts and selected-ID membership reconciled;
never infer coverage from the discarded preliminary whole-join CSV responses.
Maintained builder build_dr1_full_manifest.py plus direct_batches.py helper and
companion build_dr1_manifest.py saved together, with requirements and full ADQL,
raw metadata/batch evidence, hashes and validation.json. Rebuild takes catalogue
metadata only. Existing batches resume; --refresh/new folder requests new data.
Validated all IDs exact signed integers, fractions, 100 pilot coordinates and
distance duality/physical-scale conversions. Original pilot benchmark preserved;
new first100 detail/summary CSVs include redshift/distance enrichment.
SciPy installed only in workspace task-local dependencies, not repo environment.
Import CSV object_id as TEXT in Excel to avoid precision loss. No physical-source
sky deduplication or population image coverage/contamination checks performed.
No commit or push.

## Historical output storage preference (superseded 17 November) — 2026-11-16
User clarified: leave all existing uncompressed results where they are. No folders
were relocated or junctions created. Extracted DR1 results remain below Euclid.
Copied four ZIP archives to H:/Codex/Archives and verified their SHA256 hashes.
All four SSD ZIP copies removed after SHA256 verification (271839407 bytes freed). The final DR1_Manifests.zip lock was released after the user closed its viewer.
Archive names: DR1_All_Qualifying_Manifests.zip, DR1_Manifests.zip,
DR1_Barred_Galaxy_Pilot.zip, ESA_Source_Extraction_Pilot.zip.
The H:/Codex default was superseded on 17 November by the Dropbox research
archive. Unrelated existing H: archives remain; its policy note now records
the new destination. See current status below.




## Folder organisation and research storage - 17 November 2026

Current guide: Euclid/Codex Documentation/Repository_Folder_Guide.md.
Root README links DR1, Q1, shared tools and the output policy. machine_paths.py
is retained unchanged at root as explicitly requested. Project uv/configuration
files and AGENTS remain. No commit or push performed.

### Current output policy

Significant new data, downloads, manifests, archives and working artifacts belong
under D:/Dropbox/Public Documents/UCLAN/MSc Research, using project subfolders
mirroring source where useful. Do not use H:/Codex for new output. Source and
small companion files stay in PythonScripts. Report unavailable research storage
rather than silently substituting another location. Saved global preference,
root README, active guides and current script defaults updated.

Five current NGC1365 files moved from H: to research Euclid/DR1/galaxy_cutouts:
original FITS, basic PNG, AutoSTF PNG and two validation artifacts. SHA256 checked
before deleting old copies. Audit records/pre-edit Word copies moved to research
Repository_maintenance/2026-11-17. Unrelated existing outputs/archives unchanged.
Research foreground_mask_examples renamed Foreground_mask_examples (capital F);
all24 files hash-verified unchanged, documentation builder updated.

### Release-specific source

- Euclid/DR1/galaxy_cutouts/Galaxy_image_remote.py, adjacent requirements.txt
  and README: commented PC/VS Code example. ESA makes cutout remotely; bounded
  ZIP/plain-FITS download; original FITS plus basic and AutoSTF PNGs.
- Euclid/DR1/barred_galaxy_pilot: complete100-object gallery, preview_results,
  query_evidence and full_manifest code/data, moved from dr1_barred_pilot.
- Euclid/Q1: shortlist, cutout-link and Spitzer-overlap scripts; q1_barred_spirals,
  q1_mer_vis_cutouts and datalabs_MER_VIS/source_extraction_pilot folders.
- Shared/local analysis stays under Euclid. Existing scientific Dropbox paths
  and separate ESA /media/user/Euclid_MER_VIS workspace were not changed.

Initial nine moves hash-verified463 files;425 science/evidence files rechecked
unchanged. Seven identical root pilot files and three empty root folders removed.
Active source, Markdown, requirements instructions and seven affected Word guides
updated. Archived code/saved-review provenance retain historical paths; printed
source hashes in old catalogues describe the original audit, not today's edits.

### Other root files and linked results

Twelve more source/result files moved with matching hashes before path edits:
- Diagnostics/PingTest/PingTest.ps1 and README; new logs in research Diagnostics/PingTest.
- laptop_setup/launchers: existing laptop launchers, root calculation adjusted;
  original data assumptions preserved. Desktop dependency snapshot moved to
  laptop_setup/requirements-pc1-freeze.txt.
- tools/document_rendering: Word renderer, matching requirements and README;
  root/installed-renderer paths adjusted; new render output goes into research
  Repository_maintenance/Document_previews.
- Foreground Masking/Optimisation/launchers: two WSL wrappers. Windows supervisor
  reference updated and path spaces quoted. No WSL/science jobs started.
- SRA/example_outputs: old smoothing PNG. Exact savefig/name/200dpi match to
  SRA/adaptive_gaussian_smoothing_example.py. Future output in research
  SRA/example_outputs rather than terminal working directory.
- Foreground Masking/results/toy_comparison_2026-08-20: two CSVs. Schema matches
  documentation/compute_toy_batch_comparison.py, dates support association;
  original command/configuration not recovered. Results not regenerated.
- Erwin_s4g_image_downloader/geometry_output/previews: NGC0986 PNG figure labels
  match plot_s4g_isophote_axes.py. On 28 November 2026, visually confirmed
  that the existing PNG shows the bar minor axis in both panels, as requested.
  The matching per-galaxy PDF filename exists in research
  `Erwin/isophote_output/individual/NGC0986_isophote_axes.pdf`.
  Exact PNG-render command remains unverified.
  Revised presentation PNG in research
  `Erwin/isophote_output/previews/NGC0986_peak_and_shoulders_bar.png`.
  Rendered via `plot_s4g_isophote_axes.py` from the manifest and local FITS.
  Verified 12 pt Calibri on visible text, bold title, tightened left margin,
  both axes, and log-scale ticks displayed as decimals. Visually checked the
  1456 × 685 PNG at 150 dpi. The renderer and original preview were preserved.
  For A4 placement use `NGC0986_peak_and_shoulders_bar_A4_180mm.png` in the
  same research folder. Visually checked 2125 × 1095 pixels at 300 dpi.
  Text is rendered at 12 pt Calibri for a placement width of 180 mm.
  Matching non-shouldered example `NGC0701_bar_without_shoulders_A4_180mm.png`
  in the same research previews folder. Compared against the original
  per-galaxy PDF and visually verified the 2125 × 1095, 300 dpi render with
  both axes and 12 pt Calibri. The local comparison table records zero
  human shoulder votes for NGC0701.
  User-selected title variant `NGC0701_exponential_profile_A4_180mm.png`
  uses Debattista's exponential classification (Erwin's entry is tentative
  flat-top). Verified the exact bold title and the matching 300 dpi layout.
- Erwin_barprofiles_paper_GB_working_copy/data/reference_imports/parent_disc_sample_export.txt:
  preserves oddly named root table export. Content identifies Erwin parent-disc
  sample, creator unknown. Canonical s4gbars_table.dat was not replaced.

### Remote galaxy status

NGC1365 correct ICRS(53.40190833,-36.14065833)deg, DR1_R2 MER VIS SCIENCE
tile102034383. User successfully downloaded radius6arcmin:7210x7203,
207743040byte FITS(198.1MiB),100% finite. Separate169920byte10arcsec validation
FITS is not the full cutout. AutoSTF shadows-2.8,target0.25,gamma1 affects display
only. Non-string EXTNAME is an ESA header warning; FITS pixels preserved.
Severe polygonal seams are present in original FITS, basic PNG and independent
linear preview; not caused by AutoSTF. Exact upstream cause unverified; do not
adopt affected galaxy for quantitative bar photometry. Rechecked yesterday's
100 much smaller30-81.66arcsec previews: contamination/edge padding exists,
no comparable gross internal seams at contact-sheet scale, not proof all clean.

PC Astropy import initially blocked by Smart App Control(_np_utils.pyd).
Same-version official reinstall did not fix policy; subsequent user run worked.
Agent changed no Windows security settings; user's change not inspected.
ESA Euclid-dev exposes euclid_idr1; conda activate euclid-tools worked.

### Cleanup and validation

Deleted obsolete LAPTOP_MER_MTO_SETUP.md and LAPTOP_SETUP_REPORT.md and stale
Crashpad debug.log as requested. PROJECT_HANDOVER.md retained because user's
refreshed AGENTS instructions explicitly require continuity. Accessible root and
Euclid Python caches removed; root .pytest_cache access denied.
User explicitly approved deleting the whole tmp folder and contents on
17 November 2026 after reviewing the mixed-content warning. Deleted79 files,
22849292bytes; verified root tmp is absent. Research audit tmp_deletion.json
records approval/counts; tmp_review.csv retains the pre-deletion inventory.

Initial checks passed44 Python AST parses, eight CLI --help smoke checks,
key imports,200 gallery links and all new guide links. Seven Word docs rendered,
326 pages before/after; all page overviews and selected full-size path edits
visually checked. Later checks passed five PowerShell syntax checks, corrected repository-root
resolution, remote-module import and26 main-guide links. Smoothing example
ran without GUI and saved to research SRA/example_outputs. Final Word catalogue
remains281 pages; launcher/wrapper pages visually checked after path updates.
Packaged final renderer hit a Dropbox profile lock; Word PDF export/Poppler
verification succeeded. No active program references H:/Codex; machine_paths.py
is unchanged according to Git.
Temporary rendering dependencies/previews are deleted after use. No new science
processing or image download performed during this reorganisation.
## Git storage cleanup and push repair - 17 November 2026

GitHub rejected the two unpublished commits because the DR1 detail CSV blob
was 247.47 MiB, above its 100 MiB limit. Fetch showed no incoming changes.
User explicitly authorized moving large data, updating documentation, rebuilding
the unpublished commits and pushing to gbowser/PythonScripts main.

Moved 378 files (1,124,266,765 bytes), preserving relative paths beneath
D:/Dropbox/Public Documents/UCLAN/MSc Research. Includes all generated full DR1
manifest outputs/query evidence, masking validation_output, the two >20 MB
adoption JSONs, Tesla inspection dump and the course ZIP. Every destination
SHA256 matched before removal of its source copy. No data regenerated.
Audit: research Repository_maintenance/2026-11-17_git_storage/{before,after,moves}.json.
Verified Git bundle unpublished-before-cleanup.bundle in the same folder backs
up the original two commits, requiring the existing f346977 base.

Current locations, exclusions, GitHub guidance and older Word-report caveats:
Euclid/Codex Documentation/Git_Storage_Guide.md. Both full-manifest Markdown
guides, folder guide, DR1/root README and masking docs updated. Validation
scripts now use machine_paths research storage and reject unavailable storage;
adoption writer reads archived JSON. Installed dependencies/environments stay
locally; 13398 node_modules files removed from Git tracking and ignored.
Audit covered files >20,000,000 bytes except .git; .pytest_cache access denied
and five obsolete long-path render-cache entries could not be statted.
Dropbox sync completion and fresh-machine private artifact runtime unavailable
for verification. Published history is retained; older blobs remain there.

The two unpublished commits were consolidated into 6efd226, preserving all
source changes except the documented cleanup and path updates. Normal push
to gbowser/PythonScripts main succeeded (f346977 -> 6efd226); no force push.
Every new outgoing blob was below20MB (largest1,535,388bytes).
Validation completed: all 378 moved copies hash-verified, both full DR1 tables
have 166553 distinct and matching IDs, six changed Python files parse, and the
validation helper resolves the expected archive path. No science jobs rerun.
The staged tree has no blobs above20,000,000bytes and no tracked node_modules.
User subsequently authorized old ZIP deletion and confirmed Gaia coursework
data obsolete. Deleted four old ZIPs (26,572,671bytes) and five identified Gaia
course files (27,316,714bytes); hash/path records in deleted_old_zips.json and
deleted_gaia_data.json beside the move audit. Course ZIP's archived copy was
intentionally removed after its initial verified move. Kept live Tesla input
and unpacking-exercise ZIPs, source/notebooks and current research Gaia rankings.
Dissertation/DATA_README.md and Gaia/README.md explain unavailable old inputs.
