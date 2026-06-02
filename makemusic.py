#!/usr/bin/env python3
"""
makemusic — Generate music from a text prompt using ACE-Step

Usage:
  python makemusic.py "dark techno, BPM 132, Berlin underground"
  python makemusic.py "lo-fi hip hop, rainy day" --duration 180 --open
  python makemusic.py --preset irish-industrial --duration 240
  python makemusic.py --list-presets
"""

import argparse
import base64
import json
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

API_URL = "https://api.acemusic.ai/v1/chat/completions"
API_KEY = os.environ.get("ACEMUSIC_API_KEY", "")
MODEL   = "acemusic/acestep-v1.5-turbo"
PRESETS_DIR = Path(__file__).parent / "presets"


def list_presets() -> None:
    presets = sorted(PRESETS_DIR.glob("*.txt"))
    if not presets:
        print("No presets found in ./presets/")
        return
    print(f"{'Preset':<30} {'Description'}")
    print("-" * 70)
    for p in presets:
        lines = p.read_text().strip().splitlines()
        desc = next((l.lstrip("# ") for l in lines if l.strip()), "")[:40]
        print(f"{p.stem:<30} {desc}")


def load_preset(name: str) -> str:
    path = PRESETS_DIR / f"{name}.txt"
    if not path.exists():
        available = [p.stem for p in PRESETS_DIR.glob("*.txt")]
        print(f"Preset '{name}' not found. Available: {', '.join(available)}", file=sys.stderr)
        sys.exit(1)
    lines = [l for l in path.read_text().splitlines() if not l.startswith("#")]
    return " ".join(lines).strip()


def generate(prompt: str, duration: int, steps: int, lyrics: str = "") -> bytes:
    content = prompt
    if lyrics:
        content += f"\n\nLyrics:\n{lyrics}"

    payload = json.dumps({
        "model": MODEL,
        "messages": [{"role": "user", "content": content}],
        "audio_duration": duration,
        "inference_steps": steps,
    })

    bar = "." * 20
    print(f"\n  Prompt : {prompt[:72]}")
    print(f"  Duration: {duration}s   Steps: {steps}")
    print(f"  Generating {bar}", end="", flush=True)

    result = subprocess.run(
        [
            "curl", "-sk",
            "-X", "POST", API_URL,
            "-H", f"Authorization: Bearer {API_KEY}",
            "-H", "Content-Type: application/json",
            "-d", payload,
        ],
        capture_output=True,
        text=True,
    )

    print(" done")

    if result.returncode != 0:
        print(f"curl error: {result.stderr}", file=sys.stderr)
        sys.exit(1)

    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError:
        print(f"Bad response: {result.stdout[:200]}", file=sys.stderr)
        sys.exit(1)

    if "error" in data:
        print(f"API error: {data['error']}", file=sys.stderr)
        sys.exit(1)

    audio_url = data["choices"][0]["message"]["audio"][0]["audio_url"]["url"]
    b64 = re.sub(r"^data:audio/[^;]+;base64,", "", audio_url)
    return base64.b64decode(b64)


def main():
    parser = argparse.ArgumentParser(
        description="Generate music from a text prompt using ACE-Step",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
examples:
  python makemusic.py "lo-fi hip hop, rainy day, chill"
  python makemusic.py "dark techno, BPM 132" --duration 180 --steps 20
  python makemusic.py --preset irish-industrial --open
  python makemusic.py --list-presets
        """,
    )
    parser.add_argument("prompt", nargs="?", default="", help="Music style description")
    parser.add_argument("--preset",        "-p", default="",  help="Load prompt from presets/<name>.txt")
    parser.add_argument("--list-presets",  "-P", action="store_true", help="List available presets")
    parser.add_argument("--duration",      "-d", type=int, default=120, help="Duration in seconds (default: 120)")
    parser.add_argument("--steps",         "-s", type=int, default=12,  help="Inference steps 1-20 (default: 12, higher = better quality)")
    parser.add_argument("--bpm",           "-b", type=int, default=0,   help="BPM — appended to prompt automatically")
    parser.add_argument("--lyrics",        "-l", default="",            help="Optional lyrics")
    parser.add_argument("--output",        "-o", default="",            help="Output path (default: auto-named .mp3)")
    parser.add_argument("--open",          action="store_true",         help="Open file after generating")
    args = parser.parse_args()

    if args.list_presets:
        list_presets()
        return

    if args.preset:
        prompt = load_preset(args.preset)
    elif args.prompt:
        prompt = args.prompt
    else:
        parser.print_help()
        sys.exit(1)

    if args.bpm:
        prompt += f", BPM {args.bpm}"

    audio = generate(prompt, args.duration, args.steps, args.lyrics)

    if args.output:
        out = Path(args.output)
    else:
        base = args.preset if args.preset else re.sub(r"[^a-z0-9]+", "_", prompt[:40].lower()).strip("_")
        ts   = datetime.now().strftime("%Y%m%d_%H%M%S")
        out  = Path(f"{base}_{ts}.mp3")

    out.write_bytes(audio)
    size_kb = len(audio) / 1024
    print(f"\n  Saved : {out}  ({size_kb:.0f} KB)\n")

    if args.open:
        subprocess.run(["open" if sys.platform == "darwin" else "xdg-open", str(out)])


if __name__ == "__main__":
    main()
