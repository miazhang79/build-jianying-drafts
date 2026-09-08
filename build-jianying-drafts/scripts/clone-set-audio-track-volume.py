import argparse
import json
import math
import shutil
import time
import uuid
from pathlib import Path


FORBIDDEN = ("Timelines", ".backup", ".locked", "template-2.tmp", "draft_content.json.bak")


def parse_args():
    parser = argparse.ArgumentParser(description="Clone a plaintext Jianying draft and set one audio track volume.")
    parser.add_argument("--source-draft", type=Path, required=True)
    parser.add_argument("--output-root", type=Path, required=True)
    parser.add_argument("--draft-name", required=True)
    parser.add_argument("--track-name", required=True)
    parser.add_argument("--db", type=float, required=True)
    return parser.parse_args()


def main():
    args = parse_args()
    if any(character in args.draft_name for character in "\\/"):
        raise ValueError("--draft-name must be a folder name")
    source = args.source_draft.resolve()
    output_root = args.output_root.resolve()
    destination = (output_root / args.draft_name).resolve()
    if destination.parent != output_root:
        raise ValueError("Resolved destination is outside --output-root")
    if not source.is_dir():
        raise FileNotFoundError(source)
    if destination.exists():
        raise FileExistsError(destination)
    for name in FORBIDDEN:
        if (source / name).exists():
            raise RuntimeError(f"Refusing migrated/encrypted artifact in source draft: {name}")
    content_path = source / "draft_content.json"
    meta_path = source / "draft_meta_info.json"
    content = json.loads(content_path.read_text(encoding="utf-8"))
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    tracks = [
        track for track in content.get("tracks", [])
        if track.get("type") == "audio" and track.get("name") == args.track_name
    ]
    if len(tracks) != 1:
        raise RuntimeError(f"Expected one audio track named {args.track_name!r}, found {len(tracks)}")
    segments = tracks[0].get("segments", [])
    if not segments:
        raise RuntimeError("Matching audio track has no segments")

    volume = math.pow(10.0, args.db / 20.0)
    for segment in segments:
        segment["volume"] = volume
    missing_materials = []
    materials = content.get("materials", {})
    for material in list(materials.get("videos", [])) + list(materials.get("audios", [])):
        path = material.get("path")
        if path and not Path(path).is_file():
            missing_materials.append(path)
    if missing_materials:
        raise FileNotFoundError("Missing material paths: " + "; ".join(missing_materials))
    now_seconds = int(time.time())
    now_us = int(time.time() * 1_000_000)
    content["id"] = str(uuid.uuid4()).upper()
    content["create_time"] = now_seconds
    content["update_time"] = now_seconds
    meta.update(
        {
            "draft_id": str(uuid.uuid4()).upper(),
            "draft_name": args.draft_name,
            "draft_fold_path": destination.as_posix(),
            "draft_root_path": output_root.as_posix(),
            "tm_draft_create": now_us,
            "tm_draft_modified": now_us,
        }
    )

    output_root.mkdir(parents=True, exist_ok=True)
    temporary = output_root / f".codex-volume-{uuid.uuid4().hex}"
    try:
        shutil.copytree(source, temporary)
        (temporary / "draft_content.json").write_text(
            json.dumps(content, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
        )
        (temporary / "draft_meta_info.json").write_text(
            json.dumps(meta, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
        )
        temporary.replace(destination)
    except Exception:
        if temporary.exists():
            shutil.rmtree(temporary)
        raise
    print(
        json.dumps(
            {
                "destination": str(destination),
                "track_name": args.track_name,
                "db": args.db,
                "linear_volume": volume,
                "segments_changed": len(segments),
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
