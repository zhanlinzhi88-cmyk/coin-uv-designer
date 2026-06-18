#!/usr/bin/env python3
"""Capture built-in image generation outputs without polluting product folders.

Generated candidates are staged outside the product folder first. Only a
user-approved candidate is copied into production/. Rejected candidates are
deleted.
"""

from __future__ import annotations

import argparse
import base64
from dataclasses import dataclass
from datetime import datetime
import json
import os
from pathlib import Path
import shutil


IMAGE_EXTENSIONS = {".png", ".webp", ".jpg", ".jpeg"}
FRONT_FINAL = "front_CMYK_Color_Print_Layer.png"
REVERSE_FINAL = "reverse_CMYK_Color_Print_Layer.png"
CAPTURE_MANIFEST = "builtin_imagegen_capture_manifest.json"


@dataclass(frozen=True)
class Candidate:
    source: Path | None
    source_label: str
    modified_epoch: float
    size_bytes: int
    prompt_preview: str
    payload_b64: str | None = None


def parse_time(value: str) -> datetime:
    normalized = value.strip().replace("Z", "+00:00")
    try:
        return datetime.fromisoformat(normalized)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(
            "Use ISO time, for example 2026-06-18T17:20:00."
        ) from exc


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "List built-in image outputs, stage selected outputs as temporary "
            "candidates, approve candidates into production, or delete rejected candidates."
        )
    )
    parser.add_argument("project_folder", help="Path to the UV coin product folder.")
    parser.add_argument(
        "--after",
        type=parse_time,
        help="Only list image outputs after this ISO timestamp.",
    )
    parser.add_argument(
        "--generated-root",
        help="Override generated image root. Defaults to CODEX_HOME/generated_images or ~/.codex/generated_images.",
    )
    parser.add_argument(
        "--sessions-root",
        help="Override session log root. Defaults to CODEX_HOME/sessions or ~/.codex/sessions.",
    )
    parser.add_argument(
        "--candidate-root",
        help="Override temporary candidate root. Defaults to the OS temp folder.",
    )
    parser.add_argument(
        "--front-index",
        type=int,
        help="1-based index from listed results to stage as front candidate.",
    )
    parser.add_argument(
        "--reverse-index",
        type=int,
        help="1-based index from listed results to stage as reverse candidate.",
    )
    parser.add_argument(
        "--approve-candidate",
        help="Candidate manifest to approve and copy into production/.",
    )
    parser.add_argument(
        "--reject-candidate",
        help="Candidate manifest to reject and delete.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing approved production CMYK files when approving.",
    )
    return parser.parse_args()


def codex_home() -> Path:
    raw = os.environ.get("CODEX_HOME")
    return Path(raw).expanduser() if raw else Path.home() / ".codex"


def generated_root(raw: str | None) -> Path:
    return Path(raw).expanduser().resolve() if raw else (codex_home() / "generated_images").resolve()


def sessions_root(raw: str | None) -> Path:
    return Path(raw).expanduser().resolve() if raw else (codex_home() / "sessions").resolve()


def candidate_root(raw: str | None) -> Path:
    if raw:
        return Path(raw).expanduser().resolve()
    temp = os.environ.get("TEMP") or os.environ.get("TMP")
    return (Path(temp) if temp else Path.home() / "AppData" / "Local" / "Temp").resolve()


def as_epoch(value: datetime) -> float:
    if value.tzinfo is None:
        return value.astimezone().timestamp()
    return value.timestamp()


def parse_event_epoch(raw: object) -> float | None:
    if not isinstance(raw, str) or not raw:
        return None
    try:
        parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed.timestamp()


def list_recent_images(root: Path, after_epoch: float) -> list[Candidate]:
    if not root.is_dir():
        return []
    matches: list[Candidate] = []
    for path in root.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in IMAGE_EXTENSIONS:
            continue
        stat = path.stat()
        if stat.st_mtime > after_epoch:
            matches.append(
                Candidate(
                    source=path,
                    source_label=str(path),
                    modified_epoch=stat.st_mtime,
                    size_bytes=stat.st_size,
                    prompt_preview="filesystem image",
                )
            )
    matches.sort(key=lambda item: item.modified_epoch, reverse=True)
    return matches


