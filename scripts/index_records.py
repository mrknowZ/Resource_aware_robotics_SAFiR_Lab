#!/usr/bin/env python3
"""Regenerate the Markdown indexes of experiments/, results/ and datasets/.

Writes three files, each a table with one row per top-level folder:

  experiments/INDEX.md  every folder in experiments/, tracked in git or not:
                        kind, tag, environment, key numbers from metadata.json,
                        gate result, validity flags, whether the raw streams are
                        present on this machine, and which results/ folders cite it.
  results/INDEX.md      every folder in results/: date, a one-line summary taken
                        from its own write-up, and status keywords.
  datasets/INDEX.md     every folder in datasets/ (added 2026-10-11): domain and sample
                        count from its dataset.json, a status by the rules in
                        build_datasets_index(), and which results/ folders cite it.

Everything is read from files on disk (and `git ls-files` for the tracked
counts). Nothing is guessed beyond the documented NAME_HINTS and WRITEUP_FLAGS
below: a value that cannot be found is shown as "unknown" or "-". The "validity" column only reports flags that are written down (a folder
name containing INVALID, imu_rows = 0, a recorded stuck reason, a provenance
note, ...). "no flag" means no such flag was found, NOT that the folder was
checked and found valid.

The output is deterministic (sorted, no timestamps), so running it twice gives
identical files.

Usage (system python3, standard library only, from anywhere):
    python3 scripts/index_records.py
    python3 scripts/index_records.py --dry-run     # print, do not write
"""
import argparse
import json
import re
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
EXP = REPO / "experiments"
RES = REPO / "results"
DSET = REPO / "datasets"

MAX_TEXT_BYTES = 2_000_000          # skip bigger files when looking for citations
SKIP_DIRS_FOR_CITES = {"patches", "dataset", "imports", "staging", "logs", "features"}

# Environment hints read from a folder NAME. Used only when metadata.json and
# session.json give nothing. Each hint says where the meaning of the name is
# written down, so the reader can check it.
NAME_HINTS = [
    (r"cesium", "Cesium (name)"),
    (r"(^|_)ra01(_|$)", "Rural Australia Example_01 (name; results/20260924_ra01_test)"),
    (r"(^|_)ra03(_|$)", "Rural Australia Example_03 (name; results/20260924_ra03_test)"),
    (r"ue54_parity", "Cesium CityMapCalibrated, UE 5.4 (name; results/20260924_ue54_verification)"),
    (r"landscape", "custom UE landscape (name)"),
    (r"warehouse", "Gazebo J100 warehouse (name)"),
    (r"ue54", "UE 5.4 editor/launch (name)"),
]

# Exclusions and warnings that are written only in a results/ write-up, keyed by
# the capture's YYYYMMDD_HHMMSS stamp. Copied from the cited file; add a new
# entry here whenever a write-up excludes or invalidates a capture.
WRITEUP_FLAGS = {
    "20260920_112745": "robot never moved, median speed 0.001 m/s "
                       "[results/20260921_capture_yield_diagnosis/RESULTS.md]",
    "20260924_001421": "R05: session record says fail (raw IMU spacing, scored before the gate was "
                       "redefined); the write-up re-scored it against the final gates and used it "
                       "[results/20260924_cesium10_eval/RESULTS.md]",
    "20260924_002719": "R12 excluded: IMU gate failed 3/3 [results/20260924_cesium10_eval/RESULTS.md]",
    "20260924_003056": "R12 excluded: IMU gate failed 3/3 [results/20260924_cesium10_eval/RESULTS.md]",
    "20260924_003424": "R12 excluded: IMU gate failed 3/3 [results/20260924_cesium10_eval/RESULTS.md]",
    "20260924_014009": "NO1 route excluded from round 2: Husky fell through the world twice "
                       "[results/20260924_round2_eval_by_run/RESULTS.md]",
    "20260924_014543": "NO1 route excluded from round 2: Husky fell through the world twice "
                       "[results/20260924_round2_eval_by_run/RESULTS.md]",
    "20260924_021957": "SW4 excluded from round 2: drone started on the ground and passed ~1 m from the "
                       "Husky, 46 m/s^2 jolt, probable collision, labels contaminated "
                       "[results/20260924_round2_eval_by_run/RESULTS.md]",
}


