# Logo Studio Pro

A vector-first Claude Skill for professional logo design and mini brand identities.

**Status: v1.0 beta.** Full-resolution end-to-end export testing is pending.

## Features
- Adaptive brand discovery and 18 design styles
- Three original concepts, approval or automatic workflows
- Eight logo variations and four backgrounds
- SVG, PDF, PNG, WebP and ICO exports; 512–4096 px raster sizes
- Brand profiles, guidelines, contact sheets and SHA-256 manifests

## Install
For Claude Code, clone directly into your skills directory:

```bash
mkdir -p ~/.claude/skills
git clone https://github.com/sivaiahbitragunta/Logo-Studio-Pro.git ~/.claude/skills/logo-studio-pro
cd ~/.claude/skills/logo-studio-pro
brew install cairo
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Invoke /logo-studio-pro in Claude Code. For Claude Desktop, package the skill directory as a ZIP and upload through custom Skills if supported. Execution permissions and dependencies vary by environment.

## Example
Ask: "Design a geometric logo for Northstar Coffee using warm earth colors. Show three concepts before export."

## Export and validate
```bash
python scripts/export.py examples/demo demo.zip
python scripts/validate.py demo.zip
```
The demo is a synthetic fixture, not a finished identity. See references/delivery.md for the project contract.

## Limitations
Claude authors vectors; Python renders and packages them. AI imagery, realistic mockups, trademark research and multilingual shaping require suitable tools. PDF guidelines use Latin-oriented fonts; full Unicode content is preserved in Markdown. Similarity screening is not legal clearance. No external credentials or font binaries are included.
