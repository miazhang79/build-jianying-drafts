import argparse
import json
import os
import shutil
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageOps, ImageStat


SIZE = 96


def parse_args():
    local_app_data = os.environ.get("LOCALAPPDATA")
    default_cache = (
        Path(local_app_data) / "JianyingPro" / "User Data" / "Cache" / "image"
        if local_app_data else None
    )
    parser = argparse.ArgumentParser(description="Match a Jianying static sticker cover to cached GIFs.")
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--cache-dir", type=Path, default=default_cache)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--top", type=int, default=30)
    parser.add_argument("--copy-best", action="store_true")
    return parser.parse_args()


def normalized(image, background):
    rgba = image.convert("RGBA")
    contained = ImageOps.contain(rgba, (SIZE, SIZE), method=Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (SIZE, SIZE), background)
    canvas.alpha_composite(contained, ((SIZE - contained.width) // 2, (SIZE - contained.height) // 2))
    return canvas.convert("RGB")


def distance(left, right):
    rms = ImageStat.Stat(ImageChops.difference(left, right)).rms
    return (sum(channel * channel for channel in rms) / len(rms)) ** 0.5


def is_gif(path):
    try:
        with path.open("rb") as stream:
            return stream.read(6) in (b"GIF87a", b"GIF89a")
    except OSError:
        return False


def main():
    args = parse_args()
    if not args.target.is_file():
        raise FileNotFoundError(args.target)
    if args.cache_dir is None or not args.cache_dir.is_dir():
        raise FileNotFoundError(f"Jianying image cache not found: {args.cache_dir}")
    if args.top <= 0:
        raise ValueError("--top must be positive")

    with Image.open(args.target) as target:
        target_black = normalized(target, (0, 0, 0, 255))
        target_white = normalized(target, (255, 255, 255, 255))

    results = []
    scanned_count = 0
    for path in args.cache_dir.iterdir():
        if not path.is_file() or not is_gif(path):
            continue
        scanned_count += 1
        try:
            with Image.open(path) as image:
                frame_count = getattr(image, "n_frames", 1)
                indexes = list(range(frame_count))
                if len(indexes) > 60:
                    step = max(1, len(indexes) // 60)
                    indexes = indexes[::step][:60]
                best_score, best_frame = float("inf"), 0
                for frame_index in indexes:
                    image.seek(frame_index)
                    score = (
                        distance(normalized(image, (0, 0, 0, 255)), target_black)
                        + distance(normalized(image, (255, 255, 255, 255)), target_white)
                    ) / 2
                    if score < best_score:
                        best_score, best_frame = score, frame_index
                results.append(
                    {
                        "path": str(path),
                        "cache_key": path.name,
                        "score": best_score,
                        "best_frame": best_frame,
                        "frame_count": frame_count,
                        "size": list(image.size),
                    }
                )
        except Exception:
            continue

    results.sort(key=lambda item: item["score"])
    results = results[:args.top]
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "matches.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    columns, cell_width, cell_height = 5, 180, 210
    rows = max(1, (len(results) + columns - 1) // columns)
    sheet = Image.new("RGB", (columns * cell_width, rows * cell_height), (32, 32, 32))
    draw = ImageDraw.Draw(sheet)
    for index, item in enumerate(results):
        try:
            with Image.open(item["path"]) as image:
                image.seek(item["best_frame"])
                preview = ImageOps.contain(image.convert("RGBA"), (150, 150), Image.Resampling.LANCZOS)
                tile = Image.new("RGBA", (150, 150), (48, 48, 48, 255))
                tile.alpha_composite(preview, ((150 - preview.width) // 2, (150 - preview.height) // 2))
            x = (index % columns) * cell_width + 15
            y = (index // columns) * cell_height + 5
            sheet.paste(tile.convert("RGB"), (x, y))
            draw.text((x, y + 154), f"{index + 1}. {item['cache_key'][:10]}", fill=(240, 240, 240))
            draw.text(
                (x, y + 174),
                f"score {item['score']:.2f} f{item['best_frame']}/{item['frame_count']}",
                fill=(180, 220, 255),
            )
        except Exception:
            continue
    sheet.save(args.output_dir / "contact.jpg", quality=92)

    if args.copy_best and results:
        shutil.copy2(results[0]["path"], args.output_dir / "best.gif")
    print(json.dumps({"gif_count": scanned_count, "best": results[0] if results else None}, ensure_ascii=False))


if __name__ == "__main__":
    main()
