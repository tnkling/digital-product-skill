"""Validate a customer folder and optionally build explicit upload groups offline."""
import argparse
import json
import math
from pathlib import Path
import re
import shutil
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

ETSY = set("bmp doc gif jpeg jpg mobi mov mp3 mpeg pdf png psp rtf stl txt zip epub ibook".split())
IMAGES = {"jpg": "JPEG", "jpeg": "JPEG", "png": "PNG", "bmp": "BMP", "gif": "GIF"}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"Duplicate key: {key}")
        result[key] = value
    return result


def filename(name):
    require(isinstance(name, str) and name and name == name.strip()
            and not name.startswith(".") and not name.endswith(".")
            and not re.search(r'[\\/:*?"<>|\x00-\x1f]', name)
            and not re.match(r'(?i)^(con|prn|aux|nul|com[1-9]|lpt[1-9])\.', name)
            and Path(name).suffix, f"Use a plain filename with an extension: {name!r}")


def number(value):
    return type(value) in (int, float) and 0 < value <= 1e9 and math.isfinite(value)


def pair(spec, key):
    values = spec[key]
    require(isinstance(values, list) and len(values) == 2 and all(map(number, values)),
            f"{key} needs two positive numbers")
    return values


def inspect_file(path, spec):
    require(isinstance(spec, dict), "File settings must be an object")
    ext = path.suffix.lower()[1:]
    result = {"bytes": path.stat().st_size}
    require(result["bytes"] > 0, "Empty file")
    require(ext != "zip", "Use original files to build a new ZIP")
    if ext in IMAGES:
        require(set(spec) <= {"pixels", "print_inches", "min_ppi"}, "Unknown image setting")
        try:
            from PIL import Image
        except ImportError:
            raise ValueError("Image checks require Pillow") from None
        with Image.open(path) as image:
            require(image.format == IMAGES[ext], "Extension disagrees with image format")
            image.verify()
        with Image.open(path) as image:
            image.load()
            w, h = image.size
            if image.getexif().get(274) in (5, 6, 7, 8):
                w, h = h, w
            result.update(pixels=[w, h], mode=image.mode)
        if "pixels" in spec:
            require(pair(spec, "pixels") == [w, h], f"Actual dimensions are {w} x {h} px")
        if "print_inches" in spec or "min_ppi" in spec:
            require("print_inches" in spec and number(spec.get("min_ppi")),
                    "Set both print_inches and min_ppi")
            x, y = pair(spec, "print_inches")
            ppi = min(w / x, h / y)
            require(abs((w / h) / (x / y) - 1) <= .005, "Print ratio differs by over 0.5%")
            require(ppi >= spec["min_ppi"], f"Only {ppi:.2f} effective PPI at requested size")
            result["effective_ppi"] = round(ppi, 2)
    elif ext == "pdf":
        require(set(spec) <= {"pages", "page_mm"}, "Unknown PDF setting")
        try:
            from pypdf import PdfReader
        except ImportError:
            raise ValueError("PDF checks require pypdf") from None
        pdf = PdfReader(str(path))
        require(not pdf.is_encrypted, "Encrypted PDF needs separate access review")
        require(len(pdf.pages) > 0, "No pages")
        result["pages"] = len(pdf.pages)
        if "pages" in spec:
            require(type(spec["pages"]) is int and spec["pages"] == len(pdf.pages),
                    f"Found {len(pdf.pages)} pages")
        sizes = []
        for i, page in enumerate(pdf.pages, 1):
            dims = [float(d) * float(page.user_unit) * 25.4 / 72
                    for d in (page.cropbox.width, page.cropbox.height)]
            if page.rotation % 180:
                dims.reverse()
            require(all(map(number, dims)), f"Invalid dimensions on page {i}")
            if "page_mm" in spec:
                target = pair(spec, "page_mm")
                require(all(abs(a - b) <= 0.5 for a, b in zip(target, dims)),
                        f"Page {i} measures {dims[0]:.2f} x {dims[1]:.2f} mm")
            size = [round(n, 2) for n in dims]
            if size not in sizes:
                sizes.append(size)
        result["page_sizes_mm"] = sizes
    else:
        require(not spec, "This format supports inventory checks only")
        result["review"] = "Size and presence only. Inspect content in its intended application."
    return result


