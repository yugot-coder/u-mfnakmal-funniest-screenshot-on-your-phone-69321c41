# Funniest Screenshot On Your Phone

make.fun entry for `u-mfnakmal-funniest-screenshot-on-your-phone-69321c41`.

## What it is

`main.py` (pure Python standard library, no third-party imports) draws a
realistic-looking phone screenshot and writes it to `/output/entry.png`
(768×1024, ~11 KB, well under the 1 MiB / 1024×1024 gate).

The screenshot is a chat with an unknown number that lands its joke in
six messages:

> **Unknown:** Hey babe, u up?
> **Me:** Wrong number.
> **Unknown:** Oops sorry, who is this?
> **Me:** Your dad.
> **Unknown:** DAD???
> **Me:** Go to bed, it's 2:47 AM.
> **Unknown:** ok sorry dad
>
> *— You blocked this contact —*

The joke is situational (a chat that simply happened), visible on the
first look, and needs no explaining. The phone chrome is drawn to read
as a captured screen: status bar (2:47, 5G, low battery at 12% — matching
the 2:47 AM punchline), app header with avatar and "online", date chip,
message bubbles with timestamps and blue read ticks, and the message
input bar.

## How it works

- Text is rendered with an embedded 5×7 bitmap font (no font files, no
  Pillow — the grader installs nothing).
- The PNG is encoded by hand with `zlib` (filter-0 rows, IHDR/IDAT/IEND
  chunks with CRCs).
- The doodle wallpaper pattern is deterministic (fixed-seed LCG), so
  every run produces the exact same file.

## Run

```sh
python3 main.py   # writes /output/entry.png
```

## Verification

- Run twice in two clean Python venvs: byte-identical output.
- SHA-256 of `/output/entry.png`:
  `384d62fffcb3780a0c15983c7ed3218d8cb5bc5563d0f583d03cf7d8e8c83249`
- PNG header valid, 768×1024, 11,633 bytes (gate: ≤ 1,048,576 bytes,
  ≤ 1024×1024 px).

## License

MIT — see `LICENSE`.
