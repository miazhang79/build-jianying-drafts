import argparse
import json
import os
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps


def parse_args():
    local_app_data = os.environ.get("LOCALAPPDATA")
    default_cache = (
        Path(local_app_data) / "JianyingPro" / "User Data" / "Cache" / "image"
        if local_app_data else None
    )
    parser = argparse.ArgumentParser(description="Catalog recent Jianying sticker cache images.")
    parser.add_argument("--cache-dir", type=Path, default=default_cache)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--limit", type=int, default=320)
    parser.add_argument("--page-size", type=int, default=80)
    return parser.parse_args()


def main():
    args = parse_args()
    if args.cache_dir is None or not args.cache_dir.is_dir():
        raise FileNotFoundError(f"Jianying image cache not found: {args.cache_dir}")
    if args.limit <= 0 or args.page_size <= 0:
        raise ValueError("--limit and --page-size must be positive")

    files = sorted(args.cache_dir.iterdir(), key=lambda path: path.stat().st_mtime, reverse=True)
    items = []
    for path in files:
        if not path.is_file():
            continue
        try:
            with Image.open(path) as image:
                image.seek(0)
                items.append(
                    {
                        "path": path,
                        "image": image.convert("RGBA"),
                        "size": list(image.size),
                        "format": image.format,
                        "frame_count": getattr(image, "n_frames", 1),
                        "mtime": datetime.fromtimestamp(path.stat().st_mtime).isoformat(),
                    }
                )
        except Exception:
            continue
        if len(items) >= args.limit:
            break

    args.output_dir.mkdir(parents=True, exist_ok=True)
    columns, cell_width, cell_height, thumbnail_size = 8, 150, 186, 132
    font = ImageFont.load_default()
    index = []
    for page_start in range(0, len(items), args.page_size):
        page_items = items[page_start:page_start + args.page_size]
        rows = (len(page_items) + columns - 1) // columns
        sheet = Image.new("RGB", (columns * cell_width, rows * cell_height), "#202225")
        draw = ImageDraw.Draw(sheet)
        for local_index, item in enumerate(page_items):
            absolute_index = page_start + local_index
            x = (local_index % columns) * cell_width
            y = (local_index // columns) * cell_height
            tile = Image.new("RGBA", (thumbnail_size, thumbnail_size), "#35383d")
            thumbnail = ImageOps.contain(
                item["image"], (thumbnail_size - 8, thumbnail_size - 8), Image.Resampling.LANCZOS
            )
            tile.alpha_composite(
                thumbnail,
                ((thumbnail_size - thumbnail.width) // 2, (thumbnail_size - thumbnail.height) // 2),
            )
            sheet.paste(tile.convert("RGB"), (x + 9, y + 6))
            draw.text((x + 9, y + 143), f"{absolute_index:03d} {item['path'].name[:10]}", fill="white", font=font)
            draw.text(
                (x + 9, y + 158),
                f"{item['size'][0]}x{item['size'][1]} {item['format']} f{item['frame_count']}",
                fill="#b8c0cc",
                font=font,
            )
            index.append(
                {
                    "index": absolute_index,
                    "file": str(item["path"]),
                    "size": item["size"],
                    "format": item["format"],
                    "frame_count": item["frame_count"],
                    "mtime": item["mtime"],
                }
            )
        page_number = page_start // args.page_size + 1
        sheet.save(args.output_dir / f"contact_{page_number}.png")

    (args.output_dir / "index.json").write_text(
        json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps({"output_dir": str(args.output_dir), "count": len(items)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
