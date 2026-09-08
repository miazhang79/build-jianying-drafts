# Built-in stickers and audio volume

## Built-in sticker workflow

1. Treat user screenshots as visual references only. Do not crop interface thumbnails into the final draft.
2. Inspect `%LOCALAPPDATA%\JianyingPro\User Data\Cache\image` with `scripts/catalog-sticker-cache.py`. Prefer recent cache files and verify the exact original cover visually.
3. If the sticker should animate but the matched cover is PNG, run `scripts/find-animated-sticker-variant.py --target <cover.png>`. A score near zero indicates that a GIF frame closely matches the cover; still inspect the generated contact sheet.
4. Copy the selected PNG/GIF from cache into a stable workspace asset directory. Never leave a formal draft dependent on an evictable cache path.
5. For a GIF used longer than its native cycle, repeat its frames until the material duration is at least the target segment duration. Do not slow a one-second cycle across an entire scene.
6. Prefer an official `StickerSegment` resource ID when it is reliably available. Otherwise use the verified original cache asset as a visual overlay track.

Example:

```powershell
python scripts/catalog-sticker-cache.py --output-dir C:\work\sticker-review --limit 320
python scripts/find-animated-sticker-variant.py `
  --target C:\work\sticker-review\selected.png `
  --output-dir C:\work\sticker-review\animated
```

## Audio-volume workflow

Jianying stores segment volume as a linear multiplier:

```text
linear = 10^(dB/20)
```

Known values:

- `-20.5 dB` → `0.0944060876285924`
- `+9.9 dB` → `3.126079367123955`

Clone and edit only a plaintext staging draft:

```powershell
python scripts/clone-set-audio-track-volume.py `
  --source-draft C:\work\draft_staging\source `
  --output-root C:\work\draft_staging `
  --draft-name source_voice_+9.9dB `
  --track-name 口播 `
  --db 9.9
```

Require exactly one matching audio track. Update every segment on that track, then validate BGM separately with `install-fresh-draft.ps1 -ValidateOnly` before installation.
