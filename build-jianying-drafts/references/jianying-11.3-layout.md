# Jianying Pro 11.3 draft layout

## Stable Windows paths

Formal draft root:

```text
C:\Users\<user>\AppData\Local\JianyingPro\User Data\Projects\com.lveditor.draft
```

Important files inside an existing migrated draft:

```text
<draft>\draft_content.json
<draft>\timeline_layout.json
<draft>\Timelines\<activeTimeline>\draft_content.json
<draft>\Timelines\<activeTimeline>\draft_content.json.bak
<draft>\Timelines\<activeTimeline>\template-2.tmp
<draft>\.backup\<activeTimeline>\*.bak
```

Read `activeTimeline` from `timeline_layout.json`.

## Proven behavior

- A new plaintext draft at the formal draft root can be opened and migrated by Jianying.
- After migration, Jianying 11.3 stores the active timeline in its own encrypted text format.
- Replacing only the project-root `draft_content.json` does not update the active timeline.
- Replacing `Timelines/<id>/draft_content.json` with plaintext makes the tile fail to open. Jianying creates repeated load backups but never creates `.locked`.
- The reliable edit route is to preserve the encrypted original and install a new plaintext sibling draft with unique IDs.

## Fresh-draft package

Before first open, keep the new draft minimal:

```text
draft_content.json       # complete plaintext timeline
draft_meta_info.json     # unique draft_id and correct paths/name
draft_cover.jpg
timeline_report.json     # optional if generated with the draft
```

Do not copy these from an existing migrated draft into the new package:

```text
Timelines\
.backup\
.locked
template-2.tmp
draft_content.json.bak
```

On first successful open, Jianying creates its migration/encryption files.

## BGM checks

- Store BGM as an audio material whose source path exists.
- Put BGM on a separate audio track.
- Repeat segments until the final target end equals the project duration.
- Convert dB to linear volume: `linear = 10^(dB/20)`.
- `-20.5 dB = 0.0944060876285924`.

## Recovery checks

When an original draft becomes unopenable after a plaintext overwrite:

1. Close Jianying and all background processes.
2. Restore the pre-write encrypted active timeline backup.
3. Prefer a backup captured at a successful close event.
4. Compare SHA-256 hashes across root/timeline/template copies when they should be the same saved state.
5. Open the original to confirm recovery before continuing with a fresh sibling draft.
