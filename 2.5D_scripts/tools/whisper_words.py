"""Normalize Whisper word timestamps without changing word order or text."""

import argparse
import json
import math
from pathlib import Path
import sys


def normalize_words(data):
    """Return {words: [{word, start, end}]} or raise ValueError."""
    if not isinstance(data, dict):
        raise ValueError("Expected a JSON object with words or segments.")
    if "words" in data:
        words = data["words"]
    else:
        segments = data.get("segments")
        if not isinstance(segments, list) or not segments:
            raise ValueError("Missing word timestamps: expected nonempty segments or words.")
        words = []
        for index, segment in enumerate(segments):
            if not isinstance(segment, dict):
                raise ValueError(f"segments[{index}] must be an object.")
            items = segment.get("words")
            if not isinstance(items, list) or not items:
                raise ValueError(
                    f"segments[{index}] needs nonempty words; enable Whisper word timestamps."
                )
            words.extend(items)
    if not isinstance(words, list) or not words:
        raise ValueError("Missing word timestamps: words must be a nonempty list.")

    normalized = []
    for index, item in enumerate(words):
        if not isinstance(item, dict):
            raise ValueError(f"words[{index}] must be an object.")
        word = item.get("word")
        if not isinstance(word, str) or not word.strip():
            raise ValueError(f"words[{index}].word must be a nonempty string.")
        for field in ("start", "end"):
            value = item.get(field)
            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or (isinstance(value, float) and not math.isfinite(value))
                or value < 0
            ):
                raise ValueError(f"words[{index}].{field} must be a finite nonnegative number.")
        if item["end"] < item["start"]:
            raise ValueError(f"words[{index}].end must be greater than or equal to start.")
        normalized.append({"word": word, "start": item["start"], "end": item["end"]})
    return {"words": normalized}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        with args.input.open(encoding="utf-8-sig") as source:
            result = normalize_words(json.load(source))
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("w", encoding="utf-8") as target:
            json.dump(result, target, ensure_ascii=False, indent=2)
            target.write("\n")
    except (OSError, UnicodeError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    print(f"Wrote {len(result['words'])} words to {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
