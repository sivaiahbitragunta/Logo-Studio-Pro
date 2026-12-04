# Project contract
Create a project directory containing brand.json, review.json, variants/ and optional extras/.
brand.json: name, tagline, industry, palette (object with primary and dark HEX colors), typography (string), rationale, usage (string), fonts (array of license records).
review.json: checks (object mapping check names to status/details), limitations (array of strings). Required checks: visual, spelling, font_license, small_size, contrast, similarity, language. Status may be passed, pending, failed, not_applicable. Never label unperformed checks passed.
variants/: primary.svg, horizontal.svg, stacked.svg, icon-only.svg, monochrome-black.svg, monochrome-white.svg, inverted.svg, responsive.svg. Each must have a numeric viewBox and outlined vector geometry. Optional background-specific overrides named primary.white.svg, primary.dark.svg, primary.brand.svg (same convention for other variants). Supply overrides when default colors disappear. Background-specific artwork must itself remain transparent.
extras/: approved mockups, concept previews, license notes or supplementary guidelines.
Run:
python scripts/export.py PROJECT OUTPUT.zip
python scripts/validate.py OUTPUT.zip
Exports use longest edge 512/1024/2048/4096 px, preserving aspect ratio. SVG and vector PDF for each background, PNG and WebP for each size, ICO favicon, contact sheet, guidelines PDF, source files, review and SHA-256 manifest. The exporter is a renderer, not a creative design engine. Review contrasting background combinations manually; intentionally unsuitable combinations should be adapted or explicitly flagged.
