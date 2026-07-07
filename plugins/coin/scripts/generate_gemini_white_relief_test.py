#!/usr/bin/env python3
"""Generate Gemini API white-relief mask QA drafts from approved CMYK layers.

Uploads approved CMYK PNGs to Gemini only when --approved-external-upload is passed.
Writes QA drafts only; never writes production white-channel files.
"""
import argparse, base64, json, os, time, urllib.error, urllib.request
from pathlib import Path
from PIL import Image
import numpy as np

DEFAULT_MODEL = "gemini-3.1-flash-lite-image"

COMMON_PROMPT = """You are creating a UV printer raised white ink relief channel from the provided CMYK coin print image.
Output ONE image only: a pure black and white PNG-style mask.
Canvas and registration requirements are strict:
- Keep the same square canvas, same circle center, same artwork size, same scale, same rotation, same crop as the input image.
- Do not resize, recenter, redraw, reinterpret, stylize, or redesign the coin.
- Do not change text positions or object silhouettes.
- White 255 means raised white ink / UV white ink build.
- Black 0 means no white ink.
- No gray, no color, no gradient, no shadow, no metallic texture, no transparency.
- Include complete raised masses first, then internal relief texture.
- Do not outline every visible edge. Do not select flat dark background, random grain, fabric/photo texture, display background, shadows, glow, or accidental outer rim.
- The output must be a production mask draft, not a mockup, explanatory diagram, or line-art poster.
"""

def load_intent(project: Path):
    path = project / "production" / "white_relief_intent_manifest.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))

def side_prompt(side: str, intent: dict):
    data = intent.get(side, {}) if isinstance(intent, dict) else {}
    def join(key):
        val = data.get(key, [])
        if isinstance(val, list):
            return "; ".join(str(v) for v in val)
        return str(val or "N/A")
    return COMMON_PROMPT + f"""
Side: {side}.
Relief intent:
- White filled raised mass: {join('filled_raised_mass')}.
- White line relief texture: {join('line_relief_texture')}.
- Black/non-relief: {join('black_non_relief')}.
- Recognition hints: {join('recognition_hints')}.
Return only the black/white mask image.
"""

def call_gemini(model, key, prompt, image_path):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
    data = base64.b64encode(image_path.read_bytes()).decode("ascii")
    body = {
        "contents": [{"role": "user", "parts": [
            {"text": prompt},
            {"inlineData": {"mimeType": "image/png", "data": data}},
        ]}],
        "generationConfig": {"responseModalities": ["IMAGE", "TEXT"]},
    }
    req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as resp:
        return json.loads(resp.read().decode("utf-8"))

def extract_image(response):
    parts = response.get("candidates", [{}])[0].get("content", {}).get("parts", [])
    text = []
    for part in parts:
        if "text" in part:
            text.append(part["text"])
        inline = part.get("inlineData") or part.get("inline_data")
        if inline and inline.get("data"):
            return base64.b64decode(inline["data"]), "\n".join(text)
    return None, "\n".join(text)

def prepare_outputs(side, source_path, raw_bytes, outdir):
    raw_path = outdir / f"{side}_gemini_raw_mask.png"
    raw_path.write_bytes(raw_bytes)
    src_img = Image.open(source_path).convert("RGBA")
    raw_img = Image.open(raw_path).convert("L")
    raw_size = raw_img.size
    note = "same_size"
    if raw_img.size != src_img.size:
        note = f"api_output_size_{raw_img.size}_resized_for_test_overlay_only"
        raw_img = raw_img.resize(src_img.size, Image.Resampling.LANCZOS)
    arr = np.array(raw_img)
    mask = np.where(arr >= 128, 255, 0).astype(np.uint8)
    bin_path = outdir / f"{side}_gemini_binary_mask_TEST_ONLY.png"
    Image.fromarray(mask, mode="L").save(bin_path)
    base = np.array(src_img.convert("RGB")).astype(np.float32)
    overlay = base.copy()
    selected = mask > 0
    overlay[selected] = overlay[selected] * 0.35 + np.array([255, 0, 0]) * 0.65
    proof_path = outdir / f"{side}_gemini_overlay_proof_TEST_ONLY.png"
    Image.fromarray(np.clip(overlay, 0, 255).astype(np.uint8), mode="RGB").save(proof_path)
    return {
        "raw_mask": str(raw_path),
        "binary_test_mask": str(bin_path),
        "overlay_proof": str(proof_path),
        "source_size": list(src_img.size),
        "raw_output_size": list(raw_size),
        "prepared_note": note,
        "unique_values_after_binary": sorted(np.unique(mask).tolist()),
        "white_coverage_ratio": round(float((mask > 0).mean()), 6),
    }

def main():
    parser = argparse.ArgumentParser(description="Generate Gemini white-relief QA mask drafts from CMYK layers.")
    parser.add_argument("project", type=Path)
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--sides", default="front,reverse")
    parser.add_argument("--approved-external-upload", action="store_true", help="Required. Confirms user approved uploading CMYK PNGs to Gemini API.")
    args = parser.parse_args()
    if not args.approved_external_upload:
        raise SystemExit("Refusing upload: pass --approved-external-upload only after explicit user approval.")
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise SystemExit("GEMINI_API_KEY is not set.")
    project = args.project.resolve()
    prod = project / "production"
    intent = load_intent(project)
    outdir = project / "qa" / ("gemini_white_relief_test_" + time.strftime("%Y%m%d_%H%M%S"))
    outdir.mkdir(parents=True, exist_ok=True)
    summary = {"model": args.model, "project": str(project), "outdir": str(outdir), "results": {}}
    for side in [s.strip() for s in args.sides.split(",") if s.strip()]:
        source = prod / f"{side}_CMYK_Color_Print_Layer.png"
        if not source.exists():
            summary["results"][side] = {"error": f"Missing {source}"}
            continue
        prompt = side_prompt(side, intent)
        (outdir / f"{side}_gemini_prompt.txt").write_text(prompt, encoding="utf-8")
        try:
            response = call_gemini(args.model, key, prompt, source)
        except urllib.error.HTTPError as exc:
            summary["results"][side] = {"error": exc.read().decode("utf-8", errors="replace")[:2000]}
            continue
        (outdir / f"{side}_gemini_response.json").write_text(json.dumps(response, ensure_ascii=False, indent=2), encoding="utf-8")
        raw, text = extract_image(response)
        if not raw:
            summary["results"][side] = {"error": "No image part returned", "text_response": text[:2000]}
            continue
        result = prepare_outputs(side, source, raw, outdir)
        result["text_response"] = text[:1000]
        summary["results"][side] = result
    (outdir / "gemini_white_relief_test_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
