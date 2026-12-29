# chip-files

Descriptions of microcontrollers that [Blinkwright](https://github.com/blinkwright/blinkwright) needs, and that their manufacturers publish only inside of larger tools. Blinkwright downloads one of them when somebody uses such a chip.

This is the last place where Blinkwright looks. A file that its manufacturer offers for download by itself does not belong here.

## What is here

| Folder | Content |
| --- | --- |
| `svd/st` | Registers of STM32 chips, in the SVD format, from STM32CubeProgrammer |

`sources.toml` tells for each file which tool and version it comes from, its licence, its size and its SHA-256 checksum.

## Rules

- **Files are never changed.** Each one is byte for byte what its manufacturer published, with its copyright and licence at the top. Corrections belong into Blinkwright.
- **Only files whose own text allows to pass them on.** So far this is `Apache-2.0`. Without such a text, a file is not accepted.
- **Published commits stay.** Blinkwright names a commit and the checksum of each file, and refuses anything else. So the history of `main` is never rewritten.

## Adding a file

1. Make sure that its manufacturer does not offer it for download by itself.
2. Copy it, unchanged, into the folder of its kind and manufacturer.
3. Describe it in `sources.toml`. `shasum -a 256 <file>` tells its checksum.
4. Run `python3 check.py`. It needs Python 3.11 or newer, and nothing else.
5. After the change is on `main`, `python3 check.py --list` prints the lines for the lists in `crates/tools/data` of Blinkwright.

## Licence

Each file has the licence that stands in it and in `sources.toml`. The files of ST are © STMicroelectronics, under the [Apache License 2.0](LICENSE). What was written for this repository, such as `check.py`, is under the same licence.

This is no project of the manufacturers. Their names are used only to tell where the files come from.
