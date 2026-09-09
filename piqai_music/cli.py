import argparse
import sys
from pathlib import Path

from .pipeline import Songwriter, available_genres


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="piqai-music",
        description="Generate non-generic, genre-authentic lyrics and a Suno-ready style prompt.",
    )
    parser.add_argument("--concept", required=True, help="What the song is about.")
    parser.add_argument("--genre", required=True, choices=available_genres(), help="Genre profile to use.")
    parser.add_argument("--mood", default=None, help="Mood/emotional tone.")
    parser.add_argument("--artist-refs", default="", help="Comma-separated reference artists (vibe only, not lyric copying).")
    parser.add_argument("--language", default="English", help="Primary language for the lyrics.")
    parser.add_argument("--explicit", action="store_true", help="Allow explicit content.")
    parser.add_argument("--bpm", type=int, default=None, help="Override the genre's default BPM.")
    parser.add_argument("--title", default=None, help="Force a specific title instead of letting Claude generate one.")
    parser.add_argument("--output", default=None, help="Write the result to this file (markdown).")
    return parser


def format_output(result) -> str:
    cliche_section = (
        "\n".join(f"- line {h['line_number']}: \"{h['line']}\"" for h in result.cliche_report)
        if result.cliche_report
        else "None detected after revision."
    )
    return f"""# {result.title}

## Suno Style Prompt
{result.style_prompt}

## Exclude / Negative Tags
{result.negative_prompt}

## Lyrics
{result.lyrics}

---

## Editor's Revision Notes
{result.revision_notes}

## Remaining Cliché Flags (automated scan)
{cliche_section}

## Structure Outline (reference)
{result.outline}
"""


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    artist_refs = [a.strip() for a in args.artist_refs.split(",") if a.strip()]

    try:
        songwriter = Songwriter()
    except RuntimeError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    result = songwriter.generate(
        concept=args.concept,
        genre=args.genre,
        mood=args.mood,
        artist_refs=artist_refs,
        language=args.language,
        explicit=args.explicit,
        bpm_override=args.bpm,
        title=args.title,
    )

    output = format_output(result)
    print(output)

    if args.output:
        path = Path(args.output)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(output, encoding="utf-8")
        print(f"\nWritten to {path}", file=sys.stderr)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