def run(plan, customer, build=None):
    require(isinstance(plan, dict) and set(plan) <= {"profile", "files", "uploads"},
            "Expected a plan with files, uploads and optional profile")
    profile = plan.get("profile", "generic")
    require(profile in ("generic", "etsy"), "Unknown profile")
    files, uploads = plan.get("files"), plan.get("uploads")
    require(isinstance(files, dict) and files and isinstance(uploads, dict) and uploads,
            "Provide nonempty files and uploads objects")
    for group in (files, uploads):
        for name in group:
            filename(name)
        require(len({n.casefold() for n in group}) == len(group), "Name collision ignoring case")
    require(customer.is_dir() and not customer.is_symlink(), "Use a real customer directory")
    actual = {p.name for p in customer.iterdir()}
    require(actual == set(files), f"Missing: {sorted(set(files)-actual)}. Extra: {sorted(actual-set(files))}")
    if build is not None:
        require(not build.exists() and not build.is_symlink(), "Output already exists")
        require(customer.resolve() not in build.resolve().parents, "Keep output outside customer files")
    if profile == "etsy":
        require(len(uploads) <= 5, "More than five Etsy uploads")
    used = []
    for name, members in uploads.items():
        require(isinstance(members, list) and members and
                all(isinstance(m, str) and m in files for m in members), f"Invalid members: {name}")
        if not name.lower().endswith(".zip"):
            require(members == [name], f"Standalone upload must keep its filename: {name}")
        if profile == "etsy":
            require(re.fullmatch(r'[A-Za-z0-9_.-]{1,70}', name) and
                    Path(name).suffix[1:].lower() in ETSY, f"Check Etsy name or type: {name}")
        used.extend(members)
    require(sorted(used) == sorted(files), "Each customer file must be delivered exactly once")
    report = {"profile": profile, "files": {}, "uploads": {}, "built": False}
    for name, spec in files.items():
        path = customer / name
        require(not path.is_symlink() and path.is_file(), f"Expected regular file: {name}")
        try:
            report["files"][name] = inspect_file(path, spec)
        except Exception as exc:
            raise ValueError(f"{name}: {exc}") from exc

    # Build in a temporary directory even for a dry run to check actual compressed sizes.
    with TemporaryDirectory(dir=build.parent if build else None) as temp:
        stage = Path(temp)
        for name, members in uploads.items():
            target = stage / name
            if name.lower().endswith(".zip"):
                with ZipFile(target, "w", ZIP_DEFLATED) as archive:
                    for item in members:
                        archive.write(customer / item, arcname=item)
                with ZipFile(target) as archive:
                    require(archive.namelist() == members and archive.testzip() is None,
                            f"ZIP verification failed: {name}")
            else:
                shutil.copyfile(customer / name, target)
            size = target.stat().st_size
            if profile == "etsy":
                require(size <= 20_000_000, f"{name} exceeds conservative 20 MB cap")
            report["uploads"][name] = {"bytes": size, "contains": members}
        if build:
            build.mkdir()
            for name in uploads:
                (stage / name).rename(build / name)
            report["built"] = True
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("customer", type=Path)
    parser.add_argument("--build", type=Path, help="New upload folder in an existing directory")
    args = parser.parse_args()
    try:
        plan = json.loads(args.plan.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)
        print(json.dumps(run(plan, args.customer, args.build), indent=2, ensure_ascii=False))
    except (OSError, ValueError) as error:
        print(f"Check failed: {error}", file=sys.stderr)
        sys.exit(1)
