# PIQAI
Voice support agent for PlateIQ

## Music module: Suno lyric & style-prompt generator

`piqai_music` is a lyric-writing pipeline for use with Suno (or any AI music
generator that takes lyrics + a style-prompt string). It does not connect to
Suno automatically — Suno has no public third-party API, so any tool claiming
to "auto-generate inside Suno Pro" is either scraping their private frontend
(violates their Terms of Service and risks account bans) or doesn't exist.
This tool produces a title, a Suno-ready style prompt, and lyrics formatted
with `[Verse]`/`[Chorus]` section tags — you paste the output into Suno
yourself.

### What makes the output less generic

Most AI-generated lyrics fail the same way: stock rhyme pairs ("fire/desire"),
vague abstraction with no concrete image, and hooks that are loud instead of
specific. The pipeline runs four Claude API calls to work against that:

1. **Outline** — structure, syllable/line targets, rhyme scheme, and one
   specific hook idea (not lyrics yet).
2. **Draft** — full lyrics against the outline, in the genre's actual
   vernacular (slang, code-switching), following explicit craft rules.
3. **Cliché scan + critique** — a local regex pass flags ~35 overused AI-lyric
   phrases, then a second Claude call (a dedicated "ruthless editor" persona)
   critiques and rewrites anything generic, vague, or off-groove.
4. **Style prompt** — built from a genre production profile (BPM, real
   instrumentation terms, vocal style, reference artists), not "make it sound
   good."

Genre profiles include South African genres with real production vocabulary
(amapiano, gqom, kwaito, afro house) alongside afrobeats, hip-hop, pop, R&B,
and rock.

### Setup

```bash
pip install -r requirements.txt
cp .env.example .env   # fill in CLAUDE_API_KEY
```

### Usage

```bash
python -m piqai_music.cli \
  --concept "a taxi driver in Joburg hustling to make rent before month-end" \
  --genre amapiano \
  --mood "gritty but hopeful" \
  --artist-refs "Kabza De Small, DJ Maphorisa" \
  --language "English/isiZulu code-switch" \
  --output output/taxi_hustle.md
```

List available genres: `python -m piqai_music.cli --help`

Output is a markdown file with the title, Suno style prompt, negative/exclude
tags, final lyrics, the editor's revision notes (what was flagged and
rewritten), and any cliché phrases still remaining after revision — so you can
see the tool's own quality check, not just trust it blindly.
