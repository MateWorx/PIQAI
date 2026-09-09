def build_style_prompt(profile: dict, mood: str | None, artist_refs: list[str], bpm_override: int | None) -> str:
    bpm = bpm_override or sum(profile["bpm_range"]) // 2
    parts = [profile["display_name"], f"{bpm} BPM"]
    parts.extend(profile["instrumentation"])
    parts.append(profile["vocal_style"])
    parts.append(profile["production_notes"])
    if mood:
        parts.append(mood.strip())
    refs = artist_refs or profile.get("reference_artists") or []
    if refs:
        parts.append("influenced by " + ", ".join(refs))
    return ", ".join(p for p in parts if p)


def build_negative_prompt(genre_key: str) -> str:
    generic_defaults = [
        "generic EDM drop",
        "overcompressed auto-tuned pop chorus",
        "stock orchestral strings",
        "cheesy AI-vocal warble",
        "elevator-music filler",
    ]
    return ", ".join(generic_defaults)
