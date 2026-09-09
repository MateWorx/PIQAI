# Genre production/lyric profiles used to steer both the lyric-writing prompts
# and the Suno style-prompt string. BPM ranges and instrumentation are the
# terms Suno's style box actually responds to (real production vocabulary,
# not generic "upbeat song" filler).

GENRE_PROFILES = {
    "amapiano": {
        "display_name": "Amapiano",
        "bpm_range": (110, 115),
        "instrumentation": [
            "log drum",
            "airy piano riffs",
            "shakers",
            "deep sub-bass",
            "vocal chants and ad-libs",
            "whistle accents",
        ],
        "vocal_style": (
            "laid-back, conversational South African delivery; isiZulu/isiXhosa/"
            "English code-switching; chant-style hooks over sung verses"
        ),
        "production_notes": (
            "groove-led, not chorus-led; spacious mix with room for the log drum "
            "to breathe; extended instrumental breakdowns between vocal sections"
        ),
        "reference_artists": ["Kabza De Small", "DJ Maphorisa", "Musa Keys", "Tyler ICU"],
        "lyric_conventions": (
            "short, repeated phrases built for the groove rather than dense "
            "narrative; township slang; communal/party/relationship themes; "
            "code-switched lines between English and local languages"
        ),
    },
    "gqom": {
        "display_name": "Gqom",
        "bpm_range": (119, 124),
        "instrumentation": [
            "raw, distorted drum hits",
            "minimal dark synth stabs",
            "sparse sub-bass",
            "chant vocal loops",
        ],
        "vocal_style": "terse, percussive chant vocals; more rhythm than melody",
        "production_notes": "stripped-down, aggressive, repetitive; silence and space used as instruments",
        "reference_artists": ["DJ Lag", "Distruction Boyz", "Rudeboyz"],
        "lyric_conventions": "very short chanted phrases, often a single hook line looped and layered",
    },
    "kwaito": {
        "display_name": "Kwaito",
        "bpm_range": (100, 110),
        "instrumentation": ["slowed house beat", "deep bassline", "sampled loops", "township percussion"],
        "vocal_style": "half-sung, half-spoken South African vocals, tsotsitaal slang",
        "production_notes": "slowed-down house tempo, warm analog low end, groove over complexity",
        "reference_artists": ["Mandoza", "Trompies", "Zola"],
        "lyric_conventions": "storytelling about township life, tsotsitaal wordplay, call-and-response hooks",
    },
    "afrobeats": {
        "display_name": "Afrobeats",
        "bpm_range": (100, 112),
        "instrumentation": [
            "syncopated log drum/percussion",
            "warm guitar licks",
            "punchy bass",
            "melodic keys",
            "ad-lib layering",
        ],
        "vocal_style": "melodic, rhythm-forward delivery; Pidgin/English/Yoruba code-switching common",
        "production_notes": "polyrhythmic groove, call-and-response hooks, radio-ready low end",
        "reference_artists": ["Burna Boy", "Wizkid", "Rema", "Asake"],
        "lyric_conventions": "melodic repetition on hooks, celebratory or romantic themes, pidgin/slang textures",
    },
    "hip_hop": {
        "display_name": "Hip-Hop",
        "bpm_range": (80, 100),
        "instrumentation": ["boom-bap or trap-hybrid drums", "808 sub-bass", "sampled loops", "sparse melodic hook"],
        "vocal_style": "rhythmic, pocket-focused rap delivery; internal and multisyllabic rhyme",
        "production_notes": "pocket in the drum groove matters more than melody; hook contrast against verses",
        "reference_artists": [],
        "lyric_conventions": (
            "internal rhyme and multisyllabic rhyme schemes over end-rhyme-only; "
            "specific, concrete imagery; avoid stock rhyme pairs"
        ),
    },
    "pop": {
        "display_name": "Pop",
        "bpm_range": (100, 128),
        "instrumentation": ["punchy drums", "synth bass", "layered vocal stacks", "bright hook synth or guitar"],
        "vocal_style": "clear, hook-forward lead vocal with stacked harmonies on the chorus",
        "production_notes": "chorus is the payoff — pre-chorus builds tension, chorus releases it melodically and lyrically",
        "reference_artists": [],
        "lyric_conventions": "concrete, specific imagery over vague abstraction; one clear hook idea per song, not five",
    },
    "rnb": {
        "display_name": "R&B",
        "bpm_range": (60, 90),
        "instrumentation": ["smooth Rhodes/keys", "warm bass", "trap-influenced hi-hats", "airy pads"],
        "vocal_style": "melismatic, intimate lead vocal; call-and-response ad-libs",
        "production_notes": "space and dynamics over density; groove pocket sits behind the beat",
        "reference_artists": [],
        "lyric_conventions": "emotionally specific, sensory detail, avoid generic love-song platitudes",
    },
    "afro_house": {
        "display_name": "Afro House",
        "bpm_range": (118, 124),
        "instrumentation": ["tribal percussion layers", "deep rolling bassline", "atmospheric pads", "vocal chops"],
        "vocal_style": "chant or vocal-chop-based hooks, minimal full lyric content",
        "production_notes": "long builds, percussion-led groove, vocals used texturally as much as lyrically",
        "reference_artists": ["Black Coffee", "Culoe De Song"],
        "lyric_conventions": "sparse repeated phrases, mood over narrative",
    },
    "rock": {
        "display_name": "Rock",
        "bpm_range": (110, 160),
        "instrumentation": ["driving electric guitars", "live-feel drums", "bass guitar", "power chorus vocal"],
        "vocal_style": "raw, dynamic lead vocal with grit on the chorus",
        "production_notes": "verse restraint building to a loud, cathartic chorus",
        "reference_artists": [],
        "lyric_conventions": "direct, plainspoken language; avoid overwrought poetic cliché",
    },
}


def get_profile(genre_key: str) -> dict:
    key = genre_key.strip().lower().replace("-", "_").replace(" ", "_")
    if key not in GENRE_PROFILES:
        available = ", ".join(sorted(GENRE_PROFILES))
        raise KeyError(f"Unknown genre '{genre_key}'. Available: {available}")
    return GENRE_PROFILES[key]