# ---------------------------------------------------------------- helpers
def load_json(path):
    try:
        return json.loads(path.read_text())
    except Exception:
        return None


def md_cell(value):
    """Make a value safe inside a Markdown table cell."""
    s = "-" if value is None or value == "" else str(value)
    return s.replace("|", "\\|").replace("\n", " ").strip()


def fmt_num(v):
    if isinstance(v, float):
        return f"{v:g}"
    return str(v)


def date_from_name(name):
    m = re.match(r"^(\d{4})(\d{2})(\d{2})(?:[T_](\d{2})(\d{2})(\d{2})Z?)?", name)
    if not m:
        return None, None
    date = f"{m.group(1)}-{m.group(2)}-{m.group(3)}"
    time = f"{m.group(4)}:{m.group(5)}:{m.group(6)}" if m.group(4) else None
    return date, time


def first_git_date(path):
    try:
        out = subprocess.run(
            ["git", "log", "--diff-filter=A", "--format=%ad", "--date=short", "--", str(path)],
            cwd=REPO, capture_output=True, text=True, timeout=30).stdout.split()
        return out[-1] if out else None
    except Exception:
        return None


def git_tracked_counts(top):
    """{first-level folder name: number of tracked files} under REPO/top."""
    counts = {}
    try:
        out = subprocess.run(["git", "ls-files", "-z", "--", top], cwd=REPO,
                             capture_output=True, text=True, timeout=60).stdout
    except Exception:
        return None
    for p in out.split("\0"):
        parts = p.split("/")
        if len(parts) >= 3:
            counts[parts[1]] = counts.get(parts[1], 0) + 1
    return counts


def count_files(folder):
    n = 0
    for p in folder.rglob("*"):
        if p.is_file():
            n += 1
    return n


def first_heading_and_paragraph(path):
    try:
        lines = path.read_text(errors="replace").splitlines()
    except Exception:
        return None, None
    heading, para, i = None, [], 0
    for i, ln in enumerate(lines):
        if ln.startswith("#"):
            heading = ln.lstrip("#").strip()
            break
    for ln in lines[i + 1:] if heading else lines:
        s = ln.strip()
        if not s:
            if para:
                break
            continue
        if s.startswith((">", "|", "```", "#", "**Date", "Date:", "- ", "* ", "·")):
            if para:
                break
            continue
        para.append(s)
    return heading, " ".join(para) if para else None


def shorten(text, n):
    if text is None:
        return None
    text = re.sub(r"\s+", " ", text).strip()
    return text if len(text) <= n else text[: n - 3].rstrip() + "..."


# ---------------------------------------------------------------- experiments
def kind_of(name, folder):
    if name.startswith("_GENUINE_STUCK"):
        return "other"
    if name.endswith("_capture"):
        return "capture"
    if name.endswith("_session"):
        return "session"
    if name.endswith("_survey"):
        return "survey"
    files = {p.name for p in folder.iterdir()} if folder.is_dir() else set()
    if (re.search(r"first_launch|fab_editor|sim_start", name)
            or (files and files <= {"unreal.log", "editor.log", "start.log"})):
        return "sim_start"
    return "other"


def tag_of(name, kind):
    t = name
    t = re.sub(r"^\d{8}T\d{6}Z_", "", t)
    t = re.sub(r"^\d{8}_\d{6}_", "", t)
    t = re.sub(r"^\d{8}_", "", t)          # session date repeated inside the tag
    for suf in ("_capture", "_session", "_survey"):
        if kind != "other" and t.endswith(suf):
            t = t[: -len(suf)]
    return t or name


def load_sessions():
    """capture folder name -> (session name, run record); session name -> session dict."""
    by_capture, sessions = {}, {}
    for sj in sorted(EXP.glob("*_session/session.json")):
        d = load_json(sj)
        if not isinstance(d, dict):
            continue
        sessions[sj.parent.name] = d
        for run in d.get("runs", []) or []:
            cap = run.get("capture")
            if cap:
                by_capture[Path(cap).name] = (sj.parent.name, run)
    return by_capture, sessions


