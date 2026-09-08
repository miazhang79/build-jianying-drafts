---
name: build-jianying-drafts
description: Create, install, and repair Jianying Pro (剪映专业版) 11.x local drafts from images, narration, BGM, and built-in stickers. Use for requests such as 图片配口播做到剪映草稿、添加或匹配剪映内置动态表情、调整口播/BGM分贝、生成可直接打开的剪映工程、修复草稿双击打不开, especially when Jianying uses encrypted per-timeline files under Timelines.
---

# Build Jianying Drafts

## Core rule

Treat an existing Jianying 11.x timeline as encrypted and app-owned. Never copy plaintext JSON into `Timelines/<activeTimeline>/draft_content.json`.

For externally generated or changed content, create a **new sibling draft** containing only the complete plaintext draft files. Give it new draft/content IDs and let Jianying convert it on first open. Preserve the original draft.

Read [references/jianying-11.3-layout.md](references/jianying-11.3-layout.md) before installing or repairing a draft. For built-in stickers or audio-volume changes, also read [references/stickers-and-audio.md](references/stickers-and-audio.md).

## Workflow

1. Resolve the requested profile before editing. When the user says `沿用完整预设`, `使用修复后的完整流程`, or equivalent, use narration `+9.9 dB`, BGM `-20.5 dB`, one sticker per image scene in the lower-right, and the true animated variant for any sticker expected to move. Require a user-supplied or already approved BGM path; never claim BGM was added when no usable source exists.
2. Close Jianying, including background processes. Confirm no `JianyingPro` process and no `.locked` file for the target draft.
3. Build the complete draft in a workspace staging directory:
   - Keep `draft_content.json` valid plaintext JSON.
   - Include all video/image, narration, and BGM tracks before installation.
   - Confirm every material path exists.
   - Give BGM its own audio track; loop or repeat segments through the exact project duration.
   - Copy any cache-derived sticker into a stable workspace asset path before referencing it.
4. Convert decibels to Jianying linear volume with `10^(dB/20)`. Use `0.0944060876285924` for `-20.5 dB`; use `3.126079367123955` for `+9.9 dB`.
5. Validate track count, segment coverage, material IDs, duration, and volume. If BGM was requested, validation must fail when the BGM track is absent.
6. Install as a new draft with `scripts/install-fresh-draft.ps1`. Never overwrite an existing destination.
7. Ask the user to open the newly named draft. Do not claim UI success until it opens and the expected BGM track is visible/audible.

## Complete-profile acceptance criteria

Before installing a draft that uses the complete preset, require all of the following:

- Exactly one narration track selected for the `+9.9 dB` adjustment.
- At least one `BGM*` track at `-20.5 dB`, starting at zero and ending exactly at project duration.
- One sticker overlay per image scene, positioned lower-right with safe margins.
- Animated stickers reference a verified animated asset and loop at their native cycle; do not stretch one short cycle across a full scene.
- Every referenced media path exists outside evictable cache storage.
- The output has a new draft name, draft ID, and content ID, while the original draft remains unchanged.

## Install command

```powershell
& scripts/install-fresh-draft.ps1 `
  -SourceDraft "C:\path\to\staging-draft" `
  -DraftName "产品_口播配图_BGM_日期" `
  -RequireBgm `
  -ExpectedBgmDb -20.5
```

The installer must:

- Refuse to run while Jianying is open.
- Refuse to overwrite an existing draft.
- Generate new `draft_id` and content `id` values.
- Update `draft_name`, `draft_fold_path`, and `draft_root_path`.
- Copy through a temporary directory and publish atomically.

Use `-ValidateOnly` to check plaintext structure, material paths, BGM presence, and BGM volume without installing or requiring Jianying to close.

## Reusable scripts

- `scripts/catalog-sticker-cache.py`: build contact sheets for recent Jianying cache images and identify the exact static cover instead of using a UI screenshot crop.
- `scripts/find-animated-sticker-variant.py`: rank cached GIFs against an exact static cover, inspecting every sampled frame on black and white backgrounds.
- `scripts/clone-set-audio-track-volume.py`: clone a plaintext staging draft, set every segment on one named audio track to a dB value, and refresh draft/content IDs.
- `scripts/install-fresh-draft.ps1`: validate and atomically install the finished staging draft as a new sibling.

## Repair a draft that stopped opening

1. Stop all Jianying processes and confirm `.locked` is absent.
2. Restore the latest known-good encrypted timeline backup.
3. Verify the encrypted project root, active timeline file, and `template-2.tmp` have matching hashes when they represent the same saved close state.
4. Reopen the restored original before attempting any new edit.
5. Put the desired edit in a fresh sibling draft; do not patch the restored encrypted timeline.

## Safety gates

- Back up before replacing any encrypted file.
- Resolve the active timeline from `timeline_layout.json`; never guess the timeline ID.
- Treat repeated `.load.bak` files plus no `.locked` file as evidence that Jianying rejected the draft before opening.
- Preserve unrelated user edits and never delete an existing draft to make room for a new one.