def list_session_images(root: Path, after_epoch: float) -> list[Candidate]:
    if not root.is_dir():
        return []
    matches: list[Candidate] = []
    for path in root.rglob("*.jsonl"):
        try:
            if path.stat().st_mtime < after_epoch:
                continue
        except OSError:
            continue
        try:
            handle = path.open("r", encoding="utf-8", errors="ignore")
        except OSError:
            continue
        with handle:
            for line in handle:
                if "image_generation" not in line:
                    continue
                try:
                    entry = json.loads(line)
                except json.JSONDecodeError:
                    continue
                payload = entry.get("payload")
                if not isinstance(payload, dict):
                    continue
                if payload.get("type") not in {"image_generation_end", "image_generation_call"}:
                    continue
                raw_result = payload.get("result")
                if not isinstance(raw_result, str) or not raw_result:
                    continue
                event_epoch = parse_event_epoch(entry.get("timestamp"))
                if event_epoch is None or event_epoch <= after_epoch:
                    continue
                prompt = str(payload.get("revised_prompt") or "")
                call_id = str(payload.get("call_id") or payload.get("id") or "image_generation")
                try:
                    size_bytes = len(base64.b64decode(raw_result, validate=True))
                except Exception:
                    continue
                matches.append(
                    Candidate(
                        source=None,
                        source_label=f"{path}::{call_id}",
                        modified_epoch=event_epoch,
                        size_bytes=size_bytes,
                        prompt_preview=" ".join(prompt.split())[:220],
                        payload_b64=raw_result,
                    )
                )
    deduped: dict[str, Candidate] = {}
    for item in matches:
        deduped[item.source_label] = item
    ordered = list(deduped.values())
    ordered.sort(key=lambda item: item.modified_epoch, reverse=True)
    return ordered


def write_candidate(candidate: Candidate, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    if candidate.source is not None:
        shutil.copy2(candidate.source, target)
        return
    if not candidate.payload_b64:
        raise SystemExit(f"Candidate has no readable image payload: {candidate.source_label}")
    target.write_bytes(base64.b64decode(candidate.payload_b64))


def copy_file(source: Path, target: Path, force: bool) -> None:
    if target.exists() and not force:
        raise SystemExit(f"Output already exists: {target}. Use --force to overwrite.")
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)


def remove_path(path: Path) -> None:
    if path.is_file():
        path.unlink()
    elif path.is_dir():
        shutil.rmtree(path)


def cleanup_candidate_dir(manifest_path: Path, data: dict[str, object]) -> None:
    for key in ("front_candidate", "reverse_candidate"):
        value = data.get(key)
        if isinstance(value, str):
            remove_path(Path(value))
    if manifest_path.exists():
        manifest_path.unlink()
    parent = manifest_path.parent
    try:
        parent.rmdir()
    except OSError:
        pass
    project_candidate_dir = parent.parent
    candidate_root_dir = project_candidate_dir.parent
    if candidate_root_dir.name != "uv-coin-candidates":
        return
    for ancestor in (project_candidate_dir, candidate_root_dir):
        try:
            ancestor.rmdir()
        except OSError:
            pass


def load_candidate_manifest(raw: str, project_dir: Path) -> tuple[Path, dict[str, object]]:
    manifest_path = Path(raw).expanduser().resolve()
    if not manifest_path.is_file():
        raise SystemExit(f"Candidate manifest does not exist: {manifest_path}")
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    recorded_project = Path(str(data.get("project_folder", ""))).resolve()
    if recorded_project != project_dir:
        raise SystemExit(
            f"Candidate belongs to a different project: {recorded_project}. Expected {project_dir}."
        )
    return manifest_path, data


