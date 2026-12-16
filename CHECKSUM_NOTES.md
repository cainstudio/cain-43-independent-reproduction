# Checksum notes

**Update, later on 16 December 2026:** `spec/PACKAGE_MANIFEST.sha256` was regenerated and now covers every file in this repository except itself. `make verify-package` passes. The earlier list is kept unchanged as [`spec/PACKAGE_MANIFEST_2026-12-08.sha256`](spec/PACKAGE_MANIFEST_2026-12-08.sha256).

- `README.md` and `STATUS.json` had been updated after the earlier list was made. No other listed file that is here had changed.
- Three run logs in `results/internal_cleanroom/logs/` were never uploaded (`.gitignore` skips `logs/`), and no copy has been found. Only the earlier list names them, so their checksums stay on record but cannot be tested.

The notes below, and `CHECKSUM_GAPS.csv`, describe the **earlier** list.

Checked 16 December 2026 at commit `b44ffa1`, as part of an internal check of every checksum list in the public CAIN-42 repositories.

Some checksum lists here name files that are not in this repository, or whose contents differ from the listed checksum. The lists and the files have been left exactly as they were. This note only records the differences.

| | Entries |
|---|---:|
| Entries in all checksum lists | 410 |
| Present here, but different from the listed checksum | 2 |
| Not in this repository; identical copy in another public CAIN-42 repository | 0 |
| Not in any public CAIN-42 repository | 53 |

## Files that differ from the listed checksum

| List | File | Listed | Published | What was found |
|---|---|---|---|---|
| `spec/PACKAGE_MANIFEST.sha256` | `README.md` | `fe8e82eb425f` | `9287277e9c57` | Matched the list at commit `01975e1`. The file was updated later (latest change `b44ffa1`, 2026-12-16). |
| `spec/PACKAGE_MANIFEST.sha256` | `STATUS.json` | `bc6d37639fd4` | `dda509e4985d` | Matched the list at commit `01975e1`. The file was updated later (latest change `6a3b946`, 2026-12-15). |

## Listed files that are not here

Entries with no public copy: 53. Found in the project's private archive: 0. Not found there either: 53. Outside readers cannot check the private archive.

Some lists name withheld source code on purpose, so that its checksum is on record. Others name files that were never uploaded. The lists do not always say which, so this note does not guess.

`Darla_Brown_DIGEST.sha256` lists the output of Darla Brown's own KSR-81R run. That output is not public yet, so its checksums cannot be tested here. This is not a fault in the signed reproduction.

| List | Copy in another public repository | No public copy |
|---|---:|---:|
| `external_reproductions/2026-12-15-darla-brown/Darla_Brown_DIGEST.sha256` | 0 | 50 |
| `spec/PACKAGE_MANIFEST.sha256` | 0 | 3 |

Every entry, with its full checksum and the location of any public copy, is in [`CHECKSUM_GAPS.csv`](CHECKSUM_GAPS.csv).

## Limits of this check

It compares checksums only. It does not test whether any result is correct, and archives such as `.zip` files were not opened. The private archive was searched by file name, so a renamed copy could have been missed. It was run by the project itself and is not an external review.
