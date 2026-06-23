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
from io import BytesIO
import json
import os
from pathlib import Path
import shutil

from PIL import Image, ImageDraw


IMAGE_EXTENSIONS = {".png", ".webp", ".jpg", ".jpeg"}
FRONT_FINAL = "front_CMYK_Color_Print_Layer.png"
REVERSE_FINAL = "reverse_CMYK_Color_Print_Layer.png"
CAPTURE_MANIFEST = "builtin_imagegen_capture_manifest.json"
STAGE2_CONFIRMED = "stage2-confirmed-mockup.png"
STAGE2_RECORD = "stage2_confirmed_mockup.json"


@dataclass(frozen=True)
class Candidate:
    source: Path | None
    source_label: str
    modified_epoch: float
    size_bytes: int
    prompt_preview: str
    payload_b64: str | None = None
    prompt_text: str = ""


def parse_time(value: str) -> datetime:
    normalized = value.strip().replace("Z", "+00:00")
    try:
        return datetime.fromisoformat(normalized)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(
            "Use ISO time, for example 2026-06-22T10:00:00."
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
        "--single-index",
        type=int,
        help="1-based index from listed results to stage as a single approved-image candidate.",
    )
    parser.add_argument(
        "--single-output-name",
        default="approved-image.candidate.png",
        help="Temporary filename for --single-index candidates. The file is always written as PNG.",
    )
    parser.add_argument(
        "--prompt-contains",
        action="append",
        default=[],
        help="Filter listed session outputs to prompts containing this text. Repeat for multiple required terms.",
    )
    parser.add_argument(
        "--source-label-contains",
        action="append",
        default=[],
        help="Filter listed outputs to source labels containing this text. Useful for filesystem captures.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        help="Maximum number of listed outputs after filtering.",
    )
    parser.add_argument(
        "--approve-candidate",
        help="Candidate manifest to approve. Pair candidates copy into production/; single candidates require --approve-single-to.",
    )
    parser.add_argument(
        "--approve-single-to",
        help="Approved destination path for a single candidate, such as concept/stage2-confirmed-mockup.png.",
    )
    parser.add_argument(
        "--write-stage2-record",
        action="store_true",
        help="When approving a single candidate to concept/stage2-confirmed-mockup.png, write the Stage 2 confirmation record.",
    )
    parser.add_argument(
        "--reject-candidate",
        help="Candidate manifest to reject and delete.",
    )
    parser.add_argument(
        "--make-transparency-proof",
        help="Candidate manifest for generating checkerboard transparency proof previews.",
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
                    prompt_text="",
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
                        prompt_text=prompt,
                    )
                )
    deduped: dict[str, Candidate] = {}
    for item in matches:
        deduped[item.source_label] = item
    ordered = list(deduped.values())
    ordered.sort(key=lambda item: item.modified_epoch, reverse=True)
    return ordered