def approve_candidate(project_dir: Path, manifest_raw: str, force: bool) -> None:
    manifest_path, data = load_candidate_manifest(manifest_raw, project_dir)
    front_candidate = Path(str(data.get("front_candidate", ""))).resolve()
    reverse_candidate = Path(str(data.get("reverse_candidate", ""))).resolve()
    if not front_candidate.is_file() or not reverse_candidate.is_file():
        raise SystemExit("Candidate images are missing; cannot approve.")

    production_dir = project_dir / "production"
    front_target = production_dir / FRONT_FINAL
    reverse_target = production_dir / REVERSE_FINAL
    copy_file(front_candidate, front_target, force)
    copy_file(reverse_candidate, reverse_target, force)

    approved = dict(data)
    approved.update(
        {
            "status": "approved",
            "approved_at": datetime.now().isoformat(timespec="seconds"),
            "front_output": str(front_target),
            "reverse_output": str(reverse_target),
            "candidate_cleanup": "candidate images deleted after approval",
        }
    )
    approved.pop("front_candidate", None)
    approved.pop("reverse_candidate", None)
    (production_dir / CAPTURE_MANIFEST).write_text(
        json.dumps(approved, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    cleanup_candidate_dir(manifest_path, data)
    print(f"Approved front CMYK: {front_target}")
    print(f"Approved reverse CMYK: {reverse_target}")
    print(f"Approved capture manifest: {production_dir / CAPTURE_MANIFEST}")


def reject_candidate(project_dir: Path, manifest_raw: str) -> None:
    manifest_path, data = load_candidate_manifest(manifest_raw, project_dir)
    cleanup_candidate_dir(manifest_path, data)
    print("Rejected candidate images deleted.")


def list_outputs(args: argparse.Namespace, after_epoch: float) -> list[Candidate]:
    root = generated_root(args.generated_root)
    session_root = sessions_root(args.sessions_root)
    matches = list_recent_images(root, after_epoch)
    matches.extend(list_session_images(session_root, after_epoch))
    matches.sort(key=lambda item: item.modified_epoch, reverse=True)

    if not matches:
        raise SystemExit(
            "No built-in image generation files or session payloads were found after the requested time. "
            "Regenerate with the built-in image tool and capture immediately after generation."
        )

    print(f"Generated image root: {root}")
    print(f"Session log root: {session_root}")
    print("Recent built-in generated images:")
    for index, item in enumerate(matches, start=1):
        modified = datetime.fromtimestamp(item.modified_epoch).isoformat(timespec="seconds")
        print(f"{index}. {item.source_label} ({item.size_bytes} bytes, {modified})")
        print(f"   prompt: {item.prompt_preview}")
    return matches


def stage_candidates(args: argparse.Namespace, project_dir: Path, matches: list[Candidate]) -> None:
    if args.front_index is None and args.reverse_index is None:
        return
    if args.front_index is None or args.reverse_index is None:
        raise SystemExit("Use both --front-index and --reverse-index when staging candidates.")
    if args.front_index < 1 or args.front_index > len(matches):
        raise SystemExit("--front-index is outside the listed results.")
    if args.reverse_index < 1 or args.reverse_index > len(matches):
        raise SystemExit("--reverse-index is outside the listed results.")

    front_source = matches[args.front_index - 1]
    reverse_source = matches[args.reverse_index - 1]
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    staging_dir = candidate_root(args.candidate_root) / "uv-coin-candidates" / project_dir.name / stamp
    front_candidate = staging_dir / "front_CMYK_Color_Print_Layer.candidate.png"
    reverse_candidate = staging_dir / "reverse_CMYK_Color_Print_Layer.candidate.png"
    write_candidate(front_source, front_candidate)
    write_candidate(reverse_source, reverse_candidate)

    manifest = {
        "status": "candidate",
        "capture_method": "built_in_image_generation_candidate",
        "project_folder": str(project_dir),
        "front_source": front_source.source_label,
        "reverse_source": reverse_source.source_label,
        "front_candidate": str(front_candidate),
        "reverse_candidate": str(reverse_candidate),
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "approval_rule": (
            "Candidate images are outside the product folder. If rejected, delete them. "
            "Only approved candidates may be copied into production/."
        ),
    }
    manifest_path = staging_dir / "candidate_manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"Staged front candidate: {front_candidate}")
    print(f"Staged reverse candidate: {reverse_candidate}")
    print(f"Candidate manifest: {manifest_path}")


def main() -> None:
    args = parse_args()
    project_dir = Path(args.project_folder).expanduser().resolve()

    if args.approve_candidate and args.reject_candidate:
        raise SystemExit("Use either --approve-candidate or --reject-candidate, not both.")
    if args.approve_candidate:
        approve_candidate(project_dir, args.approve_candidate, args.force)
        return
    if args.reject_candidate:
        reject_candidate(project_dir, args.reject_candidate)
        return
    if args.after is None:
        raise SystemExit("--after is required when listing or staging generated outputs.")

    matches = list_outputs(args, as_epoch(args.after))
    stage_candidates(args, project_dir, matches)


if __name__ == "__main__":
    main()
