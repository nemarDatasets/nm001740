"""nm001740 events.tsv `value` and `trial_type` vs the events of the source EEGLAB .set files (receipt).

python 2026-12-30_event-values.py <nm001740 clone> <Zenodo 1507643 folder> [<out dir>]

<Zenodo 1507643 folder>: record.json, files/README.txt, listings/EEG.zip.json (central directory of EEG.zip)
and members/EEG.zip/EEG/... (the per-run .set members of EEG.zip; the .fdt signal files are not read).
Reads only the two paths given; with <out dir>, writes there the events.tsv/events.json generated from the
source. The release is read at origin/main, the proposed files from the working tree. Prints file checks,
event codes and counts; no signal values.
"""

import hashlib
import json
import subprocess
import sys
import zlib
from collections import Counter
from pathlib import Path

import numpy as np
import scipy
import scipy.io as sio

SFREQ = 500.0
BEFORE_104 = "cf174ec^"  # parent of cf174ec, the 1.0.4 commit that set trial_type to value
SOURCE = {  # BIDS session -> EEG.zip folder, file name after "sXX "
    "nomri": ("EEG no MRI", "EEG-MRI R{run} EVT CRP SMP BPF.set"),
    "simult": ("EEG during fMRI", "EEG+MRI R{run} EVT GRA CRP SMP BPF PAS.set"),
    "outside": ("EEG outside MRI room", "EEG+MRI extra EVT SMP BPF.set"),
    "intra": ("EEG inside scanner preacquisition", "EEG+MRI intra EVT SMP BPF.set"),
}
TRIAL_TYPES = {"isCue": "cue", "isStimulus": "stimulus", "isResponse": "response"}
COLUMNS = {  # new events.tsv column -> {EEG.event flag: level}
    "cue": {"isCueLeft": "left", "isCueRight": "right", "isCueCentral": "central",
            "isAfterCueLeft": "left", "isAfterCueRight": "right", "isAfterCueCentral": "central"},
    "target": {"isTargetLeft": "left", "isTargetRight": "right"},
    "single_double": {"isSingle": "single", "isDouble": "double"},
    "csi": {"isShortCSI": "short", "isLongCSI": "long"},
    "dimming": {"isDimmVertical": "vertical", "isDimmHorizontal": "horizontal"},
}
FLAGS = [*TRIAL_TYPES, *(flag for levels in COLUMNS.values() for flag in levels)]
JSON_VALUE = {"Description": "Event type (EEG.event.type) of the event in the source EEGLAB .set file "
                             "(Zenodo 10.5281/zenodo.1507643, EEG.zip), trailing spaces removed. "
                             "Numeric types equal the event's EEG.event.byteCode."}
JSON_TASK = {
    "trial_type": {
        "Description": "Event class from the EEG.event flags isCue, isStimulus and isResponse of the source .set; "
                       "events with none of these flags set keep their type, as in value.",
        "Levels": {"cue": "isCue = 1 (value 243, 244 or 245)", "stimulus": "isStimulus = 1 (value 1-192)",
                   "response": "isResponse = 1 (value 254 or 255)"}
                  | {kind: f"type {kind} (none of the three flags set)" for kind in ("241", "242", "QRS", "R128", "__", "0, Impedance")}
                  | {"boundary": "type boundary (flag fields empty)"},
    },
    "cue": {"Description": "Cue side, from EEG.event.isCueLeft/isCueRight/isCueCentral on cue rows and "
                           "isAfterCueLeft/isAfterCueRight/isAfterCueCentral on stimulus rows; n/a on other rows.",
            "Levels": {"left": "isCueLeft or isAfterCueLeft = 1", "right": "isCueRight or isAfterCueRight = 1",
                       "central": "isCueCentral or isAfterCueCentral = 1"}},
    "target": {"Description": "From EEG.event.isTargetLeft/isTargetRight (stimulus rows); n/a on other rows.",
               "Levels": {"left": "isTargetLeft = 1", "right": "isTargetRight = 1"}},
    "single_double": {"Description": "From EEG.event.isSingle/isDouble (stimulus rows); n/a on other rows.",
                      "Levels": {"single": "isSingle = 1", "double": "isDouble = 1"}},
    "csi": {"Description": "From EEG.event.isShortCSI/isLongCSI (stimulus rows); n/a on other rows.",
            "Levels": {"short": "isShortCSI = 1", "long": "isLongCSI = 1"}},
    "dimming": {"Description": "From EEG.event.isDimmVertical/isDimmHorizontal (stimulus rows); n/a on other rows.",
                "Levels": {"vertical": "isDimmVertical = 1", "horizontal": "isDimmHorizontal = 1"}},
}
JSON_REST = {"trial_type": {"Description": "Same as value: the events of this recording's source .set have no "
                                           "isCue, isStimulus or isResponse fields."}}