def manifest_fields(folder):
    """status / classification / simulator lines from a manifest.yaml (no YAML parser)."""
    out = {}
    mf = folder / "manifest.yaml"
    if not mf.is_file():
        return out
    for ln in mf.read_text(errors="replace").splitlines():
        m = re.match(r"^(status|classification):\s*(\S.*)$", ln)
        if m and m.group(1) not in out:
            out[m.group(1)] = m.group(2).strip()
        m = re.match(r"^\s+simulator:\s*(\S.*)$", ln)
        if m and "simulator" not in out:
            out["simulator"] = m.group(1).strip()
    return out


def environment(name, meta, session_rec, session_self, manifest):
    if isinstance(meta, dict) and meta.get("map"):
        return f"{meta['map']} (metadata; recorder constant)"
    if session_rec:
        sname, _ = session_rec
        return f"{SESSIONS[sname].get('map', 'unknown')} (session.json of {sname}; recorder constant)"
    if session_self and session_self.get("map"):
        return f"{session_self['map']} (session.json; recorder constant)"
    if manifest.get("simulator"):
        return f"{manifest['simulator']} (manifest.yaml)"
    low = name.lower()
    for pat, label in NAME_HINTS:
        if re.search(pat, low):
            return label
    return "unknown"


def key_numbers(meta):
    if not isinstance(meta, dict):
        return "-"
    parts = []
    if "frames" in meta:
        s = f"frames {meta['frames']}"
        if "frames_with_husky_in_footprint" in meta:
            s += f" ({meta['frames_with_husky_in_footprint']} with Husky)"
        parts.append(s)
    if "imu_rows" in meta:
        parts.append(f"imu_rows {meta['imu_rows']}")
    elif "imu_samples" in meta:
        parts.append(f"imu_samples {meta['imu_samples']}")
    if "hover_agl_m" in meta:
        parts.append(f"AGL {fmt_num(meta['hover_agl_m'])} m")
    if meta.get("max_distance_m") is not None:
        parts.append(f"max {fmt_num(meta['max_distance_m'])} m")
    return ", ".join(parts) if parts else "-"


def gate_result(folder, session_rec):
    chk = load_json(folder / "check.json")
    if isinstance(chk, dict) and "gate_failures" in chk:
        f = chk["gate_failures"]
        return ("pass" if not f else "fail: " + "; ".join(map(str, f))) + " (check.json)"
    par = load_json(folder / "parity.json")
    if isinstance(par, dict):
        new = par.get("ue_5_4") or {}
        if "gate_failures" in new:
            f = new["gate_failures"]
            return ("pass" if not f else "fail: " + "; ".join(map(str, f))) + " (parity.json, UE 5.4 side)"
    gr = load_json(folder / "gate_result.json")
    if isinstance(gr, dict) and gr:
        failed = [k for k, v in gr.items() if isinstance(v, dict) and v.get("pass") is False]
        return ("pass" if not failed else "fail: " + "; ".join(failed)) + " (gate_result.json)"
    if session_rec:
        sname, run = session_rec
        f = run.get("gate_failures")
        res = run.get("result", "?")
        detail = f"{res}" + (": " + "; ".join(map(str, f)) if f else "")
        return f"{detail} (session.json of {sname})"
    return "-"


def session_gate_summary(session_self):
    runs = (session_self or {}).get("runs") or []
    if not runs:
        return "-"
    counts = {}
    for r in runs:
        res = str(r.get("result", "unknown")).split(":")[0].strip()   # "transfer failed: stuck near ..." -> "transfer failed"
        counts[res] = counts.get(res, 0) + 1
    order = sorted(counts, key=lambda k: (k != "pass", k != "fail", k))
    return (f"{len(runs)} run records: " + ", ".join(f"{counts[k]} {k}" for k in order)
            + " (session.json)")


