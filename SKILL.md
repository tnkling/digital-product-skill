---
name: digital-product-skill
description: Design, export, inspect and package downloadable digital products from a brief, source artwork or finished files. Use for printable wall art, planners, worksheets, invitations, editable templates, clip art, SVG or sticker bundles, size variants, buyer guides, mockups, product previews and storefront-ready downloads. Works independently of any marketplace.
---

# Digital Product Skill

Start with the buyer's first use. Identify what they should be able to open, print, edit or import and what will count as success. Work in the user's chosen design tool and file formats when available.

## Choose a starting point

- **Idea or brief** — identify audience, use case and deliverables. Use research only when useful or requested. Turn observed needs into an original design direction. Specify one representative page, composition or asset before multiplying variants. If asked for a product, create it with available tools and inspect the result.
- **Existing design** — inventory actual sources, dimensions, pages and dependencies. Preserve the master. Begin with the first unfinished step. Avoid redesigning approved work.
- **Ready files** — compare the promised contents to the actual exports. For a QA-only request, report defects and concrete corrections without changing files. For packaging, prepare actual downloads, not merely a proposed folder tree.
- **Previews only** — follow [Buyer experience](references/delivery.md) and keep promotional images outside the download.

Ask a focused question only when a missing detail materially changes the deliverable, such as whether a design is self-editable or personalized by the seller. Otherwise state consequential assumptions and proceed. Never invent a template link, license, supported size, compatibility test or export.

## Produce the product

1. Define the offer in one sentence, then make a short list of promised files with their sizes, format, purpose, editability and intended software. For collections, track design ID and variant separately. Distinguish individual designs from the number of exported files.
2. Read the relevant section of [Production by format](references/production.md). Use the user's assets and authorized fonts, illustrations and mockups. Flag unresolved redistribution rights. Do not add usage permissions the seller has not granted. If a marketplace is named, check current requirements using official sources before making compliance claims.
3. Build or inspect a representative example at its intended size. Test the action the buyer will perform. Correct layout problems at the source before exporting the full set. Keep originals, work in progress, customer files, marketing previews and seller notes separate. Avoid overwriting existing work.
4. Export only useful variants. Use the host's available design, image or document tools. If the environment cannot create or inspect a format, give the exact remaining steps and distinguish planned files from actual deliverables. Never substitute a screenshot for an editable product.
5. Follow [Buyer experience](references/delivery.md) for instructions, mockups and seller facts. A downloadable product should be usable without access to the seller's account. For made-to-order products keep a private master and define the customization path instead of distributing an unfinished template.

## Check and package

Use [File checks and packaging](references/packaging.md) for finished downloads. Write a private JSON plan from the agreed contents. Use a clean staging folder containing only buyer exports. With Python available, run `scripts/check.py` against the plan, correct failures and use `--build` to create a fresh upload folder. The optional Etsy profile checks upload constraints only when selected. Keep the plan and report out of the customer package.

If script execution or dependencies are unavailable, use the host's file tools to inspect the exports and package an explicit list. Check sizes, dimensions, counts, links and final archive contents manually. Disclose checks that could not be performed. A successful script cannot judge visual quality, originality, print color or permissions.

Open the delivered versions, not just the master. Inspect visual previews for clipping, spelling, bleed, legibility, blank pages, sample text and accidental watermarks. Check every distinct layout and variant and review all pages visually when tools allow. Walk through one complete buyer journey from the packaged files. Fix and recheck within scope.

## Deliver

Lead with the actual download or a clear blocker. Keep buyer instructions separate from private notes. For a full product include a concise seller handoff with actual contents and file sizes, intended use, required tools, preview assets, checks performed, unresolved issues and the next seller decision. Use “ready” only for the scope verified. If a key check is missing, label it pending. Respect narrow requests without generating unnecessary extras.

Creating a product grants no permission to publish it, change sharing settings, upload it to a storefront, contact a buyer or purchase assets. No store account, online integration or companion skill is required.