def save_bytes_as_png(raw: bytes, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(BytesIO(raw)) as image:
        image.convert("RGBA").save(target, format="PNG")


def write_candidate(candidate: Candidate, target: Path) -> None:
    if candidate.source is not None:
        save_bytes_as_png(candidate.source.read_bytes(), target)
        return
    if not candidate.payload_b64:
        raise SystemExit(f"Candidate has no readable image payload: {candidate.source_label}")
    save_bytes_as_png(base64.b64decode(candidate.payload_b64), target)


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
    for key in (
        "front_candidate",
        "reverse_candidate",
        "single_candidate",
        "front_transparency_proof",
        "reverse_transparency_proof",
        "single_transparency_proof",
    ):
        value = data.get(key)
        if isinstance(value, str):
            remove_path(Path(value))
    for proof in manifest_path.parent.glob("*.transparency-proof.png"):
        remove_path(proof)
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


def ensure_targets_available(targets: list[Path], force: bool) -> None:
    if force:
        return
    existing = [str(path) for path in targets if path.exists()]
    if existing:
        joined = "\n".join(existing)
        raise SystemExit(f"Approved output already exists. Use --force to overwrite:\n{joined}")


def write_capture_manifest(project_dir: Path, data: dict[str, object]) -> Path:
    qa_dir = project_dir / "qa"
    qa_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = qa_dir / CAPTURE_MANIFEST
    manifest_path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return manifest_path


def inspect_image(path: Path) -> dict[str, object]:
    with Image.open(path) as image:
        return {
            "format": image.format,
            "mode": image.mode,
            "size": list(image.size),
        }


def write_stage2_record(project_dir: Path, target: Path, approved: dict[str, object]) -> Path:
    expected = (project_dir / "concept" / STAGE2_CONFIRMED).resolve()
    if target.resolve() != expected:
        raise SystemExit(
            "--write-stage2-record requires --approve-single-to to be "
            f"{expected}"
        )
    record_path = project_dir / "concept" / STAGE2_RECORD
    record = {
        "confirmed_mockup": str(target),
        "original_source": str(approved.get("single_source", "")),
        "source_info": inspect_image(target),
        "confirmed_info": inspect_image(target),
        "approval_note": "User approved this built-in Stage 2 visual mockup for Stage 3 source-lock.",
        "capture_manifest": str(project_dir / "qa" / CAPTURE_MANIFEST),
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "stage3_gate": "Stage 3 may start only from this local confirmed mockup file.",
    }
    record_path.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return record_path


def approve_pair_candidate(project_dir: Path, manifest_path: Path, data: dict[str, object], force: bool) -> None:
    front_candidate = Path(str(data.get("front_candidate", ""))).resolve()
    reverse_candidate = Path(str(data.get("reverse_candidate", ""))).resolve()
    if not front_candidate.is_file() or not reverse_candidate.is_file():
        raise SystemExit("Candidate images are missing; cannot approve.")

    production_dir = project_dir / "production"
    front_target = production_dir / FRONT_FINAL
    reverse_target = production_dir / REVERSE_FINAL
    ensure_targets_available([front_target, reverse_target], force)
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
    capture_manifest = write_capture_manifest(project_dir, approved)
    cleanup_candidate_dir(manifest_path, data)
    print(f"Approved front CMYK: {front_target}")
    print(f"Approved reverse CMYK: {reverse_target}")
    print(f"Approved capture manifest: {capture_manifest}")


def approve_single_candidate(
    project_dir: Path,
    manifest_path: Path,
    data: dict[str, object],
    approve_single_to: str | None,
    write_stage2: bool,
    force: bool,
) -> None:
    if not approve_single_to:
        raise SystemExit("Single candidates require --approve-single-to <approved-output-path>.")
    single_candidate = Path(str(data.get("single_candidate", ""))).resolve()
    if not single_candidate.is_file():
        raise SystemExit("Single candidate image is missing; cannot approve.")

    target = Path(approve_single_to).expanduser().resolve()
    ensure_targets_available([target], force)
    copy_file(single_candidate, target, force)

    approved = dict(data)
    approved.update(
        {
            "status": "approved",
            "approved_at": datetime.now().isoformat(timespec="seconds"),
            "single_output": str(target),
            "candidate_cleanup": "candidate image deleted after approval",
        }
    )
    approved.pop("single_candidate", None)
    capture_manifest = write_capture_manifest(project_dir, approved)
    if write_stage2:
        record_path = write_stage2_record(project_dir, target, approved)
        print(f"Stage 2 confirmation record: {record_path}")
    cleanup_candidate_dir(manifest_path, data)
    print(f"Approved single image: {target}")
    print(f"Approved capture manifest: {capture_manifest}")


def approve_candidate(
    project_dir: Path,
    manifest_raw: str,
    force: bool,
    approve_single_to: str | None,
    write_stage2: bool,
) -> None:
    manifest_path, data = load_candidate_manifest(manifest_raw, project_dir)
    if data.get("candidate_type") == "single" or "single_candidate" in data:
        approve_single_candidate(project_dir, manifest_path, data, approve_single_to, write_stage2, force)
    else:
        approve_pair_candidate(project_dir, manifest_path, data, force)


def reject_candidate(project_dir: Path, manifest_raw: str) -> None:
    manifest_path, data = load_candidate_manifest(manifest_raw, project_dir)
    cleanup_candidate_dir(manifest_path, data)
    print("Rejected candidate images deleted.")


def create_transparency_proof(source: Path) -> tuple[Path, dict[str, object]]:
    proof = source.with_name(source.name.replace(".candidate.png", ".transparency-proof.png"))
    if proof == source:
        proof = source.with_suffix(".transparency-proof.png")
    with Image.open(source) as image:
        rgba = image.convert("RGBA")
        width, height = rgba.size
        tile = max(min(width, height) // 24, 24)
        background = Image.new("RGBA", (width, height), (255, 255, 255, 255))
        draw = ImageDraw.Draw(background)
        colors = ((255, 0, 255, 255), (0, 255, 255, 255))
        for y in range(0, height, tile):
            for x in range(0, width, tile):
                draw.rectangle(
                    (x, y, x + tile - 1, y + tile - 1),
                    fill=colors[((x // tile) + (y // tile)) % 2],
                )
        background.alpha_composite(rgba)
        background.convert("RGB").save(proof, format="PNG")
        alpha = rgba.getchannel("A")
        corners = [
            rgba.getpixel((0, 0))[3],
            rgba.getpixel((width - 1, 0))[3],
            rgba.getpixel((0, height - 1))[3],
            rgba.getpixel((width - 1, height - 1))[3],
        ]
        info = {
            "size": [width, height],
            "alpha_extrema": list(alpha.getextrema()),
            "corner_alpha": corners,
            "is_square": width == height,
            "transparent_corners": all(value == 0 for value in corners),
        }
    return proof, info


def make_transparency_proofs(project_dir: Path, manifest_raw: str) -> None:
    manifest_path, data = load_candidate_manifest(manifest_raw, project_dir)
    proof_map = {
        "front_candidate": "front_transparency_proof",
        "reverse_candidate": "reverse_transparency_proof",
        "single_candidate": "single_transparency_proof",
    }
    updated = dict(data)
    made_any = False
    for source_key, proof_key in proof_map.items():
        value = data.get(source_key)
        if not isinstance(value, str):
            continue
        source = Path(value).resolve()
        if not source.is_file():
            raise SystemExit(f"Candidate image is missing: {source}")
        proof, info = create_transparency_proof(source)
        updated[proof_key] = str(proof)
        updated[f"{proof_key}_alpha_report"] = info
        made_any = True
        print(f"{proof_key}: {proof}")
        print(f"  alpha extrema: {info['alpha_extrema']}")
        print(f"  corner alpha: {info['corner_alpha']}")
        print(f"  transparent corners: {info['transparent_corners']}")
    if not made_any:
        raise SystemExit("No candidate image paths found in manifest.")
    manifest_path.write_text(
        json.dumps(updated, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"Updated candidate manifest: {manifest_path}")


def normalized_filters(values: list[str]) -> list[str]:
    return [value.strip().casefold() for value in values if value.strip()]


def filter_matches(args: argparse.Namespace, matches: list[Candidate]) -> list[Candidate]:
    prompt_filters = normalized_filters(args.prompt_contains)
    source_filters = normalized_filters(args.source_label_contains)
    if not prompt_filters and not source_filters:
        return matches

    filtered: list[Candidate] = []
    for item in matches:
        prompt_text = (item.prompt_text or item.prompt_preview).casefold()
        source_label = item.source_label.casefold()
        if prompt_filters and not all(value in prompt_text for value in prompt_filters):
            continue
        if source_filters and not all(value in source_label for value in source_filters):
            continue
        filtered.append(item)
    return filtered


def list_outputs(args: argparse.Namespace, after_epoch: float) -> list[Candidate]:
    root = generated_root(args.generated_root)
    session_root = sessions_root(args.sessions_root)
    matches = list_recent_images(root, after_epoch)
    matches.extend(list_session_images(session_root, after_epoch))
    matches.sort(key=lambda item: item.modified_epoch, reverse=True)
    matches = filter_matches(args, matches)
    if args.limit is not None:
        if args.limit < 1:
            raise SystemExit("--limit must be greater than 0.")
        matches = matches[: args.limit]

    if not matches:
        raise SystemExit(
            "No matching built-in image generation files or session payloads were found after the requested time. "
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


def candidate_filename(raw: str) -> str:
    filename = Path(raw).name or "approved-image.candidate.png"
    if Path(filename).suffix.lower() != ".png":
        filename = f"{Path(filename).stem}.png"
    return filename


def stage_candidates(args: argparse.Namespace, project_dir: Path, matches: list[Candidate]) -> None:
    if args.single_index is not None:
        if args.front_index is not None or args.reverse_index is not None:
            raise SystemExit("Use either --single-index or the front/reverse pair indexes, not both.")
        if args.single_index < 1 or args.single_index > len(matches):
            raise SystemExit("--single-index is outside the listed results.")
        single_source = matches[args.single_index - 1]
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        staging_dir = candidate_root(args.candidate_root) / "uv-coin-candidates" / project_dir.name / stamp
        single_candidate = staging_dir / candidate_filename(args.single_output_name)
        write_candidate(single_source, single_candidate)
        manifest = {
            "status": "candidate",
            "candidate_type": "single",
            "capture_method": "built_in_image_generation_candidate",
            "project_folder": str(project_dir),
            "single_source": single_source.source_label,
            "single_prompt_preview": single_source.prompt_preview,
            "single_candidate": str(single_candidate),
            "created_at": datetime.now().isoformat(timespec="seconds"),
            "approval_rule": (
                "Candidate image is outside the product folder. If rejected, delete it. "
                "Only an approved candidate may be copied into the product folder."
            ),
        }
        manifest_path = staging_dir / "candidate_manifest.json"
        manifest_path.write_text(
            json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        print(f"Staged single candidate: {single_candidate}")
        print(f"Candidate manifest: {manifest_path}")
        return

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
        "candidate_type": "front_reverse_pair",
        "project_folder": str(project_dir),
        "front_source": front_source.source_label,
        "reverse_source": reverse_source.source_label,
        "front_prompt_preview": front_source.prompt_preview,
        "reverse_prompt_preview": reverse_source.prompt_preview,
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

    actions = [args.approve_candidate, args.reject_candidate, args.make_transparency_proof]
    if sum(1 for action in actions if action) > 1:
        raise SystemExit(
            "Use only one candidate action at a time: --approve-candidate, "
            "--reject-candidate, or --make-transparency-proof."
        )
    if args.approve_candidate:
        approve_candidate(
            project_dir,
            args.approve_candidate,
            args.force,
            args.approve_single_to,
            args.write_stage2_record,
        )
        return
    if args.reject_candidate:
        reject_candidate(project_dir, args.reject_candidate)
        return
    if args.make_transparency_proof:
        make_transparency_proofs(project_dir, args.make_transparency_proof)
        return
    if args.after is None:
        raise SystemExit("--after is required when listing or staging generated outputs.")

    matches = list_outputs(args, as_epoch(args.after))
    stage_candidates(args, project_dir, matches)


if __name__ == "__main__":
    main()