def raw_status(folder, kind):
    if kind != "capture":
        return "n/a"
    rgb = folder / "Drone1" / "rgb"
    n_png = sum(1 for _ in rgb.glob("*.png")) if rgb.is_dir() else 0
    imu = folder / "Husky1" / "imu.txt"
    hp = folder / "Husky1" / "pose_world_frame.txt"
    dp = folder / "Drone1" / "pose_world_frame.txt"
    has_imu = imu.is_file() and imu.stat().st_size > 0
    n_pose = sum(1 for p in (hp, dp) if p.is_file() and p.stat().st_size > 0)
    if n_png == 0 and not has_imu and n_pose == 0:
        return "no raw streams"
    return f"rgb {n_png}, imu {'yes' if has_imu else 'NO'}, poses {n_pose}/2"


def pose_flags(folder):
    """Flags computed from Husky1/pose_world_frame.txt (columns t x y z qw qx qy qz)."""
    f = folder / "Husky1" / "pose_world_frame.txt"
    if not f.is_file() or f.stat().st_size == 0:
        return []
    xs, ys, big = [], [], 0.0
    for ln in f.read_text(errors="replace").splitlines():
        parts = ln.split()
        if len(parts) < 4:
            continue
        try:
            x, y, z = float(parts[1]), float(parts[2]), float(parts[3])
        except ValueError:
            continue
        if not all(abs(v) < float("inf") for v in (x, y, z)) or x != x or y != y or z != z:
            big = float("inf")
            continue
        big = max(big, abs(x), abs(y), abs(z))
        xs.append(x); ys.append(y)
    flags = []
    if big > 1e5:
        flags.append(f"Husky pose out of range (max abs x/y/z = {big:.1e} m): physics blow-up or corrupt pose")
    elif len(xs) >= 2 and max(xs) - min(xs) < 0.5 and max(ys) - min(ys) < 0.5:
        flags.append("Husky moved < 0.5 m in its pose log")
    return flags


def validity(name, folder, meta, n_files):
    flags = []
    if "INVALID" in name:
        flags.append("INVALID (" + name.split("INVALID", 1)[1].strip("_").replace("_capture", "") + ")")
    if name.startswith("_GENUINE_STUCK"):
        flags.append("INVALID: Husky never moved (see its README.md)")
    if n_files == 0:
        flags.append("EMPTY: no files")
    if isinstance(meta, dict):
        if meta.get("imu_rows") == 0:
            flags.append("imu_rows = 0 (no IMU)")
        if meta.get("stuck"):
            flags.append(f"stuck: {meta['stuck']}")
    if name.endswith("_capture"):
        flags.extend(pose_flags(folder))
    if (folder / "PROVENANCE_NOTE.md").is_file():
        flags.append("see PROVENANCE_NOTE.md")
    m = re.match(r"^(\d{8}_\d{6})_", name)
    if m and m.group(1) in WRITEUP_FLAGS:
        flags.append(WRITEUP_FLAGS[m.group(1)])
    if name.endswith("_capture") and n_files and not (folder / "clock_reference.txt").is_file():
        flags.append("no clock_reference.txt")
    return "; ".join(flags) if flags else "no flag"


def folder_note(folder, manifest):
    notes = []
    for k in ("status", "classification"):
        if manifest.get(k):
            notes.append(f"manifest {k}: {manifest[k]}")
    for jf in ("audit.json", "manifest.json", "run.json"):
        d = load_json(folder / jf)
        if isinstance(d, dict):
            for k in ("status", "classification"):
                if isinstance(d.get(k), str):
                    notes.append(f"{jf} {k}: {d[k]}")
    for mdname in ("README.md", "experiment.md", "report.md", "experiment_log.md", "validation.md"):
        md = folder / mdname
        if md.is_file():
            h, _ = first_heading_and_paragraph(md)
            if h:
                notes.append(f"{mdname}: {shorten(h, 90)}")
                break
    return "; ".join(notes) if notes else "-"


