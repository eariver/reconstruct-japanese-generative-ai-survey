# STOP — setup failure (2026-12-24T14:54:18Z)

**Status: `SETUP_FAILED / STOPPED`.** Fail-closed per the instruction "STOP on
setup/plan failure no reassignment/retry/reseal". No retry, fix-and-rerun,
reseal, reassignment, copy, project import, project operation or real writer
was performed after the failure.

## What ran

Command (workspace root, stdlib-only script, no project imports, no network,
no subagents, no reconstruct Git):

```text
python3 -B notes/rephase-1-reader-repair-20261223/real-prep/code/operational_setup.py
```

Outcome: exit 1 at pre-copy source verification.

```text
SetupError: source worktree bytes 349737913 != 349249197
```

## Stopped-before state

- Author copy (unchanged, read-only): `.rephase-1-editorial-runtime/reader-repair-20261223T135441Z/candidate-work` — actual worktree count **12,359** regular files, bytes **349,737,913** (the source-epoch commit increased the prior 4daf 349,249,197-byte baseline; the setup script's own stale byte guard was wrong and aborted before copying).
- New operational copy: **NOT created** (no `.rephase-1-editorial-runtime/reader-real-*` directory exists).
- R2 inputs: **NOT copied**; no edition `execution/reader-repair` dirs created.
- New-copy `.git`: **NOT created / NOT verified / no Git command invoked**.
- Reader outputs / publication dirs: none touched.
- Real CLI writer / data preflight / plans: **NOT executed or written**.
- Source author copy was not modified (only read for inventory); no source/hash preservation conclusion beyond the aborted read pass is claimed.

## Preserved failure evidence and partial paths

- Code (as run): `notes/rephase-1-reader-repair-20261223/real-prep/code/operational_setup.py`
  — 64,121 B, SHA256 `f8952b4a38850742e00798df117f76f6898145b27f804a4ba31fe0296f130bef`
- Failure record: `notes/rephase-1-reader-repair-20261223/real-prep/setup-evidence.json`
  — 5,191 B, SHA256 `969143533edccd110c9a7199db622ecb15dd29520ed743563548ee8b8c56d36c`
  — contains status `SETUP_FAILED`, exact error/traceback, expected pins, UTC.
- Empty partial evidence dir: `notes/rephase-1-reader-repair-20261223/real-prep/inventories/`
- Scratch dir created before the abort (empty iso-home/iso-tmp/git-cwd):
  `/tmp/opencode/reader-real-setup-20261224T145415Z`

No failure files were deleted or overwritten. Await Human direction; no retry
or reseal is authorized by this stopped unit.
