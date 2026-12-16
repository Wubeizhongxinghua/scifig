"""Browse source notes and local examples. Run 'check' after updating catalogs."""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parents[1] / "assets" / "reference-set"
KINDS = ["plot", "panel", "schematic"]
DEFAULTS = {
    "plot": ("S5-F2", "XHS-01", "J4-F2", "S5-F3"),
    "panel": ("J6-F3", "XHS-11", "J8-F4", "S3-F7", "J3-F2"),
    "schematic": ("WF-09", "WF-10", "S1-F1", "J7-F1", "S2-F1"),
}
ALIASES = {"box": "boxplot", "bars": "bar", "differences": "difference",
           "雨云图": "raincloud", "森林图": "forest", "校准": "calibration", "流程图": "workflow",
           "热图": "heatmap", "雷达图": "radar", "置信区间": "confidence-interval", "配对": "paired",
           "分布": "distribution", "架构图": "architecture", "重复测量": "repeated-measures"}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def ensure(ok, message):
    if not ok:
        raise ValueError(message)


def token(value):
    ensure(re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]*", value), f"Invalid ID: {value!r}")
    return value


def inspect(path):
    with Image.open(path) as img:
        img.load()
        ensure(img.format in ("JPEG", "PNG"), f"Use PNG or JPEG: {path}")
        ensure(img.format == ("JPEG" if path.suffix == ".jpg" else "PNG"), f"Wrong suffix: {path}")
        return {"pixels": list(img.size), "sha256": digest(path)}