def citation_texts():
    """{results folder name: concatenated text of its small write-up/record files}."""
    texts = {}
    for d in sorted(p for p in RES.iterdir() if p.is_dir()):
        chunks = []
        for p in d.rglob("*"):
            rel = p.relative_to(d).parts
            if len(rel) > 2 or not p.is_file():
                continue
            if any(part in SKIP_DIRS_FOR_CITES or part.startswith("fold_") for part in rel[:-1]):
                continue
            if p.suffix not in (".md", ".json", ".yaml", ".txt"):
                continue
            if p.name == "README.md" or p.stat().st_size > MAX_TEXT_BYTES:
                continue
            try:
                chunks.append(p.read_text(errors="replace"))
            except Exception:
                pass
        texts[d.name] = "\n".join(chunks)
    for p in sorted(RES.glob("*.md")):
        if p.name not in ("README.md", "INDEX.md"):
            texts[p.name] = p.read_text(errors="replace")
    return texts


def cited_in(name, texts):
    m = re.match(r"^(\d{8}_\d{6})_", name)
    key = m.group(1) if m else name
    hits = [r for r, t in texts.items() if key in t and r != name]
    return ", ".join(hits) if hits else "-"


def build_experiments_index():
    global SESSIONS
    by_capture, SESSIONS = load_sessions()
    tracked = git_tracked_counts("experiments")
    texts = citation_texts()
    rows = []
    for folder in sorted(p for p in EXP.iterdir() if p.is_dir()):
        name = folder.name
        kind = kind_of(name, folder)
        date, time = date_from_name(name)
        if date is None:
            g = first_git_date(folder)
            date = f"{g} (first git commit)" if g else "unknown"
        elif time:
            date = f"{date} {time}"
        meta = load_json(folder / "metadata.json")
        manifest = manifest_fields(folder)
        srec = by_capture.get(name)
        sself = SESSIONS.get(name)
        n_files = count_files(folder)
        n_tr = tracked.get(name, 0) if tracked is not None else None
        gate = session_gate_summary(sself) if kind == "session" else gate_result(folder, srec)
        rows.append([
            f"`{name}`", date, kind, tag_of(name, kind),
            environment(name, meta, srec, sself, manifest),
            key_numbers(meta), gate, validity(name, folder, meta, n_files),
            raw_status(folder, kind),
            "unknown" if n_tr is None else f"{n_tr}/{n_files}",
            cited_in(name, texts), folder_note(folder, manifest),
        ])
    head = ["Folder", "Date (from name)", "Kind", "Tag", "Environment [source]",
            "Key numbers (metadata.json)", "Gate result [source]", "Validity flags",
            "Raw streams on this machine", "Git: tracked/total files",
            "Cited in results/", "Recorded status / first heading"]
    out = [
        "# experiments/ — index",
        "",
        "Generated by `scripts/index_records.py` (`python3 scripts/index_records.py`). "
        "Do not edit by hand: rerun the script after adding or renaming a folder. "
        "What a capture folder contains is explained in [README.md](README.md).",
        "",
        "**Raw streams are local-only.** Images, IMU and pose files of almost every capture are not in git "
        "(see `.gitignore`); git holds only the small record files (metadata.json, check.json, "
        "clock_reference.txt, session files). The *Git* column counts tracked files against files present "
        "here; *Raw streams* says whether the images/IMU/poses exist on this machine.",
        "",
        "Columns:",
        "",
        "- **Date** — read from the folder name (`YYYYMMDD[_HHMMSS]`); folders without a date show the date "
        "of their first git commit, or `unknown`.",
        "- **Kind** — `capture` (`*_capture`), `session` (`*_session`, a route session record), `survey` "
        "(`*_survey`, 60 m top views), `sim_start` (simulator/editor launch logs), `other` (older ROS/Gazebo "
        "experiment records, demos, evaluation code, grouped evidence).",
        "- **Tag** — the name without its timestamp, repeated date and kind suffix.",
        "- **Environment** — from `metadata.json` `map`, else the `session.json` that lists the capture, else "
        "`manifest.yaml`, else a documented hint in the folder name (see `NAME_HINTS` in the script), else "
        "`unknown`. The bracket says which source was used. `recorder constant`: the capture and session "
        "scripts write the map name as a fixed string, they do not read it from the simulator. For example "
        "`scripts/autonomous_avoid_capture.py` always writes `/Game/CityMap`, while the WP5 write-ups say "
        "those captures were on `/Game/CityMapCalibrated`; the true map of those captures is unverified.",
        "- **Key numbers** — `frames` (with Husky in the image footprint), `imu_rows` (older captures: "
        "`imu_samples`, polled rows that include repeats), commanded hover height `hover_agl_m`, route "
        "length limit `max_distance_m`.",
        "- **Gate result** — `gate_failures` from `check.json` / `parity.json` / `gate_result.json`, else the "
        "capture's record in a `session.json`. For session folders: pass/fail count of its run records. "
        "`-` means no gate was recorded (older captures predate the gates).",
        "- **Validity flags** — only flags written down somewhere or computed from the files: `INVALID` in the name, the "
        "`_GENUINE_STUCK_HUSKY_CAPTURES` group, an empty folder, `imu_rows = 0`, a recorded `stuck` reason, a Husky "
        "pose log that is out of range (> 100 km: physics blow-up) or spans < 0.5 m in x and y (never moved), a "
        "`PROVENANCE_NOTE.md`, an exclusion copied from a results/ write-up (listed in `WRITEUP_FLAGS` in the "
        "script, with the file it came from), and `no clock_reference.txt` for captures whose streams were "
        "not stamped on one recorded simulator clock (all captures before 2026-09-22; see README.md). "
        "**`no flag` is not a validation**: it means nothing was written down, not that the capture was checked.",
        "- **Cited in results/** — `results/` folders whose write-ups or record files mention this folder "
        "(by its `YYYYMMDD_HHMMSS` stamp or full name).",
        "",
        "The quarantined fabricated data of 2026-09-17 lives outside this folder "
        "(`_QUARANTINE_FABRICATED_DATA_20260917/`) and is deliberately not indexed as data.",
        "",
        "| " + " | ".join(head) + " |",
        "|" + "---|" * len(head),
    ]
    for r in rows:
        out.append("| " + " | ".join(md_cell(c) for c in r) + " |")
    kinds = {}
    for r in rows:
        kinds[r[2]] = kinds.get(r[2], 0) + 1
    out += ["", f"{len(rows)} folders: " + ", ".join(f"{k} {v}" for k, v in sorted(kinds.items())) + "."]
    return "\n".join(out) + "\n", len(rows)


