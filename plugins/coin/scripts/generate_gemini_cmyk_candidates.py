#!/usr/bin/env python3
"""Generate Gemini API CMYK candidate drafts from Stage 2 prompts.

Uploads optional reference PNG/JPG files to Gemini only when --approved-external-upload is passed.
Writes QA candidate drafts only; never writes production CMYK files. production/ is reserved for approved final layers. Approved raw candidates belong in qa/approved_raw_cmyk_* only, with approved_raw_dir metadata and side keys such as front_approved_raw and reverse_approved_raw after user approval.
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import re
import time
import urllib.error
import urllib.request
from pathlib import Path

from PIL import Image


DEFAULT_MODEL = "gemini-3.1-flash-lite-image"

COMMON_CMYK_LOCK = """Generate ONE UV commemorative coin CMYK print-layer candidate image.
This is a raw candidate for user approval, not a final production file.
Canvas requirements:
- Output a single square PNG-style image.
- The default raw candidate canvas must be exactly 1024 x 1024 px unless the project prompt declares another fixed square size.
- The circular printable artwork must be perfectly centered. For a 1024 px canvas, center the circle at x=512, y=512.
- The printable circular artwork diameter must be explicit: use 1000 px on a 1024 px canvas, occupying about 97.7% of canvas width/height with equal margins on all four sides.
- Front and reverse must use the same canvas size, same circle center, and same circular artwork diameter.
- True round, front-facing, flat orthographic artwork.
- Generate only printable CMYK artwork inside the coin physical metal border.
- Do not generate physical coin rim, blank metal edge, bevel, thickness, cast shadow, display background, watermark, label, trim guide, or mockup environment.
- Closed printed decorative rings are allowed only when they are flat printed artwork inside the omitted physical border.
- Keep all required text exactly as written in the side prompt.
- Keep detail readable for UV printing at the declared diameter.
- This request is independent. Do not inherit any previous generated image, rejected candidate, prior style accident, prior palette, or prior layout unless it is included in this request.
Return only the image.
"""


def read_prompt_file(project: Path) -> str:
    prompt_path = project / "production" / "stage2_cmyk_ai_prompt.md"
    if not prompt_path.exists():
        raise SystemExit(f"Missing prompt file: {prompt_path}")
    return prompt_path.read_text(encoding="utf-8")


def extract_side_prompt(prompt_text: str, side: str) -> str:
    side_pattern = re.compile(
        rf"(?is)(^|\n)#{1,4}\s*.*\b{re.escape(side)}\b.*?(?=(\n#{1,4}\s)|\Z)"
    )
    match = side_pattern.search(prompt_text)
    if match:
        return match.group(0).strip()

    cn = {"front": "正面", "reverse": "背面"}.get(side, side)
    cn_pattern = re.compile(rf"(?is)(^|\n)#{1,4}\s*.*{re.escape(cn)}.*?(?=(\n#{1,4}\s)|\Z)")
    match = cn_pattern.search(prompt_text)
    if match:
        return match.group(0).strip()

    return prompt_text.strip()


def mime_for(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix in {".jpg", ".jpeg"}:
        return "image/jpeg"
    if suffix == ".webp":
        return "image/webp"
    return "image/png"


def reference_parts(paths: list[Path]) -> list[dict]:
    parts = []
    for path in paths:
        if not path.exists():
            continue
        data = base64.b64encode(path.read_bytes()).decode("ascii")
        parts.append({"inlineData": {"mimeType": mime_for(path), "data": data}})
    return parts


def call_gemini(model: str, key: str, prompt: str, references: list[Path]) -> dict:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
    parts = [{"text": prompt}] + reference_parts(references)
    body = {
        "contents": [{"role": "user", "parts": parts}],
        "generationConfig": {"responseModalities": ["IMAGE", "TEXT"]},
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=180) as resp:
        return json.loads(resp.read().decode("utf-8"))


def extract_image(response: dict) -> tuple[bytes | None, str]:
    parts = response.get("candidates", [{}])[0].get("content", {}).get("parts", [])
    text = []
    for part in parts:
        if "text" in part:
            text.append(part["text"])
        inline = part.get("inlineData") or part.get("inline_data")
        if inline and inline.get("data"):
            return base64.b64decode(inline["data"]), "\n".join(text)
    return None, "\n".join(text)


def save_candidate(side: str, raw: bytes, outdir: Path) -> dict:
    raw_path = outdir / f"{side}_gemini_raw_CMYK_candidate.png"
    raw_path.write_bytes(raw)
    img = Image.open(raw_path).convert("RGBA")
    normalized_path = outdir / f"{side}_raw_CMYK_candidate.png"
    img.save(normalized_path)
    return {
        "raw_candidate": str(raw_path),
        "candidate_png": str(normalized_path),
        "size": list(img.size),
        "mode": "RGBA",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Gemini CMYK raw candidate drafts from Stage 2 prompts.")
    parser.add_argument("project", type=Path)
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--sides", default="front,reverse")
    parser.add_argument("--reference", action="append", default=[], help="Optional reference image path to include in every side request. Repeatable.")
    parser.add_argument("--approved-external-upload", action="store_true", help="Required. Confirms user approved uploading prompts/reference assets to Gemini API.")
    args = parser.parse_args()

    if not args.approved_external_upload:
        raise SystemExit("Refusing Gemini request: pass --approved-external-upload only after approval for external API use.")
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise SystemExit("GEMINI_API_KEY is not set.")

    project = args.project.resolve()
    prompt_text = read_prompt_file(project)
    references = [Path(p).resolve() for p in args.reference]
    outdir = project / "qa" / ("gemini_cmyk_candidates_" + time.strftime("%Y%m%d_%H%M%S"))
    outdir.mkdir(parents=True, exist_ok=True)

    summary = {
        "model": args.model,
        "project": str(project),
        "outdir": str(outdir),
        "source_prompt": str(project / "production" / "stage2_cmyk_ai_prompt.md"),
        "references": [str(p) for p in references],
        "results": {},
        "approval_contract": "production/ is reserved; qa/approved_raw_cmyk_* only after user approval; approved_raw_dir/front_approved_raw/reverse_approved_raw are approval metadata keys",
    }

    for side in [s.strip() for s in args.sides.split(",") if s.strip()]:
        side_prompt = COMMON_CMYK_LOCK + "\nSide: " + side + "\n\n" + extract_side_prompt(prompt_text, side)
        prompt_path = outdir / f"{side}_gemini_cmyk_prompt.txt"
        prompt_path.write_text(side_prompt, encoding="utf-8")
        try:
            response = call_gemini(args.model, key, side_prompt, references)
        except urllib.error.HTTPError as exc:
            summary["results"][side] = {"error": exc.read().decode("utf-8", errors="replace")[:2000]}
            continue
        response_path = outdir / f"{side}_gemini_cmyk_response.json"
        response_path.write_text(json.dumps(response, ensure_ascii=False, indent=2), encoding="utf-8")
        raw, text = extract_image(response)
        if not raw:
            summary["results"][side] = {"error": "No image part returned", "text_response": text[:2000]}
            continue
        result = save_candidate(side, raw, outdir)
        result["prompt"] = str(prompt_path)
        result["response"] = str(response_path)
        result["text_response"] = text[:1000]
        summary["results"][side] = result

    (outdir / "gemini_cmyk_candidate_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()