def example_path(root, row):
    """A source note points to an independent illustration in figures/."""
    key = row["id"]
    ensure(not {"file", "svg"} & row.keys(), f"Choose a local file or an example for {key}")
    name = row["example"]
    ensure(isinstance(name, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*\.(png|jpg)", name),
           f"Invalid example filename on {key}")
    label = row.get("example_label")
    ensure(isinstance(label, str) and label.strip(), f"Missing example label on {key}")
    link = urlsplit(row["source"])
    ensure(link.scheme == "https" and link.hostname and link.username is None and not link.query,
           f"Use a stable HTTPS source without credentials or query parameters on {key}")
    path = root.parent.parent / "figures" / name
    ensure(path.is_file() and not path.is_symlink() and not path.parent.is_symlink(),
           f"Missing or linked example {path}")
    return path


def preset_ids():
    """List the references supplied with the skill."""
    required = {
        "journal": {f"J{i}-F{j}" for i, n in enumerate((5, 5, 5, 3, 4, 4, 5, 4), 1)
                    for j in range(1, n + 1)},
        "methods": {f"{prefix}-F{j}" for prefix, n in
                    {"S1": 1, "S2": 1, "S3": 8, "S4": 6, "S5": 3, "W1": 2,
                     "W2": 2, "B1": 3, "E1": 3}.items() for j in range(1, n + 1)}
                   | {"Q1-F4", "E2-F2", "E2-F4", "E3-P306"},
        "xhs": {f"XHS-{i:02}" for i in range(1, 12)},
        "workflow": {"WF-09", "WF-10"},
    }
    required["journal"].update(f"J9-F{i}" for i in ("1", "2", "3", "3b", "4", "5", "6"))
    required["methods"].update({"V1-F2", "V1-F3", "V1-F4", "V1-FR8", "V1-FR11",
                                "V2-F1", "V2-F5", "V2-F6", "V2-F7"})
    return required


def check_presets(rows, root=ROOT):
    """Require the shipped source notes and bilingual examples, allowing additions."""
    required = preset_ids()
    for name, identifiers in required.items():
        index = root / name / "catalog.json"
        ensure(index.is_file(), f"Missing catalog {index}")
        missing = identifiers - {k for k, r in rows.items() if r["collection"] == name}
        ensure(not missing, f"Missing {name} references: {sorted(missing)}")
        if name != "workflow":
            for key in identifiers:
                ensure("example" in rows[key], f"Missing local example for source {key}")
    for key in required["workflow"]:
        row = rows[key]
        language = "english" if key == "WF-09" else "chinese"
        ensure("svg" in row and "schematic" in row["kinds"] and language in row["tags"],
               f"Check SVG, schematic kind and language on {key}")


def load(root=ROOT, verify=False):
    rows = {}
    files = set()
    examples = set()
    for index in sorted(root.glob("*/catalog.json")):
        collection = token(index.parent.name)
        for row in json.loads(index.read_text(encoding="utf-8")):
            key = token(row["id"])
            ensure(key not in rows, f"Duplicate ID {key}")
            for field in ["source", "title", "borrow"]:
                ensure(isinstance(row[field], str) and row[field].strip(), f"Missing {key} {field}")
            for field in ["tags", "kinds"]:
                ensure(isinstance(row[field], list) and row[field] and
                       all(isinstance(t, str) and t.strip() for t in row[field]), f"Check {field} on {key}")
            ensure(set(row["kinds"]) <= set(KINDS), f"Unknown kind on {key}")
            if "example" in row:
                path = example_path(root, row)
                if verify and path not in examples:
                    inspect(path)
                    examples.add(path)
                rows[key] = dict(row, collection=collection, path=path)
                continue
            for field in ("file", "svg"):
                if field not in row and field == "svg":
                    continue
                filename = row[field]
                ensure(Path(filename).name == filename, f"Unsafe filename for {key}")
                path = index.parent / filename
                ensure(path.is_file() and not path.is_symlink(), f"Missing or linked file {path}")
                ensure(path not in files, f"Duplicate file {path}")
                files.add(path)
                if verify:
                    if field == "file":
                        ensure(all(row[k] == v for k, v in inspect(path).items()), f"Changed image {path}")
                    else:
                        ensure(digest(path) == row["svg_sha256"], f"Changed SVG {path}")
            rows[key] = dict(row, collection=collection, path=index.parent / row["file"])
    ensure(rows, "No catalogs found")
    if root == ROOT:
        check_presets(rows, root)
    if verify:
        orphan = {p for p in root.glob("*/*") if p.suffix in {".png", ".jpg", ".svg"}} - files
        ensure(not orphan, f"Unindexed images: {orphan}")
    return rows


def select(rows, kind, tags=(), lang="en", count=4):
    """Reserve required sources, then order by matched tags and preferred examples."""
    def normalize(values):
        return {ALIASES.get(t, t) for t in (value.strip().lower() for value in values)}

    query = normalize(tags)
    order = {key: i for i, key in enumerate(DEFAULTS[kind])}
    language = "chinese" if lang == "zh" else "english"
    eligible = [r for r in rows.values() if kind in r["kinds"]]
    eligible = [r for r in eligible if r["collection"] != "workflow" or language in r["tags"]]

    def rank(row):
        words = normalize(row["tags"])
        return (-len(query & words), order.get(row["id"], len(order)), kind not in words, row["id"])

    eligible.sort(key=rank)

    def take(collection):
        for i, row in enumerate(eligible):
            if row["collection"] == collection:
                return eligible.pop(i)
        raise ValueError(f"Missing {kind} example from {collection}")

    first = [take("workflow")] if kind == "schematic" else []
    required = [take("journal")] if kind == "panel" else []
    remaining = count - len(first) - len(required)
    ensure(count > 0 and remaining >= 0, "Increase --count for required sources")
    ensure(first or required or eligible, "No references found")
    return first + sorted(required + eligible[:remaining], key=rank)


def sheet(items, out):
    """Label independent local illustrations distinctly from their source IDs."""
    cols = min(2, len(items))
    w, h = 720, 474
    canvas = Image.new("RGB", (cols*w, ((len(items)+cols-1)//cols)*h), "white")
    draw = ImageDraw.Draw(canvas)
    for i, r in enumerate(items):
        x, y = i % cols*w, i // cols*h
        label = (f"Local example: {r['example']}   |   Source note: {r['id']}"
                 if "example" in r else r["id"])
        draw.text((x+12, y+6), label, fill="black")
        with Image.open(r["path"]) as original:
            im = ImageOps.exif_transpose(original).convert("RGBA")
            im.thumbnail((w-24, h-34), Image.Resampling.LANCZOS)
            canvas.paste(im, (x+(w-im.width)//2, y+25+(h-34-im.height)//2), im)
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out)


def gallery_data(rows):
    """Serve the same catalog from file:// without a server or network request."""
    drop = {"path", "sha256", "svg_sha256", "image_url", "clip_pt", "scale"}
    lines = []
    for row in rows.values():
        card = {k: v for k, v in row.items() if k not in drop}
        card["aliases"] = [t for t, tag in ALIASES.items() if tag in row["tags"]]
        lines.append(json.dumps(card, ensure_ascii=False))
    return "const plates = [\n" + ",\n".join(lines) + "\n]\n"


def index_text(folder):
    """Link to the source and the related local example separately."""
    rows = json.loads((folder / "catalog.json").read_text(encoding="utf-8"))
    text = ["# " + folder.name, ""]
    if any("example" in row for row in rows):
        text.extend(["点击原始出处可在线查阅原图。离线示例由 scifig 独立绘制，用于比较布局与编码方式。", ""])
    for row in rows:
        text.extend(["## " + row["id"] + " · " + row["title"], ""])
        link = row["source"]
        if link.startswith(("https://", "http://")):
            link = f"[原始出处]({link})"
        if row.get("correction"):
            link += f" · [出版方更正](https://doi.org/{row['correction']})"
        if "example" in row:
            link += f" · [自绘示例 · {row['example_label']}](../../../figures/{row['example']})"
        else:
            text.extend([f'[![{row["id"]}]({row["file"]})]({row["file"]})', ""])
            if row.get("svg"):
                link += " · [SVG](" + row["svg"] + ")"
        text.extend([row["borrow"], "", link, "", " · ".join(row["tags"]), ""])
    return "\n".join(text)


def write_index(folder):
    (folder / "index.md").write_text(index_text(folder), encoding="utf-8")


def add(args, root=ROOT):
    rows = load(root, verify=True)
    key = token(args.id)
    old = rows.get(key)
    ensure(bool(old) == args.replace, "For an existing ID use --replace. New IDs must omit it.")
    folder = root / token(args.collection)
    ensure(not folder.is_symlink() and folder.resolve().parent == root.resolve(), "Collection outside reference root")
    ensure(not old or folder.name == old["collection"], "Replace within the original collection")
    ensure(not old or "svg" not in old, "Update paired SVG and PNG assets together in their catalog")
    ensure(not old or "example" not in old, "Use a new ID for a local image. Edit source notes in the catalog.")
    if folder.name == "workflow":
        ensure("schematic" in args.kinds and set(args.tags) & {"chinese", "english"},
               "The workflow gallery needs a language tag and schematic kind")
    ensure(all(t.strip() for t in [args.source, args.title, args.borrow, *args.tags]), "Empty metadata")
    props = inspect(args.image)
    ensure(args.image.suffix in {".png", ".jpg"}, "Use .png or .jpg")
    dest = old["path"] if old else folder / (key + args.image.suffix)
    ensure(dest.suffix == args.image.suffix and (old or not dest.exists()), "Check target type and path")
    row = dict(id=key, file=dest.name, title=args.title, source=args.source,
               kinds=args.kinds, tags=args.tags, borrow=args.borrow, **props)
    index = folder / "catalog.json"
    saved = json.loads(index.read_text(encoding="utf-8")) if index.exists() else []
    updated = [r for r in saved if r["id"] != key] + [row]
    folder.mkdir(parents=True, exist_ok=True)
    before = index.read_bytes() if index.exists() else None
    previous = dest.read_bytes() if old else None
    try:
        dest.write_bytes(args.image.read_bytes())
        index.write_text(json.dumps(updated, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
        rows = load(root, verify=True)
        write_index(folder)
        if (root / "gallery.html").is_file():
            (root / "catalog.js").write_text(gallery_data(rows), encoding="utf-8")
    except Exception:
        if previous is None:
            dest.unlink(missing_ok=True)
        else:
            dest.write_bytes(previous)
        if before is None:
            index.unlink(missing_ok=True)
        else:
            index.write_bytes(before)
        raise
    print(f"{key}  {dest}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    sub.add_parser("index")
    s = sub.add_parser("select")
    s.add_argument("kind", choices=KINDS)
    s.add_argument("tags", nargs="*")
    s.add_argument("--lang", choices=["zh", "en"], default="en")
    s.add_argument("--count", type=int, default=4)
    s.add_argument("--sheet", type=Path)
    g = sub.add_parser("show")
    g.add_argument("ids", nargs="+")
    g.add_argument("--sheet", type=Path)
    a = sub.add_parser("add")
    a.add_argument("image", type=Path)
    for option in ("id", "title", "source", "borrow"):
        a.add_argument("--"+option, required=True)
    a.add_argument("--collection", default="custom")
    a.add_argument("--kinds", nargs="+", choices=KINDS, required=True)
    a.add_argument("--tags", nargs="+", required=True)
    a.add_argument("--replace", action="store_true")
    args = parser.parse_args()
    if args.cmd == "add":
        return add(args)
    rows = load(verify=args.cmd in ("check", "index"))
    if args.cmd == "index":
        for index in ROOT.glob("*/catalog.json"):
            write_index(index.parent)
        (ROOT / "catalog.js").write_text(gallery_data(rows), encoding="utf-8")
        return
    if args.cmd == "check":
        ensure((ROOT / "gallery.html").is_file(), "Missing gallery.html")
        ensure((ROOT / "catalog.js").read_text(encoding="utf-8") == gallery_data(rows),
               "Stale gallery. Run 'index' to refresh catalog.js.")
        for index in ROOT.glob("*/catalog.json"):
            page = index.with_name("index.md")
            ensure(page.is_file() and page.read_text(encoding="utf-8") == index_text(index.parent),
                   f"Missing or stale {page}. Run 'index' to refresh the catalog.")
        for kind in KINDS:
            for lang in ("en", "zh"):
                select(rows, kind, lang=lang)
        from collections import Counter
        print(f"{len(rows)} references verified", dict(Counter(r["collection"] for r in rows.values())))
        return
    items = ([rows[k] for k in args.ids] if args.cmd == "show" else
             select(rows, args.kind, args.tags, args.lang, args.count))
    for r in items:
        label = f"自绘示例 · {r['example_label']}" if "example" in r else "本地图"
        print(f"{r['id']}  {r['title']}\n{r['borrow']}\n{r['source']}\n{label}  {r['path']}\n")
    if args.sheet:
        sheet(items, args.sheet)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as error:
        sys.exit(f"Reference check failed: {error}")