# ---------------------------------------------------------------- results
SUMMARY_FILES = ("RESULTS.md", "BOOTSTRAP.md", "summary.md", "README.md")
WRITEUP_FILES = ("RESULTS.md", "BOOTSTRAP.md", "summary.md", "SOLUTION_ATTEMPT.md")
KEYWORDS = [
    ("null result", r"\bnull\b|no model (?:predicts|beats)|nothing beats"),
    ("RETRACTED", r"retract"),
    ("INVALID", r"\binvalid\b"),
    ("exploratory", r"exploratory"),
    ("preliminary", r"preliminary"),
    ("superseded", r"\bsuperseded\b"),
    ("interpretation corrected", r"interpretation correction"),
    ("artefact", r"artefact|artifact"),
    ("fixture", r"\bfixture\b"),
    ("aborted", r"\babort"),
]


def results_status(folder):
    found, sources = [], []
    name = folder.name
    if "INVALID" in name:
        found.append("INVALID (name)")
    if "attempt" in name:
        found.append("superseded attempt (name)")
    for fn in WRITEUP_FILES:
        p = folder / fn
        if not p.is_file():
            continue
        lines = p.read_text(errors="replace").splitlines()
        head = "\n".join(lines[:25])
        for label, pat in KEYWORDS:
            if re.search(pat, head, re.I) and label not in found:
                found.append(label)
        title = next((ln for ln in lines if ln.startswith("#")), "")
        if ("verification" not in found
                and (re.search(r"verification", title, re.I)
                     or re.search(r"Status:?\**\s*CONFIRMED", head))):
            found.append("verification")
    bs = load_json(folder / "bootstrap_summary.json")
    if isinstance(bs, dict) and isinstance(bs.get("models"), dict) and bs["models"]:
        learned = [m for m, v in bs["models"].items() if isinstance(v, dict) and v.get("learned")]
        if learned:
            found.append("bootstrap: learned = " + ", ".join(learned))
        elif "null result" in found:
            found[found.index("null result")] = "null result (write-up; bootstrap: no model learned)"
        else:
            found.append("null result (bootstrap: no model learned)")
    for p in sorted(folder.glob("*.json")):
        if p.stat().st_size > MAX_TEXT_BYTES:
            continue
        d = load_json(p)
        if isinstance(d, dict):
            for k in ("status", "classification"):
                v = d.get(k)
                if isinstance(v, str):
                    sources.append(f"{p.name} {k}: {v}")
    return found, sources