clone, zenodo = Path(sys.argv[1]), Path(sys.argv[2])
out = Path(sys.argv[3]) if len(sys.argv) > 3 else None


def git(*args: str) -> str:
    return subprocess.run(["git", "-C", str(clone), *args], capture_output=True, text=True, check=True).stdout


def released(rel: str, ref: str = "origin/main") -> str | None:
    known = git("ls-tree", "--name-only", ref, rel).strip()
    return git("show", f"{ref}:{rel}") if known else None


def tsv_rows(text: str) -> tuple[list[str], list[list[str]]]:
    lines = text.split("\n")
    assert lines[-1] == "", "no final newline"
    return lines[0].split("\t"), [line.split("\t") for line in lines[1:-1]]


def flags_of(event) -> dict[str, int | None]:
    """EEG.event flags; None if the field is absent or empty."""
    values = {flag: getattr(event, flag, None) for flag in FLAGS}
    return {flag: None if v is None or np.size(v) == 0 else int(v) for flag, v in values.items()}


def encode(kind: str, flags: dict[str, int | None]) -> tuple[str, dict[str, str]]:
    on = [TRIAL_TYPES[f] for f in TRIAL_TYPES if flags[f] == 1]
    assert len(on) <= 1, f"{on}: more than one of {list(TRIAL_TYPES)}"
    columns = {}
    for column, levels in COLUMNS.items():
        set_levels = [level for flag, level in levels.items() if flags[flag] == 1]
        assert len(set_levels) <= 1, f"{column}: {set_levels}"
        columns[column] = set_levels[0] if set_levels else "n/a"
    return (on[0] if on else kind), columns


def decode(trial_type: str, columns: dict[str, str]) -> dict[str, int]:
    flags = {flag: int(trial_type == level) for flag, level in TRIAL_TYPES.items()}
    for column, levels in COLUMNS.items():
        for flag, level in levels.items():
            after = flag.startswith("isAfterCue")
            matches = columns[column] == level and (column != "cue" or after == (trial_type == "stimulus"))
            flags[flag] = int(matches)
    return flags


def group(kind: str) -> str:
    if kind.isdigit() and 1 <= int(kind) <= 192:
        first = (int(kind) - 1) // 48 * 48 + 1
        return f"{first}-{first + 47}"
    return kind


def order(kind: str) -> tuple[int, str]:
    number = kind.split("-")[0]
    return (int(number), kind) if number.isdigit() else (1000, kind)


listing = {e["name"]: e for e in json.loads((zenodo / "listings" / "EEG.zip.json").read_text("utf8"))}
record = {f["key"]: f for f in json.loads((zenodo / "record.json").read_text("utf8"))["files"]}
readme_md5 = hashlib.md5((zenodo / "files" / "README.txt").read_bytes()).hexdigest()
print("nm001740 origin/main:", git("rev-parse", "origin/main").strip(), " HEAD:", git("rev-parse", "HEAD").strip(),
      f" {BEFORE_104}:", git("rev-parse", BEFORE_104).strip())
print("numpy", np.__version__, "scipy", scipy.__version__)
print(f"Zenodo {record['EEG.zip']['links']['self']}: size {record['EEG.zip']['size']}, {record['EEG.zip']['checksum']}"
      " (whole archive; not checked, only members are present)")
print(f"README.txt md5 {readme_md5} = record: {'md5:' + readme_md5 == record['README.txt']['checksum']}")

