#!/usr/bin/env python3
"""Build a commit-pinned Firbrook source snapshot for the semantic audit.
No semantic findings or audit cursor are created by this program.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import re
import subprocess
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = "10 Welten/Firbrook"
OWN = ROOT + "/Werkzeuge/ChatGPT"
TECH = OWN + "/Technische_Pruefung"
TEXT_SUFFIXES = {".md", ".json", ".py", ".csv", ".tsv", ".base", ".yaml", ".yml", ".txt", ".toml", ".dot"}
DERIVED = {"Grafiken", "Plaene", "Pläne", "Garderobe", "Stichworte"}
# These are source-package exclusions only. Mixed documents remain available;
# the daily semantic/technical scope is defined by the work rules.
OUTSIDE = re.compile(r"natur.und.klima|geologie|kartografie|stadtplan|lageplan|strassenregister|haltestellenregister|ortsnamensregister|fauna|flora", re.I)


def git(*args):
    return subprocess.check_output(["git", *args])


def tracked(commit):
    result = {}
    for entry in git("ls-tree", "-r", "-z", commit, "--", ROOT, ".github/nachtpruefung", "00 Inbox").split(b"\0"):
        if not entry:
            continue
        header, path = entry.split(b"\t", 1)
        mode, kind, sha = header.decode("ascii").split()
        if kind == "blob" and mode in ("100644", "100755"):
            result[path.decode("utf-8")] = sha
    return result


def source_path(path):
    if not path.startswith(ROOT + "/"):
        return False
    rel = path[len(ROOT) + 1:]
    if rel.split("/")[0] in DERIVED:
        return False
    if path.startswith(OWN + "/"):
        return path in {OWN + "/README.md", OWN + "/stand.json", OWN + "/persoenliche_terminkalender.py"}
    return Path(path).suffix.lower() in TEXT_SUFFIXES and not OUTSIDE.search(rel) and not re.search(r"Vorbild", Path(path).name, re.I)


def blob(commit, path):
    return git("show", f"{commit}:{path}")


def dump(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps(obj, ensure_ascii=False, indent=2) + "\n"
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(data, encoding="utf-8")
    temporary.replace(path)


def baseline_from(stand):
    daily = stand.get("daily_audit") or {}
    # Partial runs must NOT advance the outstanding change comparison.
    if daily.get("status") == "partial":
        return daily.get("change_baseline")
    return daily.get("source_commit") or (stand.get("last_full_audit") or {}).get("source_commit")


def build(dest, manifest_path):
    if dest.exists() and any(dest.iterdir()):
        raise RuntimeError("snapshot destination must be empty")
    dest.mkdir(parents=True, exist_ok=True)
    commit = git("rev-parse", "HEAD").decode().strip()
    now = dt.datetime.now(dt.timezone.utc)
    tree = tracked(commit)
    errors = []
    baseline = None
    changes = []
    try:
        stand = json.loads(blob(commit, OWN + "/stand.json"))
        baseline = baseline_from(stand)
        if not baseline:
            raise ValueError("no verified semantic baseline")
        if not re.fullmatch(r"[a-f0-9]{40}", baseline):
            raise ValueError("invalid semantic baseline")
        git("merge-base", "--is-ancestor", baseline, commit)
        # NUL-delimited paths, no heuristics that silently lose renames:
        # --no-renames represents each rename as deletion plus addition.
        diff = git("diff", "--name-status", "-z", "--no-renames", baseline, commit, "--", ROOT)
        items = diff.decode("utf-8").split("\0")
        for i in range(0, len(items)-1, 2):
            status, path = items[i:i+2]
            changes.append({"status": status, "path": path, "in_source_package": source_path(path)})
    except (OSError, ValueError, TypeError, KeyError, subprocess.CalledProcessError) as e:
        errors.append({"phase": "semantic_baseline", "error": str(e)})
    files = []
    for path, sha in sorted(tree.items()):
        if not source_path(path):
            continue
        try:
            content = blob(commit, path)
            # Verify UTF-8 before labeling it a text source; no transformations.
            content.decode("utf-8")
            output = dest / "sources" / path
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_bytes(content)
            files.append({"path": path, "blob_sha": sha, "bytes": len(content), "sha256": hashlib.sha256(content).hexdigest()})
        except (OSError, UnicodeError, subprocess.CalledProcessError) as e:
            errors.append({"phase": "source_read", "path": path, "error": str(e)})
    required = {OWN + "/README.md", OWN + "/stand.json", ROOT + "/Bände/Rahmenfestlegung.md",
                ROOT + "/Bände/Ausnahmenregister.md", ROOT + "/Werkzeuge/personen_ids.json"}
    for path in sorted(required - {x["path"] for x in files}):
        errors.append({"phase": "required_source", "path": path, "error": "missing from snapshot"})
    technical = {"workflow_step": os.environ.get("TECHNICAL_OUTCOME", "unknown"), "path": TECH + "/latest.json"}
    try:
        data = Path(technical["path"]).read_bytes()
        audit = json.loads(data)
        technical.update({k: audit.get(k) for k in ("source_commit", "created_at", "status", "inventory", "errors")})
        if technical["source_commit"] != commit:
            raise ValueError("technical output is stale: source_commit differs")
        (dest / "technical-latest.json").write_bytes(data)
        if technical["workflow_step"] != "success" or technical["status"] != "implemented_rules_completed":
            raise ValueError("technical audit not fully successful")
    except (OSError, ValueError, KeyError) as e:
        errors.append({"phase": "technical_result", "error": str(e)})
    # Claude reports may cover all worlds; do not duplicate or archive them.
    # Provide commit-pinned paths for the current stand and newest report.
    claude_paths = [p for p in tree if p.startswith(".github/nachtpruefung/") and p.endswith((".json", ".py", ".md"))]
    reports = sorted((p for p in tree if re.match(r"00 Inbox/Nachtprüfung \d{4}-\d{2}-\d{2}.*\.md$", p)))
    if not reports:
        errors.append({"phase": "claude_report", "error": "no current report path found"})
    artifact_name = "firbrook-pruefgrundlage-" + os.environ.get("GITHUB_RUN_ID", "local") + "-" + os.environ.get("GITHUB_RUN_ATTEMPT", "1")
    inventory = [{"path": p, "blob_sha": s, "in_source_package": source_path(p)}
                 for p, s in sorted(tree.items()) if p.startswith(ROOT + "/")]
    dump(dest / "source-index.json", {"source_commit": commit, "files": files, "firbrook_inventory": inventory})
    manifest = {
        "schema": 1, "source_commit": commit, "created_at": now.isoformat(),
        "local_date": now.astimezone(ZoneInfo("Europe/Berlin")).date().isoformat(),
        "status": "partial" if errors else "ready",
        "semantic_change_baseline": baseline,
        "change_inventory": changes,
        "source_package": {"artifact_name": artifact_name, "workflow_run_id": os.environ.get("GITHUB_RUN_ID"),
                           "files": len(files), "bytes": sum(x["bytes"] for x in files),
                           "index": "source-index.json", "retention_days": 2},
        "technical": technical,
        "claude": {"stand_path": ".github/nachtpruefung/stand.json",
                   "structure_paths": sorted(claude_paths), "latest_report_path": reports[-1] if reports else None},
        "errors": errors,
        "limitations": ["Source delivery is not a semantic audit; no findings or coverage advanced.",
                        "Inventory includes excluded paths for change transparency only; do not review excluded areas.",
                        "Mixed source documents are not authorization to inspect excluded subjects.",
                        "If newer HEAD changes primary sources, compare and fetch those changes directly.",
                        "No dated audit reports copied into the package; retrieve latest Claude report directly."],
    }
    dump(dest / "manifest.json", manifest)
    dump(manifest_path, manifest)
    print(json.dumps({"source_commit": commit, "status": manifest["status"], "files": len(files),
                      "changes": len(changes), "errors": errors}, ensure_ascii=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dest", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, default=Path(TECH) / "uebergabe.json")
    args = parser.parse_args()
    build(args.dest, args.manifest)