def build_results_index():
    tracked = git_tracked_counts("results")
    rows = []
    for folder in sorted(p for p in RES.iterdir() if p.is_dir()):
        name = folder.name
        date, _ = date_from_name(name)
        if date is None:
            g = first_git_date(folder)
            date = f"{g} (first git commit)" if g else "unknown"
        summary, src = None, None
        for fn in SUMMARY_FILES:
            p = folder / fn
            if p.is_file():
                h, para = first_heading_and_paragraph(p)
                if h:
                    for sep in (" — ", " - "):          # README headings repeat the folder name
                        if h.startswith(name + sep):
                            h = h[len(name) + len(sep):]
                    summary = h if len(h) >= 25 or not para else f"{h}: {para}"
                    src = fn
                    break
        summary = f"{shorten(summary, 200)} [{src}]" if summary else "no summary file"
        found, sources = results_status(folder)
        # A dataset.json that labels HERCULES captures `domain: "real"` is a known mislabel
        # (docs/knowledge_base/data_pipeline.md): these are simulator data. Say so in the index,
        # because the copied heading may repeat the word "real".
        for dj in list(folder.glob("dataset.json")) + list(folder.glob("*/dataset.json")):
            if dj.stat().st_size > MAX_TEXT_BYTES * 50:
                continue
            txt = dj.read_text(errors="ignore")
            if '"domain": "real"' in txt and ("HERCULES" in txt or "hercules" in txt or "_capture" in txt):
                found = list(found) + ["SIMULATED (dataset.json says domain 'real' -- known mislabel)"]
                break
        status = ", ".join(found) if found else "-"
        if sources:
            status += "; recorded: " + "; ".join(sources)
        n_files = count_files(folder)
        n_tr = tracked.get(name, 0) if tracked is not None else None
        rows.append([f"`{name}`", date, summary, status,
                     "unknown" if n_tr is None else f"{n_tr}/{n_files}",
                     "yes" if (folder / "README.md").is_file() else "no"])
    head = ["Folder", "Date (from name)", "Summary [file it came from]",
            "Status keywords (name, write-up title block, recorded JSON status)",
            "Git: tracked/total files", "README.md"]
    out = [
        "# results/ — index",
        "",
        "Generated by `scripts/index_records.py` (`python3 scripts/index_records.py`). "
        "Do not edit by hand. What each folder holds, and whether its result is valid, is written in the "
        "folder's own README.md; start with [README.md](README.md).",
        "",
        "**Every model-comparison result in this folder is null or retracted.** No model has shown "
        "terrain awareness on any simulator dataset (one WP5 RMSE win over the constant was a calibration "
        "artefact); see "
        "`docs/status/PROJECT_STATUS_2026-09-24.md`.",
        "",
        "Columns:",
        "",
        "- **Summary** — the first heading of the folder's `RESULTS.md`, else `BOOTSTRAP.md`, else "
        "`summary.md`, else `README.md` (short headings get the first paragraph appended). The file used is "
        "named in brackets. A `[README.md]` summary was written later, from the folder's contents.",
        "- **Status keywords** — text matches, not a verdict: `INVALID`/`attempt` in the folder name; "
        "`null result`, `RETRACTED`, `INVALID`, `exploratory`, `preliminary`, `superseded`, `interpretation "
        "corrected`, `artefact`, `fixture`, `aborted` in the first 25 lines of the original write-ups (RESULTS.md, "
        "BOOTSTRAP.md, summary.md, SOLUTION_ATTEMPT.md); `verification` when the title says so or the "
        "status line says CONFIRMED; `null result (bootstrap: no model learned)` when every model in "
        "`bootstrap_summary.json` has `learned: false`; and `status`/`classification` values recorded in "
        "top-level JSON files, quoted verbatim.",
        "- **Git** — tracked files against files present here. Folds, dataset payloads, imports and "
        "`*_INVALID_*` / `*_attempt*` folders are git-ignored and exist only on this machine.",
        "",
        "| " + " | ".join(head) + " |",
        "|" + "---|" * len(head),
    ]
    for r in rows:
        out.append("| " + " | ".join(md_cell(c) for c in r) + " |")
    loose = [p for p in sorted(RES.iterdir()) if p.is_file() and p.name not in ("README.md", "INDEX.md")]
    if loose:
        out += ["", "## Loose files in results/", "", "| File | First heading |", "|---|---|"]
        for p in loose:
            h, _ = first_heading_and_paragraph(p) if p.suffix == ".md" else (None, None)
            out.append(f"| `{p.name}` | {md_cell(shorten(h, 200))} |")
    out += ["", f"{len(rows)} folders."]
    return "\n".join(out) + "\n", len(rows)