rows, totals, by_value, codes, levels, byte_codes, stripped = [], Counter(), Counter(), Counter(), Counter(), Counter(), Counter()
main_jsons, main_levels, empty_flags, in_levels, rest_types = Counter(), set(), Counter(), 0, {}
for vmrk_path in sorted(p for p in git("ls-files").splitlines() if p.endswith("_eeg.vmrk")):
    stem = vmrk_path.removesuffix("_eeg.vmrk")
    entities = dict(part.split("-", 1) for part in Path(stem).name.split("_"))
    sub, ses, run = entities["sub"], entities["ses"], entities.get("run")
    folder, name = SOURCE[ses]
    member = f"EEG/{folder}/s{sub}/s{sub} {name.format(run=run)}"
    blob = (zenodo / "members" / "EEG.zip" / member).read_bytes()
    entry = listing[member]
    archive_ok = zlib.crc32(blob) == entry["crc"] and len(blob) == entry["usize"]
    eeg = sio.loadmat(zenodo / "members" / "EEG.zip" / member, squeeze_me=True, struct_as_record=False,
                      variable_names=["EEG"])["EEG"]
    events = [e for e in np.atleast_1d(eeg.event)] if np.size(eeg.event) else []
    sidecar = json.loads(released(f"{stem}_eeg.json"))
    header_ok = (eeg.srate == sidecar["SamplingFrequency"] == SFREQ and eeg.nbchan == sidecar["EEGChannelCount"]
                 and eeg.pnts - 1 == round(sidecar["RecordingDuration"] * SFREQ))
    kinds = [str(e.type) for e in events]
    latency = np.array([float(e.latency) for e in events])
    rank = {kind: i + 1 for i, kind in enumerate(sorted(set(kinds)))}
    markers = [line.split("=", 1)[1].split(",") for line in released(vmrk_path).splitlines() if line.startswith("Mk")]
    tsv_main = released(f"{stem}_events.tsv")
    row = dict(recording=Path(stem).name.replace("_task-gratingorientation", "").replace("_task-rest", " (rest)"),
               source=member.rsplit("/", 1)[1], set_crc_size_eq_zip=archive_ok, set_srate_nbchan_pnts_eq_eeg_json=header_ok,
               set_events=len(events), vmrk_markers=len(markers), events_tsv="yes" if tsv_main else "no")
    totals["recordings"] += 1
    totals["set_crc_size_eq_zip"] += archive_ok
    totals["set_srate_nbchan_pnts_eq_eeg_json"] += header_ok
    if tsv_main is None:
        assert not events and not markers, f"{stem}: {len(events)} .set events, {len(markers)} markers, no events.tsv"
        rows.append(row)
        continue
    header, main = tsv_rows(tsv_main)
    assert header == ["onset", "duration", "trial_type", "value", "sample"] and len(main) == len(events) == len(markers), stem
    sample = np.array([int(r[4]) for r in main])
    value = [r[3] for r in main]
    task = "isCue" in events[0]._fieldnames
    new_rows, n_lossless = [], 0
    for e, kind, r in zip(events, kinds, main):
        flags = flags_of(e)
        trial_type, columns = encode(kind.strip(), flags)
        new_rows.append([r[0], r[1], trial_type, kind.strip(), r[4], *(columns.values() if task else [])])
        if task:
            n_lossless += decode(trial_type, columns) == {f: v or 0 for f, v in flags.items()}
            if any(v is None for v in flags.values()):
                empty_flags[kind] += 1
            in_levels += trial_type in JSON_TASK["trial_type"]["Levels"]
            codes[(group(kind.strip()), trial_type, columns["cue"], columns["target"])] += 1
            levels.update((c, v) for c, v in columns.items() if v != "n/a")
        if kind.strip().isdigit():
            byte_codes["numeric type = byteCode"] += float(e.byteCode) == int(kind)
            byte_codes["numeric types"] += 1
        else:
            byte_codes[f"non-numeric, byteCode {f'empty ({kind})' if np.size(e.byteCode) == 0 else repr(float(e.byteCode))}"] += 1
        if kind != kind.strip():
            stripped[repr(kind)] += 1
    if not task:
        rest_types[row["recording"]] = dict(Counter(kinds)) | {"flag fields": any(f in events[0]._fieldnames for f in FLAGS)}
    for v, kind in zip(value, kinds):
        by_value[(v, ses, kind.strip())] += 1
    text = "\t".join(header + list(COLUMNS) * task) + "\n" + "".join("\t".join(r) + "\n" for r in new_rows)
    main_json = released(f"{stem}_events.json")
    main_jsons[hashlib.md5(main_json.encode()).hexdigest()] += 1
    main_levels.add(len(json.loads(main_json)["trial_type"].get("Levels", {})))
    description = json.loads(main_json)
    description = {k: description[k] for k in ("onset", "duration", "sample")} | {"value": JSON_VALUE} | (JSON_TASK if task else JSON_REST)
    json_text = json.dumps(description, indent=2, ensure_ascii=False) + "\n"
    if out is not None:
        for suffix, content in (("_events.tsv", text), ("_events.json", json_text)):
            (out / f"{stem}{suffix}").parent.mkdir(parents=True, exist_ok=True)
            (out / f"{stem}{suffix}").write_text(content, "utf8")
    head_header, head = tsv_rows((clone / f"{stem}_events.tsv").read_text("utf8"))
    before_text = released(f"{stem}_events.tsv", BEFORE_104)
    before = tsv_rows(before_text)[1] if before_text is not None else []
    checks = dict(
        rows=len(main),
        in_order_sample_within_half_of_latency_minus_1=int((np.abs(sample - (latency - 1)) <= 0.5).sum()),
        onset_eq_sample_over_500=sum(abs(float(r[0]) - int(r[4]) / SFREQ) < 1e-9 for r in main),
        main_value_eq_rank_of_type=sum(int(v) == rank[k] for v, k in zip(value, kinds)),
        main_trial_type_eq_value=sum(r[2] == r[3] for r in main),
        vmrk_code_eq_main_value_position_eq_sample_plus_1=sum(
            int(m[1][1:]) == int(v) and int(m[2]) == s + 1 for m, v, s in zip(markers, value, sample)),
        v103_trial_type_eq_type=sum(r[2] == k for r, k in zip(before, kinds)) if len(before) == len(kinds) else 0,
        head_onset_duration_sample_eq_main=sum(h[0:2] + h[4:5] == r[0:2] + r[4:5] for h, r in zip(head, main)) if len(head) == len(main) else 0,
        head_value_eq_type=sum(h[3] == k.strip() for h, k in zip(head, kinds)) if len(head) == len(main) else 0,
        flags_lossless=n_lossless if task else "n/a",
    )
    row |= checks | dict(
        distinct_types=len(rank), head_tsv_eq_generated=(clone / f"{stem}_events.tsv").read_text("utf8") == text,
        head_json_eq_generated=(clone / f"{stem}_events.json").read_text("utf8") == json_text)
    for k, v in checks.items():
        if v != "n/a":
            totals[k] += v
    totals["task events"] += len(main) if task else 0
    totals["head_tsv_eq_generated"] += row["head_tsv_eq_generated"]
    totals["head_json_eq_generated"] += row["head_json_eq_generated"]
    totals["events_tsv"] += 1
    rows.append(row)

