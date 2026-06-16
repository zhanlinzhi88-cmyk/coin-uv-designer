# Fast UV Coin Workflow

Use this staged workflow unless the user explicitly asks for direct production files or final delivery.

## Stage 0: Brief Review

Confirm or record:

- Production process: UV print, metal base, plating color, finish, and whether white ink is raised.
- Size and shape: round, shaped, cutout, curved, or other.
- Reference usage: core element, style reference, mood reference, front reference, reverse reference, or process reference.
- Target market: Europe, North America, gift market, premium collector market, tourist market, event market, or brand client.
- Required text: exact spelling, dates, motto, edition text, legal text, and language.
- User preferences: style, subject, color direction, finish, and must-avoid elements.

Assess:

- Copyright, IP, portrait, brand, official emblem, coat-of-arms, sports logo, and government badge risk.
- Religious, political, racial, war, historical trauma, extremist symbol, and cultural risk.
- Detail capacity at the target size, especially 40 mm, 45 mm, and 50 mm coins.
- UV color risk on the chosen metal base.

## Stage 1: Three Concept Proposals

Provide 3 differentiated concepts. Each concept must include:

- English name and Chinese name.
- Market positioning.
- Obverse design.
- Reverse design.
- UV color risk.
- White raised relief strategy direction.
- Commercial selling points.

Do not create images in this stage. Stop and ask the user to choose a concept or provide revisions.

## Stage 2: Visual Mockups

After concept selection, create front and reverse mockups only. Mockups may show:

- Metal rim, bevel, thickness, lighting, shadows, and display texture.
- Simulated relief and UV gloss for visual confirmation.

Check spelling, crop, main visual clarity, detail density, cultural risk, and infringement risk. Stop for approval or visual revisions.

## Stage 3: CMYK Masters and Raised Relief Strategy

After mockup approval, create flat production masters:

- Front CMYK Color Print Layer.
- Reverse CMYK Color Print Layer.
- No coin rim, blank edge, 3D thickness, shadow, lighting, or display background.

Write the Raised Relief Strategy before creating final white channels. Specify:

- Elements entering the channel.
- Elements excluded from the channel.
- Colors needing white support.
- Production risks and simplification notes.

Stop for approval or production-layer revisions.

## Stage 4: White Raised Relief Channels

After CMYK and strategy approval, create:

- Front White / Raised Relief Channel.
- Reverse White / Raised Relief Channel.

Channels must be derived from the matching CMYK masters. They may select existing text, outlines, highlights, and key structures, but must not add new design elements or recompose the artwork.

Final channels must be pure black/white binary art, manually strategy-filtered or vector-redrawn. Do not deliver raw grayscale, desaturation, threshold, edge detection, or cutout output as final channel art.

## Stage 5: QA and Factory Handoff

Run the UV layer QA script when local image tools are available:

```bash
python scripts/qa_uv_layers.py <project-folder>
```

Prepare bilingual factory notes with:

- Project name.
- Market positioning.
- Design concept.
- Obverse and reverse design descriptions.
- Material and process recommendations.
- UV channel instructions.
- Production notes.
- Commercial value and collectability.
- QA result and unresolved manual risks.