SESSIONS = {}


def build_datasets_index():
    """datasets/INDEX.md. Status rules (only written facts are used):
    INVALID     name or dataset.json status contains "invalid";
    fixture     dataset.json domain is "fixture" (test data, never a result);
    superseded  name contains SUPERSEDED, or a newer version of the same family exists (same name with a higher _vN);
    raw         the field/ folder (real Jackal sessions as recorded);
    in use      cited by at least one results/ folder; otherwise "not cited"."""
    texts = citation_texts(); rows = []
    dirs = sorted(p for p in DSET.iterdir() if p.is_dir())
    fam = {}
    for d in dirs:
        m = re.match(r"^(.*)_v(\d+)([a-z]?)$", d.name)
        if m:
            fam.setdefault(m.group(1), []).append(int(m.group(2)))
    for d in dirs:
        meta = load_json(d / "dataset.json") or {}
        dom = meta.get("domain", "-") if isinstance(meta, dict) else "-"
        smp = meta.get("samples") if isinstance(meta, dict) else None
        n = len(smp) if isinstance(smp, list) else "-"
        st_meta = str(meta.get("status", "")) if isinstance(meta, dict) else ""
        m = re.match(r"^(.*)_v(\d+)([a-z]?)$", d.name)
        cit = cited_in(d.name, texts)
        if "invalid" in d.name.lower() or "invalid" in st_meta.lower():
            status = "INVALID"
        elif dom == "fixture":
            status = "fixture"
        elif "SUPERSEDED" in d.name or (m and int(m.group(2)) < max(fam[m.group(1)])):
            status = "superseded"
        elif d.name == "field":
            status = "raw"
        else:
            status = "in use" if cit != "-" else "not cited"
        rows.append(f"| {md_cell(d.name)} | {md_cell(dom)} | {n} | {status} | {md_cell(shorten(cit, 160))} |")
    head = ["# datasets/ index", "",
            "Generated by `scripts/index_records.py` (`rae index`); do not edit by hand. Datasets are not in git (size).",
            "Status rules: see `build_datasets_index()` (INVALID / fixture / superseded / raw / in use / not cited).",
            "\"not cited\" means no results/ write-up names the folder; it is NOT a judgement of quality.", "",
            "| dataset | domain | samples | status | cited by results/ |", "|---|---|---|---|---|"]
    return "\n".join(head + rows) + "\n", len(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true", help="print the indexes, write nothing")
    a = ap.parse_args()
    for path, (text, n) in ((EXP / "INDEX.md", build_experiments_index()),
                            (RES / "INDEX.md", build_results_index()),
                            (DSET / "INDEX.md", build_datasets_index())):
        if a.dry_run:
            print(text)
            continue
        old = path.read_text() if path.exists() else None
        if old == text:
            print(f"unchanged {path.relative_to(REPO)} ({n} folders)")
        else:
            path.write_text(text)
            print(f"wrote {path.relative_to(REPO)} ({n} folders)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
