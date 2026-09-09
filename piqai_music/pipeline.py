from dataclasses import dataclass, field

from .cliches import scan_for_cliches
from .client import get_client, get_model
from .genres import GENRE_PROFILES
from .genres.profiles import get_profile
from .style_prompt import build_negative_prompt, build_style_prompt

MAX_TOKENS = 2000


@dataclass
class SongResult:
    title: str
    genre: str
    style_prompt: str
    negative_prompt: str
    lyrics: str
    outline: str
    cliche_report: list = field(default_factory=list)
    revision_notes: str = ""


SONGWRITER_CRAFT_NOTES = """
Craft rules, non-negotiable:
- Every line must contain at least one concrete, specific, sensory image (a place,
  object, action, or physical detail) — never a vague abstraction on its own
  ("love", "pain", "dreams", "forever" cannot carry a line unsupported).
- Prefer internal rhyme and near-rhyme over predictable end-rhyme-only couplets.
- Never use these overused AI-lyric rhyme pairs or phrases: fire/desire,
  stars align, chasing the light, shadows fade, heart on fire, dance in the
  rain, break these chains, rise like a phoenix, whispers in the wind,
  diamonds in the sky, lost and found, tears like rain, burning desire,
  written in the stars, time stands still, puzzle pieces, higher and higher,
  lightning in a bottle.
- Match syllable count and stress pattern within a section so it sings naturally
  at the genre's tempo and groove — don't pad lines to hit a rhyme.
- The hook must state one specific idea, not a vague feeling. A listener should
  be able to repeat the hook back after one listen because it is concrete, not
  because it is loud.
- Write in the genre's actual vernacular (slang, code-switching, regional
  phrasing) per the genre profile below — do not neutralize it into generic
  English.
"""


class Songwriter:
    def __init__(self, client=None, model: str | None = None):
        self.client = client or get_client()
        self.model = model or get_model()

    def _call(self, system: str, user: str, max_tokens: int = MAX_TOKENS) -> str:
        response = self.client.messages.create(
            model=self.model,
            max_tokens=max_tokens,
            system=system,
            messages=[{"role": "user", "content": user}],
        )
        return "".join(block.text for block in response.content if block.type == "text").strip()

    def _outline(self, concept: str, profile: dict, mood: str | None, language: str) -> str:
        system = (
            "You are a professional songwriter and arranger specializing in "
            f"{profile['display_name']}. Output a concise structural outline only "
            "(section labels, syllable/line-count targets per section, rhyme "
            "scheme, and the one specific idea the hook must land on). No lyrics yet."
        )
        user = (
            f"Concept: {concept}\n"
            f"Mood: {mood or 'not specified — infer from concept and genre'}\n"
            f"Language: {language}\n"
            f"Genre conventions: {profile['lyric_conventions']}\n"
            f"Vocal style: {profile['vocal_style']}\n"
            "Give: song structure (e.g. Verse 1/Pre-Chorus/Chorus/Verse 2/Chorus/"
            "Bridge/Chorus), target line count and syllable range per section, "
            "rhyme scheme per section, and one sentence naming the specific hook idea."
        )
        return self._call(system, user)

    def _draft(self, concept: str, profile: dict, outline: str, mood: str | None,
               artist_refs: list[str], language: str, explicit: bool) -> str:
        system = (
            "You are a professional songwriter specializing in "
            f"{profile['display_name']}. Write full lyrics formatted with Suno-"
            "compatible section tags like [Verse 1], [Pre-Chorus], [Chorus], "
            "[Verse 2], [Bridge], [Outro]. Follow the outline exactly for "
            f"structure and rhyme scheme.\n{SONGWRITER_CRAFT_NOTES}"
        )
        refs = ", ".join(artist_refs) if artist_refs else ", ".join(profile.get("reference_artists", []))
        user = (
            f"Concept: {concept}\n"
            f"Mood: {mood or 'infer from concept'}\n"
            f"Language: {language}\n"
            f"Explicit content allowed: {explicit}\n"
            f"Style reference artists (for vocabulary/vibe, do not copy their lyrics): {refs or 'none specified'}\n"
            f"Outline to follow:\n{outline}\n\n"
            "Write the complete lyrics now, with section tags, ready to paste into Suno."
        )
        return self._call(system, user, max_tokens=MAX_TOKENS)

    def _critique_and_rewrite(self, lyrics: str, profile: dict, local_hits: list[dict]) -> tuple[str, str]:
        local_summary = (
            "\n".join(f"- line {h['line_number']}: \"{h['line']}\" (flagged phrase: {h['matched']})" for h in local_hits)
            if local_hits
            else "none found by the automated scan"
        )
        system = (
            "You are a ruthless songwriting editor. Your only job is to find and "
            "fix anything that reads as generic AI-generated lyric filler: vague "
            "abstraction, stock rhyme pairs, lines that don't scan to the genre's "
            "groove, or a hook that doesn't land on one specific idea.\n"
            f"{SONGWRITER_CRAFT_NOTES}"
        )
        user = (
            f"Genre: {profile['display_name']}\n"
            f"Automated cliché scan results:\n{local_summary}\n\n"
            f"Full lyrics:\n{lyrics}\n\n"
            "1. List every line that is generic, vague, or clichéd, with a one-line "
            "reason.\n"
            "2. Then output the FULL rewritten lyrics with those lines fixed, keeping "
            "the same section tags and structure. Only change what needs fixing.\n"
            "Format your response as:\nCRITIQUE:\n<bullet list>\n\nFINAL LYRICS:\n<full lyrics>"
        )
        result = self._call(system, user, max_tokens=MAX_TOKENS)
        if "FINAL LYRICS:" in result:
            critique, final = result.split("FINAL LYRICS:", 1)
            critique = critique.replace("CRITIQUE:", "").strip()
            return final.strip(), critique
        return result.strip(), "(critique/rewrite split marker not found — returned raw model output)"

    def _title(self, concept: str, lyrics: str) -> str:
        system = "You write short, punchy song titles. Respond with ONLY the title, no quotes, no extra text."
        user = f"Concept: {concept}\n\nLyrics:\n{lyrics}\n\nGive one title."
        return self._call(system, user, max_tokens=30).strip().strip('"')

    def generate(
        self,
        concept: str,
        genre: str,
        mood: str | None = None,
        artist_refs: list[str] | None = None,
        language: str = "English",
        explicit: bool = False,
        bpm_override: int | None = None,
        title: str | None = None,
    ) -> SongResult:
        profile = get_profile(genre)
        artist_refs = artist_refs or []

        outline = self._outline(concept, profile, mood, language)
        draft = self._draft(concept, profile, outline, mood, artist_refs, language, explicit)
        local_hits = scan_for_cliches(draft)
        final_lyrics, critique = self._critique_and_rewrite(draft, profile, local_hits)
        remaining_hits = scan_for_cliches(final_lyrics)

        song_title = title or self._title(concept, final_lyrics)
        style = build_style_prompt(profile, mood, artist_refs, bpm_override)
        negative = build_negative_prompt(genre)

        return SongResult(
            title=song_title,
            genre=profile["display_name"],
            style_prompt=style,
            negative_prompt=negative,
            lyrics=final_lyrics,
            outline=outline,
            cliche_report=remaining_hits,
            revision_notes=critique,
        )


def available_genres() -> list[str]:
    return sorted(GENRE_PROFILES)
