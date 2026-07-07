# Factory Delivery Notes

Prepare the final handoff in full Chinese/English parallel form and preserve this section order:

```text
项目名称 / Project Name
产品规格 / Product Specifications
目标市场与受众 / Target Market and Audience
市场定位与销售主张 / Market Positioning and Sales Proposition
参考图用途与原创转化 / Reference Use and Original Transformation
设计理念 / Design Concept
正面图案说明 / Obverse Design Description
背面图案说明 / Reverse Design Description
准确文字清单 / Exact Text List
材质、镀层与表面处理 / Material, Plating, and Finish
CMYK 彩印说明 / CMYK Color Print Instructions
白墨通道模式与说明 / White-Channel Mode and Instructions
浮雕层级与边框工艺 / Relief Hierarchy and Border Process
异形、镂空或模具模板（如适用） / Shaped, Pierced, or Die Template (if applicable)
文件格式、色彩配置与 RIP 转换 / File Format, Color Profile, and RIP Conversion
生产注意事项与量产风险 / Production Notes and Mass-Production Risks
版权、文化与敏感内容审查 / Rights, Cultural, and Sensitive-Content Review
商业价值、礼品属性与收藏潜力 / Commercial Value, Gift Appeal, and Collectability
系列化开发建议 / Series Development Recommendation
QA 结果与未决事项 / QA Results and Open Issues
```

## Manual Acceptance

Confirm items that automated QA cannot prove:

- Front and reverse both have CMYK and white raised relief / white ink layers.
- Approved design source exists as `brief/approved_design_plan.md`.
- `cmyk_source_manifest.json` identifies the approved design plan, optional authorized reference images, AI generation method, prompt file, and CMYK output files.
- CMYK layers are PNG files on 1:1 square canvases.
- CMYK layers have centered true circular print areas.
- For normal 40 mm round coins, the physical metal border is approximately 1 mm and the CMYK print area is approximately 38 mm unless the project/factory specifies otherwise.
- CMYK layers are cropped to the actual circular print artwork edge, with transparent pixels only outside the circle and no extra transparent reserve for the physical metal border.
- CMYK layers have full-bleed artwork to the print artwork edge and no white border, white exterior, white fringe, chroma-key/color-field residue, gray halo, missing background, perspective ellipse, or semi-transparent feathered edge.
- Production layers have no physical metal rim, blank edge, bevel, shadow, lighting, perspective, or display background.
- Printed decorative borders, text bands, pattern bands, rays, inner frames, and texture borders inside the physical metal border are preserved in CMYK.
- Same-side CMYK and white channel have identical canvas size, center, scale, and text position.
- White-channel mode is explicitly `flat_white_support` or `raised_white_build`; channel content matches that one meaning and the approved strategy.
- White channel is pure black and white; no gray, color, gradient, shadow, semi-transparent pixels, or metallic texture.
- White channel is based on the matching approved CMYK master and adds no new design elements.
- White channel keeps important text, main silhouette, key structure, functional highlights, and required color support.
- White channel excludes background texture, dust, smoke, tiny stars, dense fur, dense feathers, tiny roots, and large dark gradients unless explicitly approved.
- White-channel generation method is recorded or reproducible, for example `generate_white_relief_channel.py` plus the declared `flat_white_support` or `raised_white_build` mode.
- White-channel coverage is reviewed for the declared mode; unexpectedly low, full-flood, or rim-heavy coverage must be explained before delivery.
- Required text spelling is correct, readable, and not cropped.
- Every border and ring has a stated process; unspecified decorative borders are UV CMYK artwork.
- Factory requirements for file type, ICC/device profile or RIP conversion, resolution, bleed, line/gap, and tolerance are confirmed or listed as open issues.
- Shaped, pierced, curved, and non-circular products use the factory's approved die/cutline/relief template; circular QA is not cited as proof for them.
- UV color risks are documented.
- Copyright, IP, portrait, official-symbol, military, political, religious, and cultural risks are resolved or disclosed.
- CMYK and full QA reports pass; unresolved exceptions are stated clearly.

Do not call the package final when any required check is unknown.
