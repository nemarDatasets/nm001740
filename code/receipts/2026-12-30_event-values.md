# events.tsv `value` is the rank of the event type, not the trigger code

**Claim.** In all 41 `*_events.tsv`, `value` (and `trial_type`, equal to it since 1.0.4) is the 1-based rank of the event's type among the run's EEGLAB event types sorted as text, so a number stands for different events in different runs. This PR sets `value` to the source event type and `trial_type` to `cue`, `stimulus` or `response` from the source flags (other events keep their type), and adds five columns that re-encode the other source flags of the 40 task runs.

**Source.**
- Zenodo 10.5281/zenodo.1507643 (`record.json`, revision 12): `README.txt` (md5 equal to the record) and `EEG.zip` (7,169,137,234 bytes, `md5:29159a2544e346c352aa670c42e517d9` in the record). The archive's central directory and its 50 per-run `.set` members were read from the Zenodo file with HTTP range requests. The CRC-32 and size of each `.set` equal its central-directory entry (50 of 50). The md5 of the whole archive was not checked, because only the members were downloaded. The `.fdt` signal files were not read.
- NEMAR nm001740 `main` `6b81821` (`events.tsv`, `events.json`, `.vmrk`, `eeg.json`) and `cf174ec^` = `ca1f6c1` (the `events.tsv` of 1.0.3). This PR's files at `94ee071`; the receipt commit adds only `code/receipts/`.

**Method.** `2026-12-30_event-values.py` (SciPy 1.18.1 `loadmat`, NumPy 2.6.0) maps each recording to its `.set` by session and run: `ses-nomri` run k → `EEG no MRI/sXX/sXX EEG-MRI Rk EVT CRP SMP BPF.set`, `ses-simult` → `EEG during fMRI/sXX/sXX EEG+MRI Rk EVT GRA CRP SMP BPF PAS.set`, `ses-outside` → `EEG outside MRI room/sXX/sXX EEG+MRI extra EVT SMP BPF.set`, `ses-intra` → `EEG inside scanner preacquisition/sXX/sXX EEG+MRI intra EVT SMP BPF.set`. It then checks:
- the `.set` header against `eeg.json`: `srate` = `SamplingFrequency` = 500, `nbchan` = `EEGChannelCount`, `pnts` − 1 = `RecordingDuration` × 500;
- the `events.tsv` rows against `EEG.event`, in order: same count, |`sample` − (`latency` − 1)| ≤ 0.5 and `onset` = `sample` / 500;
- on `main`: `value` = 1-based rank of `EEG.event.type` among the run's distinct types, sorted as text (Python `sorted`, trailing spaces kept); `trial_type` = `value`; each `.vmrk` marker `Stimulus,Sxxx` has `xxx` = `value` and position = `sample` + 1. At 1.0.3: `trial_type` = `EEG.event.type`;
- this PR's files, which the script regenerates from `main` and the `.set` and compares byte for byte. `onset`, `duration` and `sample` are copied as text, and `value` is the type without trailing spaces. `trial_type` and the five columns come from the 17 `is*` flags of `EEG.event`. Decoding `trial_type` and the five columns gives back the source flags; an empty flag field counts as 0.

**Result** (at this PR's head; per-recording table in the script output):

| check | rows |
|---|---|
| `events.tsv` rows are the `.set` events in order, `sample` within 0.5 of `latency` − 1 | 39287 of 39287 |
| `main` `value` = rank of the type among the run's types | 39287 of 39287 |
| `main` `trial_type` = `value` | 39287 of 39287 |
| `.vmrk` marker code = `main` `value`, position = `sample` + 1 | 39287 of 39287 |
| 1.0.3 `trial_type` = `EEG.event.type` | 39287 of 39287 |
| PR `onset`, `duration`, `sample` = `main` (text) | 39287 of 39287 |
| PR `value` = `EEG.event.type` (trailing space removed: `241 ` 2, `255 ` 12) | 39287 of 39287 |
| PR `trial_type` and five columns decode to the 17 source flags (task runs) | 39285 of 39285 |
| PR `events.tsv`, `events.json` = regenerated | 41 and 41 of 41 |

Each of the 201 distinct `main` values stands for more than one source type. For example, `113` is type `243` in 912 `ses-nomri` rows (`242` in 1) and type `244` in all 960 `ses-simult` rows.

Source types and flags in the task runs (each event has at most one of `isCue`, `isStimulus`, `isResponse` and at most one level per column):

| source type | trial_type | cue | target | events |
|---|---|---|---|---|
| 1-48 | stimulus | left | left | 1920 |
| 49-96 | stimulus | right | right | 1920 |
| 97-144 | stimulus | central | left | 1920 |
| 145-192 | stimulus | central | right | 1920 |
| 243 | cue | left | n/a | 1920 |
| 244 | cue | right | n/a | 1920 |
| 245 | cue | central | n/a | 3840 |
| 254 | response | n/a | n/a | 3751 |
| 255 | response | n/a | n/a | 4104 |
| 241, 242 | 241, 242 | n/a | n/a | 20, 40 |
| QRS, R128 | QRS, R128 | n/a | n/a | 11191, 4816 |
| `__`, `0, Impedance`, `boundary` | same | n/a | n/a | 1 each |

`single_double`, `csi` and `dimming` have 3840 stimulus rows per level. Numeric types equal `byteCode` in 23275 of 23275 events. Non-numeric types have `byteCode` NaN (16011) or empty (1, the `boundary` event, whose flag fields are also empty). Every task-run `trial_type` is a key of the `events.json` `trial_type` Levels (39285 of 39285). `sub-17` `ses-intra` has 2 events of type `S  1` with no flag fields, so its `trial_type` equals `value`. The other 9 `task-rest` recordings have no `.set` events, no `.vmrk` markers and no `events.tsv`.

**Coverage.** 50 of 50 recordings and `.set` members, 41 of 41 `events.tsv` and `events.json`, 39287 of 39287 rows.
