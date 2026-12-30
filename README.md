[![DOI](https://img.shields.io/badge/DOI-10.82901%2Fnemar.nm001740-blue)](https://doi.org/10.82901/nemar.nm001740)

# Quantitative analyses help in choosing between simultaneous versus separate EEG and fMRI

## Overview

This dataset contains preprocessed EEG recordings from 5 participants
collected during a visual grating orientation discrimination task (Schrooten et al., 2019).
Participants were recorded in four distinct EEG-fMRI acquisition contexts, enabling comparison
of signal quality across simultaneous EEG-fMRI and separate EEG/fMRI sessions.

The 5 participants contribute 20 sessions (4 per participant) and 50 BrainVision EEG recordings:
40 grating-orientation runs and 10 resting-state fragments. Recordings have 66 channels in
`ses-nomri` and 64 channels in the other sessions, all sampled at 500 Hz.

This is a derivative dataset. The EEG data were preprocessed using EEGLAB before deposit.
Processing steps applied to the raw recordings are described in the Preprocessing section below
and in the companion paper (doi:10.3389/fnins.2018.01009).

Approximate total EEG recording time: 5.5 hours.

## Source

Source title: Quantitative analyses help in choosing between simultaneous versus separate EEG and fMRI

Converted from Zenodo deposit 1507643 (doi:10.5281/zenodo.1507643). The upstream deposit
contains two ZIP archives: EEG.zip (this BIDS dataset, 6.8 GB) and fMRI.zip (not converted;
fMRI data is outside the scope of this repository). README.txt in the upstream deposit lists
all files and their EEGLAB processing chain abbreviations.

Converted files: 50 per-run EEG recordings stored in BrainVision format (`.vhdr`/`.vmrk`/`.eeg`, converted from the upstream EEGLAB files): 5 subjects x 4 sessions (20 subject-session folders total) (`ses-nomri`: 4 runs x 66 EEG channels; `ses-simult`: 4 runs x 64 EEG channels; `ses-outside`: 1 run x 64 EEG channels; `ses-intra`: 1 run x 64 EEG channels), all sampled at 500 Hz.
Not converted: merged (MRG) and averaged (AVG) variants, which are further derivatives of
the per-run files included here. No raw source data or analysis scripts are included in this repository.

## Subjects

5 subjects: sub-06, sub-08, sub-15, sub-17, sub-21.

## Sessions and Acquisition Conditions

Each subject was recorded in four conditions:

| BIDS Session | Condition description | Runs |
|-------------|----------------------|------|
| ses-nomri | EEG only, no MRI scanner present (best-case EEG quality baseline) | R1–R4 |
| ses-simult | Simultaneous EEG and fMRI acquisition | R1–R4 |
| ses-outside | EEG recorded outside the MRI room (environmental noise control) | 1 file |
| ses-intra | EEG inside scanner before fMRI acquisition (preacquisition baseline) | 1 file |

## Task

Task: `gratingorientation`

Subjects performed a visual spatial orientation discrimination task. Each trial comprised
a symbolic cue (200 ms), a delay (280 or 380 ms), a greyscale sinusoidal grating stimulus
(200 ms), and a response window (1,650 ms). Subjects judged whether the indicated grating
was rotated clockwise or counter-clockwise. See Schrooten et al. (2017, 2019) for details.

## Resting-State Recordings (`task-rest`)

In addition to the 40 visual grating orientation runs (`task-gratingorientation` in `ses-nomri` and `ses-simult`), the dataset contains **10 resting-state EEG recordings (`task-rest`)**—one per subject in `ses-outside` (outside the MRI scanner room) and one per subject in `ses-intra` (inside the MRI scanner bore prior to functional image acquisition):

- **Subjects and sessions**: present for all 5 subjects (`sub-06`, `sub-08`, `sub-15`, `sub-17`, `sub-21`) in both `ses-outside` (5 recordings) and `ses-intra` (5 recordings), each with 64 EEG channels sampled at 500 Hz.
- **Condition**: Quiet resting state with **eyes open**. As reported in Schrooten et al. (2019, *Front. Neurosci.* 12:1009, Methods), these fragments were recorded for live visual inspection of signal quality; participants were instructed to relax, keep their eyes open, and restrict eye movements.
- **Durations** (not standardized; artifact-free continuous segments, median ~46 s, range 12.8-144.1 s):
  - `sub-06`: `ses-outside` 36.78 s, `ses-intra` 76.64 s
  - `sub-08`: `ses-outside` 100.22 s, `ses-intra` 144.06 s
  - `sub-15`: `ses-outside` 46.10 s, `ses-intra` 12.82 s
  - `sub-17`: `ses-outside` 46.82 s, `ses-intra` 87.68 s
  - `sub-21`: `ses-outside` 38.76 s, `ses-intra` 31.52 s

## File Organization

- Root: `README.md`, `CHANGES`, `LICENSE`, `dataset_description.json`, `participants.tsv`, `participants.json`
- Root dotfiles and folders: `.bidsignore` (excludes `.nemar/` from BIDS validation), `.gitattributes`, `.gitignore`, `.github/` (repository CI workflows), `.nemar/` (NEMAR platform metadata, `metadata.json`)
- `sub-{06,08,15,17,21}/ses-{nomri,simult}/`: `sub-XX_ses-YY_scans.tsv` (one per session, listing the EEG files with `acq_time`) and `eeg/` with 4 runs of `task-gratingorientation` per session. Each run has `_eeg.vhdr`, `_eeg.vmrk`, `_eeg.eeg`, `_eeg.json`, `_channels.tsv`, `_events.tsv` and `_events.json`.
- `sub-{06,08,15,17,21}/ses-{outside,intra}/`: `sub-XX_ses-YY_scans.tsv` and `eeg/` with 1 `task-rest` recording per session (`_eeg.vhdr`, `_eeg.vmrk`, `_eeg.eeg`, `_eeg.json`, `_channels.tsv`). Only `sub-17` `ses-intra` also has `_events.tsv` and `_events.json`.
- No subject-level `scans.tsv` files: scans files exist only at session level (20 files).
- `derivatives/neuralreport/`: NeuralReport QC outputs shipped with this release: `README.md`, `dataset_description.json`, `summary.json`, `report.html`.

## Preprocessing

This is a derivative dataset (DatasetType: derivative). EEGLAB preprocessing chain codes from upstream README.txt (read left to right in filename):

- EVT: event data completion
- CRP: cropping unused data before and after the section of interest
- SMP: downsampling
- BPF: bandpass filtering
- GRA: gradient artifact subtraction (ses-simult only)
- PAS: pulse artifact subtraction (ses-simult only)
- MRG: merging all 4 runs (not converted here)
- AVG: re-referencing to average reference (not converted here)

Across this BIDS tree, converted files include per-run recordings:
- ses-nomri and ses-simult: R1-R4 = 4 runs each, processing varies: ses-nomri is EVT CRP SMP BPF, ses-simult is EVT GRA CRP SMP BPF PAS per upstream README.txt (see also files naming)
- ses-outside and ses-intra: single file per subject, processing chain EVT SMP BPF only (gradient and pulse artifact steps N/A outside scanner)

Sampling and filtering (per Schrooten et al. 2019, Front Neurosci Methods):
- Acquisition: ses-simult and ses-intra/outside recorded with BrainAmp MR cap at 5,000 Hz sampling, hardware bandpass 0.016-250 Hz, 16-bit, with BrainVision Recorder, synchronized MR/EEG clocks, stored with FCz hardware reference; ses-nomri recorded separately (EEG only) stored with linked mastoid reference, no hardware bandpass.
- Deposited/this BIDS converted: resampled to 500 Hz and bandpass filtered with 2nd-order IIR Butterworth 0.5-30 Hz as implemented in ERPLAB (per paper Methods). Sidecars confirm SamplingFrequency 500.0 Hz, SoftwareFilters n/a (filtering already applied upstream).

## Events

Task `gratingorientation`: symbolic cue (200 ms), delay (280 or 380 ms), greyscale sinusoidal grating (200 ms), response window 1,650 ms. Subjects judged clockwise vs anticlockwise relative to 45 deg reference.

Each `*_events.tsv` row has `onset`, `duration`, `trial_type`, `value` and `sample`:
- `value` and `trial_type` both hold the BrainVision Stimulus code of the matching marker: the integer `Sxxx` in the `Stimulus,Sxxx` line of the corresponding `*.vmrk` file (e.g. `S117` is `117`, `S111` is `111`). In every row `trial_type` equals `value` as a string, and the sequence of codes matches the order of `Stimulus,Sxxx` markers in each run's `*_eeg.vmrk`.
- The codes observed in these files span 1–201. The `trial_type` Levels of the events JSON sidecars also list codes 241–245, 254 and 255, which do not occur in any file.
- `199` is the BCG `QRS` pulse-detection marker in ses-simult runs, and `200` is the MRI `R128` volume trigger in ses-simult runs. Both codes also occur in a few ses-nomri rows. Code `201` occurs in two rows.
- `sample` is the marker position minus one (0-based sample index), so `onset` = `sample` / 500 s.
- Each `MkN=Stimulus,Sxxx,position` line in a `*.vmrk` file is one event; the `sample` column gives its onset.

## Event values from the source .set files (added in 1.0.5)

The rows of each `*_events.tsv` are the events of the run's source EEGLAB `.set` file (`EEG.zip` of doi:10.5281/zenodo.1507643), in order:

- `value`: the event type (`EEG.event.type`), with the trailing space of `241 ` and `255 ` removed (14 events). Numeric types equal the event's `byteCode`.
- `trial_type`: `cue`, `stimulus` or `response` where the event has `isCue`, `isStimulus` or `isResponse` set. Other events keep their type: `241`, `242`, `QRS`, `R128`, once each `boundary`, `__` and `0, Impedance`, and `S  1` in `sub-17` `ses-intra`.
- In the 40 `task-gratingorientation` runs, five more columns from the other `.set` flags: `cue` (left, right or central), `target`, `single_double`, `csi` and `dimming`. `*_events.json` names the flag behind each level.

The Events section above describes the codes of 1.0.4, where `value` and `trial_type` were the rank of the event's type among the run's event types sorted as text, so a code stood for different events in different runs: `113` was the left cue (type `243`) in 912 `ses-nomri` rows and the right cue (`244`) in all 960 `ses-simult` rows. The `Stimulus,Sxxx` markers of the `*.vmrk` files still hold these ranks. Evidence: `code/receipts/2026-12-30_event-values.md`.

## Ethics

Experiments were approved by the Ethics Committee of the University Hospitals Leuven
(S51126 & S56814) and were performed according to the World Medical Association
Declaration of Helsinki. All subjects provided written informed consent.

(Source: Schrooten et al., 2019, Frontiers in Neuroscience, Methods: Subjects)

## License

Creative Commons Attribution 4.0 International (CC-BY-4.0).

## Citation

Schrooten M, Vandenberghe R, Peeters R, Dupont P (2019) Quantitative Analyses Help in
Choosing Between Simultaneous vs. Separate EEG and fMRI for Joint EEG and fMRI Analyses:
Separatability, Temporal Synchronization, and Spatial Fidelity of Signals.
Front Neurosci 12:1009. https://doi.org/10.3389/fnins.2018.01009

Data deposit: Schrooten M, Vandenberghe R, Peeters R, Dupont P (2018). Quantitative analyses
help in choosing between simultaneous versus separate EEG and fMRI. Zenodo.
https://doi.org/10.5281/zenodo.1507643