keys = list(dict.fromkeys(k for row in rows for k in row))
print(f"\n{len(rows)} of {len(rows)} recordings\n\n| " + " | ".join(keys) + " |\n|" + "---|" * len(keys))
for row in rows:
    print("| " + " | ".join(str(row.get(k, "")) for k in keys) + " |")
print("\ntotals:\n\n| check | count |\n|---|---|")
for k, v in totals.items():
    print(f"| {k} | {v} |")
print(f"\nmain events.json: {sum(main_jsons.values())} files, {len(main_jsons)} distinct, trial_type Levels keys {sorted(main_levels)}")
print(f"task-run events with empty flag fields (counted as 0 in flags_lossless): {dict(empty_flags)}")
print(f"task-run trial_type values that are a key of the events.json trial_type Levels: {in_levels} of {totals['task events']}")
print("rest recordings with events (types):", rest_types)
print("type stripped of spaces:", dict(stripped))
print("byteCode:", dict(byte_codes))
ambiguous = Counter(v for v, k in {(v, k) for v, _, k in by_value})
print(f"\nmain `value`: {len(ambiguous)} distinct, {sum(n > 1 for n in ambiguous.values())} stand for more than one source type")
print("main value 113:", {f"{ses} -> {k}": n for (v, ses, k), n in sorted(by_value.items()) if v == "113"})
print("\nsource type -> new trial_type, cue, target (task runs):\n\n| source type | trial_type | cue | target | events |\n|---|---|---|---|---|")
for (g, t, c, tg), n in sorted(codes.items(), key=lambda x: (order(x[0][0]), x[0][1:])):
    print(f"| {g} | {t} | {c} | {tg} | {n} |")
print("\nnew column levels (task runs):", dict(sorted(levels.items())))
