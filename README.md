# makemusic

Generate music from the command line using [ACE-Step](https://acemusic.ai) — a state-of-the-art music generation model.

```bash
python makemusic.py "dark techno, BPM 132, Berlin underground"
# → dark_techno_bpm_132_berlin_20260415_143021.mp3
```

No installs beyond Python 3 and `curl`. Zero config. Just describe music and get music.

---

## Quick start

```bash
git clone https://github.com/yksanjo/makemusic
cd makemusic
python makemusic.py "lo-fi hip hop, rainy Tokyo night" --open
```

An API key is included so you can run it immediately. If you use it heavily, [grab your own free key](https://acemusic.ai).

---

## Usage

```
python makemusic.py [prompt] [options]

positional:
  prompt                  Music style description (wrap in quotes)

options:
  -p, --preset NAME       Load prompt from presets/<name>.txt
  -P, --list-presets      Show all available presets
  -d, --duration SECS     Length in seconds (default: 120)
  -s, --steps N           Quality level 1-20 (default: 12, max quality: 20)
  -b, --bpm N             BPM — appended to your prompt automatically
  -l, --lyrics TEXT       Add lyrics (model will attempt to match them)
  -o, --output PATH       Output file path (default: auto-named .mp3)
      --open              Open the file immediately after generating
```

---

## Examples

```bash
# freeform prompt
python makemusic.py "ambient jazz, brushed drums, midnight, melancholy"

# with BPM flag
python makemusic.py "acid house, hypnotic bassline" --bpm 130 --duration 180

# max quality, longer track
python makemusic.py "orchestral cinematic, tension building" --steps 20 --duration 300

# use a preset (see presets/ folder)
python makemusic.py --preset irish-industrial --duration 240 --steps 20 --open

# list all presets
python makemusic.py --list-presets

# save to specific file
python makemusic.py "trap beat, 808 bass" --output ~/Music/trap.mp3
```

---

## Presets

Ready-made prompts in `presets/`. Load any with `--preset <name>`.

| Preset | Style | Recommended flags |
|---|---|---|
| `irish-industrial` | Irish folk × German industrial deep house | `--duration 240 --steps 20` |
| `tokyo-lofi` | Late night Shibuya lo-fi study | `--duration 180` |
| `berlin-techno` | Berghain 4am dark techno | `--duration 240 --steps 20` |
| `deep-house` | Chicago soul deep house | `--duration 180` |
| `synthwave` | 80s retro future | `--duration 180 --steps 16` |
| `dnb` | Liquid drum and bass | `--duration 120 --steps 16` |
| `ambient` | Deep space drift | `--duration 300 --steps 20` |

### Add your own preset

1. Create `presets/your-name.txt`
2. First line starting with `#` = description shown in `--list-presets`
3. Remaining lines = the prompt (comments ignored)
4. Open a PR — good presets get merged

---

## Model

Uses `acemusic/acestep-v1.5-turbo` via the [ACE-Step API](https://acemusic.ai).

**Steps guide:**
- `12` (default) — fast, good for exploring ideas
- `16` — balanced
- `20` — best quality, use for final renders

**Duration guide:**
- `120` — 2 min, good for loops and demos
- `180-240` — full tracks
- `300` — long-form / ambient

---

## Requirements

- Python 3.8+
- `curl` (pre-installed on macOS/Linux, [install on Windows](https://curl.se/windows/))

That's it.

---

## Contributing

The best contributions are new presets. Drop a `.txt` file in `presets/` with a `#` comment header and open a PR. Bonus points for unusual genre fusions.

For bugs or feature ideas, open an issue.

---

Made by [@yksanjo](https://github.com/yksanjo)
