# File checks and packaging

The local checker stages exports without modifying them. It does not create the artwork or convert formats. Use Python 3.9+ with Pillow for JPEG, PNG, GIF and BMP, and pypdf for PDFs. Other formats receive presence and size checks only. No network or account is used by the checker. Prefer an available host Python environment with these libraries, such as a bundled document runtime. Where permitted, install missing libraries in an isolated environment or use the manual process in SKILL.md.

## Build a plan

Use a flat Customer directory of final exported files only. Derive the file list and targets from the actual offer. Do not generate a plan blindly from whatever happens to be in the directory. Keep the JSON outside that directory. This illustrative plan packages three finished files as two uploads.

```json
{
  "profile": "generic",
  "files": {
    "Reading-Log-A4.pdf": {"pages": 1, "page_mm": [210, 297]},
    "Reading-Log-Letter.pdf": {"pages": 1, "page_mm": [215.9, 279.4]},
    "Start-Here.txt": {}
  },
  "uploads": {
    "Reading-Log.zip": ["Reading-Log-A4.pdf", "Reading-Log-Letter.pdf"],
    "Start-Here.txt": ["Start-Here.txt"]
  }
}
```

- Filenames must be plain, unique and exact, with an extension. No hidden files, subfolders, symlinks or input ZIPs. For an existing ZIP, review its entries safely before extracting into a clean area. Never execute files from an archive.
- Include each file exactly once across uploads. A direct upload retains its name. A ZIP can contain several files, all at its root. For a single download, put the guide in the same ZIP. For large collections, use separate meaningful bundles. Never split one file into arbitrary byte chunks.
- For images use settings such as `{"pixels":[3600,5400],"print_inches":[12,18],"min_ppi":300}`. Pixels are optional. Provide print size and minimum PPI together. Width precedes height. Check orientation, ratio within 0.5% and available pixels at the largest offered size. A passing check cannot detect prior upscaling. Check the master separately. Animated files need manual frame review.
- For PDFs, pages and page_mm are optional expectations. The size check uses each rotated visible crop box, with 0.5 mm tolerance. For mixed sizes omit page_mm and inspect each page. Check trim, bleed, links, fonts, content and embedded image resolution separately.
- Empty settings `{}` skip optional expectations. Inspect inventory-only formats in the intended app before delivery. An oversized image may exceed a library's safety limits. Use suitable trusted tools rather than disabling safety checks.
- The default generic profile imposes no marketplace quota. Use `"profile":"etsy"` only when relevant. Check the [official digital listing guide](https://help.etsy.com/hc/en-us/articles/115015628347-How-to-Manage-Your-Digital-Listings) for current upload rules. The profile limits finished uploads to five, uses a conservative 20,000,000 bytes each, and checks supported file extensions and up to 70 ASCII letters, digits, periods, hyphens or underscores per upload name. These checks apply to outer upload filenames. They cannot establish whether a product is eligible for sale. Never use archives to conceal prohibited content.

## Run from the skill directory

```sh
python3 scripts/check.py /path/to/plan.json /path/to/Customer
python3 scripts/check.py /path/to/plan.json /path/to/Customer --build /path/to/Uploads
```

The first command creates disposable staging files to measure compression and check archive integrity. The second writes to a new folder in an existing parent directory outside Customer. Inspect the exit status before using any output. A nonzero status indicates a failure. Correct the underlying issue, leaving originals intact. Never reduce the promised quality, relax checks or discard customer files just to fit a limit.

On success, the JSON report lists file measurements, upload sizes and membership. Save it privately if useful. Confirm the upload names, open the finished files from a fresh location and review visually. The build flag only means files were written locally.
