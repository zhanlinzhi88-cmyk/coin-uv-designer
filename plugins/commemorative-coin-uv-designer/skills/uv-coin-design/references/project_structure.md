# Project Structure

Keep product work outside the plugin repository. Default root:

```text
%USERPROFILE%\Documents\Product Design\projects
```

Initialize each production edition with `scripts/init_uv_coin_project.py`.

## One Circular UV Product Package

```text
product-folder/
  reference/   authorized inputs and process references
  brief/       requirements, risks, decisions, channel mode, revisions
  concept/     approved Stage 2 source and confirmation record
  production/  approved flat production artwork only
  delivery/    white-channel strategy and factory notes
  qa/          automated reports and manual acceptance
```

Before Stage 3:

```text
concept/stage2-confirmed-mockup.png
concept/stage2_confirmed_mockup.json
```

Default centered-circular UV production set:

```text
production/front_CMYK_Color_Print_Layer.png
production/front_White_Raised_Relief_Channel.png
production/reverse_CMYK_Color_Print_Layer.png
production/reverse_White_Raised_Relief_Channel.png
production/cmyk_source_manifest.json
```

`White_Raised_Relief_Channel` is a compatibility filename. Its project-level meaning must be declared as `flat_white_support` or `raised_white_build` in `brief/project_meta.json` and the factory notes.

Bundled QA also requires `geometry_mode: circular_uv`. A non-circular project must use `factory_template_required` and an adapted factory-specific QA plan.

## Paired Editions

Use separate sibling packages so fixed filenames do not collide:

```text
<theme>-standard/
<theme>-series/
```

Both packages must derive from the same approved design master. The series package may differ only by its blank editable milestone field. Lock, produce, and QA each edition independently.

## Boundaries

- Keep unapproved candidates outside product folders; the capture script controls promotion.
- Add no gloss, matte, cutline, registration, or other channel unless the factory requests it.
- A file named `CMYK_Color_Print_Layer.png` is artwork for the CMYK print channel, not proof of an embedded device CMYK profile. Confirm final color profile/RIP conversion and accepted file format with the factory.
- Do not use the centered-circle normalizer or QA report as proof for shaped, pierced, curved, or non-circular print areas. Obtain and follow the factory's die/cutline/relief template.
