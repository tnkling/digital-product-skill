# Digital Product Skill

Turn an idea, working design or finished export into a customer download. Plan the formats, prepare size variants, check the files, create buyer instructions and keep promotional previews separate from the paid product.

**[Download for Claude](https://github.com/tnkling/digital-product-skill/releases/latest/download/digital-product-skill.zip)** · **[Download for Gemini Apps](https://github.com/tnkling/digital-product-skill/releases/latest/download/digital-product-skill-gemini.zip)** · [Install in a coding agent](#coding-agents)

## Example

> I have a reading log designed for A4. Make a US Letter edition, check both PDFs, package them together, and give buyers a one-page printing guide. Keep my editable source private.

With the necessary file and design tools, the assistant can reflow the layout, inspect both pages, build a ZIP and provide the seller with the following handoff.

```text
Uploads/
  Reading-Log.zip
    Reading-Log-A4.pdf
    Reading-Log-Letter.pdf
    Printing-Guide.pdf
Previews/
  Reading-Log-Preview.png
Seller/
  Product-Details.md
  Quality-Report.json
```

The ZIP contains only the three buyer files. The seller keeps the preview, master and quality report outside it.

## What you can make

| Product | What the skill checks |
| --- | --- |
| Wall art and printables | Pixel dimensions, largest print size, aspect ratios, crop risks and file choices |
| Planners and worksheets | Paper sizes, page order, writing space, links and fillable fields |
| Editable templates and invitations | Editable areas, replacement text, required software and buyer access |
| Stickers, clip art and SVG bundles | Design counts, matching formats, transparency, cut paths and sample imports |
| Other downloads | First-use instructions, compatibility claims and delivery contents |

The assistant uses the design and file tools available in your environment. Automated checks cover the file measurements and packaging described below. Visual and app-specific checks require appropriate tools. If those are unavailable, the skill identifies the remaining work.

## Installation

### Claude.ai and Cowork

1. Download [digital-product-skill.zip](https://github.com/tnkling/digital-product-skill/releases/latest/download/digital-product-skill.zip). Keep it zipped.
2. In [Claude Plugins](https://claude.ai/plugins), choose **Add → Upload plugin**. If your sidebar shows Customize, use **Customize → Skills → + → Create skill → Upload a skill**.
3. Select the ZIP and enable the skill. See [Claude’s guide](https://support.claude.com/en/articles/12512180-use-skills-in-claude).

### Gemini Apps

Download [digital-product-skill-gemini.zip](https://github.com/tnkling/digital-product-skill/releases/latest/download/digital-product-skill-gemini.zip). On the Gemini Skills page, choose **Create → Upload**, select the ZIP and finish the upload. Availability depends on your account. See [Google’s import guide](https://support.google.com/gemini/answer/18977944?hl=en).

Both packages include the same instructions, references and offline checker. Claude gets a named folder inside the ZIP. Gemini gets `SKILL.md` at the archive root. Use the download links above to skip manual repacking. GitHub’s automatic source archives contain the whole development repository.

### Coding agents

For [Codex](https://developers.openai.com/codex/skills/), [Gemini CLI](https://geminicli.com/docs/cli/using-agent-skills/) and [Google Antigravity](https://antigravity.google/docs/skills/), install once in the shared user skills directory.

```sh
git clone https://github.com/tnkling/digital-product-skill.git "$HOME/.agents/skills/digital-product-skill"
```

For [Claude Code](https://code.claude.com/docs/en/skills), use its personal skills directory.

```sh
git clone https://github.com/tnkling/digital-product-skill.git "$HOME/.claude/skills/digital-product-skill"
```

Start a new session. Ask for the skill by name, use `$digital-product-skill` in Codex or `/digital-product-skill` in Claude Code. For other [Agent Skills](https://agentskills.io/) clients, place the extracted `digital-product-skill` folder from the Claude download in the client’s skills directory. Tools and supported features vary by client.

## Try it

- **Start from an idea** — “Design a printable weekly study planner for students who work shifts. Make A4 and US Letter PDFs, a buyer guide and a preview. Show me what you tested.”
- **Use an existing design** — “Check this 3600 × 5400 image for 12 × 18 and 16 × 24 inch prints at 300 PPI. Suggest the largest supported sizes without upscaling.”
- **Check a template** — “Audit my invitation template from a buyer’s perspective. Check long names, missing fonts and whether the buyer gets a copy. Leave sharing settings untouched.”
- **Package a bundle** — “Compare these SVG and PNG pairs, identify missing designs, and prepare customer ZIPs. Check the final uploads against Etsy’s current file limits.”

## Local checker

The optional [packaging guide](references/packaging.md) includes a complete JSON plan. The checker uses Python 3.9+ and the standard library for inventory and ZIP work. Image measurements use Pillow, and PDF measurements use pypdf. Use a Python environment with those libraries or install them in a virtual environment.

```sh
python3 -m pip install Pillow pypdf
python3 scripts/check.py plan.json Customer
python3 scripts/check.py plan.json Customer --build Uploads
```

The first run stages files temporarily and reports measurements. The second writes a new local folder. Neither changes your source design, connects to a store or publishes a product.

For example, an 1800 × 2700 image at 12 × 18 inches has 150 effective PPI. A 300 PPI requirement fails even if the file metadata says 300. The checker also rejects mismatched image formats, an incorrectly sized second PDF page, missing or unexpected files and existing output folders. The optional Etsy profile checks the actual sizes of the finished uploads.

The guide works without scripts. In an environment without file access, ask for a production plan and manual checks. No API key or companion skill is required.

## Development

With the checker dependencies installed, run `python3 -m unittest discover -s tests` for the production and packaging tests. Run `python3 tools/package.py` to build both skill archives in `dist/`. Those archives install the skill. Use `scripts/check.py` for individual customer products.

[MIT License](LICENSE). This independent project is unaffiliated with the platforms mentioned here.
