"""Export two separately designed Bilibili cover images at exact sizes."""

import argparse
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageOps


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wide", required=True, type=Path, help="16:9 input image")
    parser.add_argument("--standard", required=True, type=Path, help="4:3 input image")
    parser.add_argument("--name", required=True, help="Output filename prefix")
    parser.add_argument("--output-dir", type=Path, default=Path("output"))
    args = parser.parse_args()

    if args.name.strip() in {"", ".", ".."} or any(c in args.name for c in '/\\:*?"<>|'):
        parser.error("--name must be a filename prefix without path separators")

    covers = [
        (args.wide, "16x9", (1920, 1080)),
        (args.standard, "4x3", (1600, 1200)),
    ]
    destinations = [args.output_dir / f"{args.name}_{label}.png" for _, label, _ in covers]

    for destination in destinations:
        if destination.exists():
            parser.error(f"Output already exists: {destination}")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".cover-export-", dir=args.output_dir) as staging:
        staged_paths = []
        for (source, _, size), destination in zip(covers, destinations):
            staged_path = Path(staging) / destination.name
            with Image.open(source) as loaded:
                oriented = ImageOps.exif_transpose(loaded)
                cover = ImageOps.fit(oriented.convert("RGB"), size, Image.Resampling.LANCZOS)
                cover.save(staged_path, format="PNG", icc_profile=loaded.info.get("icc_profile"))

            with Image.open(staged_path) as saved:
                if saved.format != "PNG" or saved.size != size:
                    raise RuntimeError(f"Unexpected format or dimensions: {destination.name}")
                saved.verify()
            staged_paths.append(staged_path)

        for staged_path, destination in zip(staged_paths, destinations):
            os.replace(staged_path, destination)
            print(destination)


if __name__ == "__main__":
    main()
