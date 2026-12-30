import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "2.5D_scripts" / "tools" / "whisper_words.py"
SPEC = importlib.util.spec_from_file_location("whisper_words", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)
normalize_words = MODULE.normalize_words


class NormalizeWordsTests(unittest.TestCase):
    def test_existing_words_preserves_text_order_and_numbers(self):
        words = [
            {"word": " ch\u00e0o", "start": 2, "end": 2.5, "probability": 0.9},
            {"word": "b\u1ea1n", "start": 0, "end": 0},
        ]
        self.assertEqual(
            normalize_words({"words": words}),
            {"words": [{key: word[key] for key in ("word", "start", "end")} for word in words]},
        )
        self.assertIn("probability", words[0])

    def test_whisper_segments_flatten_without_reordering(self):
        first = {"word": "one", "start": 2, "end": 3}
        second = {"word": "two", "start": 0, "end": 1}
        data = {"segments": [{"words": [first]}, {"words": [second]}]}
        self.assertEqual(normalize_words(data), {"words": [first, second]})

    def test_missing_or_empty_timestamps(self):
        for data in (
            {}, {"words": []}, {"words": None}, {"segments": []},
            {"segments": [{"text": "No timestamps"}]},
            {"segments": [{"words": []}]},
        ):
            with self.subTest(data=data), self.assertRaisesRegex(ValueError, "timestamps|nonempty words"):
                normalize_words(data)

    def test_invalid_containers_and_words(self):
        for data in (
            [], {"segments": [None]}, {"words": [None]},
            {"words": [{"start": 0, "end": 1}]},
            *({"words": [{"word": word, "start": 0, "end": 1}]} for word in ("", "  ", 7)),
        ):
            with self.subTest(data=data), self.assertRaises(ValueError):
                normalize_words(data)

    def test_missing_or_invalid_times(self):
        for field in ("start", "end"):
            for value in (None, "0", True, -1, float("nan"), float("inf"), float("-inf")):
                word = {"word": "test", "start": 0, "end": 1, field: value}
                with self.subTest(field=field, value=value), self.assertRaisesRegex(ValueError, field):
                    normalize_words({"words": [word]})
            word = {"word": "test", "start": 0, "end": 1}
            del word[field]
            with self.subTest(missing=field), self.assertRaisesRegex(ValueError, field):
                normalize_words({"words": [word]})

    def test_end_before_start(self):
        with self.assertRaisesRegex(ValueError, "end must be greater"):
            normalize_words({"words": [{"word": "test", "start": 2, "end": 1}]})

    def test_cli_writes_utf8_and_reports_count(self):
        with tempfile.TemporaryDirectory() as temporary:
            source = Path(temporary) / "input.json"
            output = Path(temporary) / "nested" / "words.json"
            expected = {"words": [{"word": " ch\u00e0o", "start": 0, "end": 1}]}
            source.write_text(json.dumps({"segments": [expected]}), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(SCRIPT), str(source), str(output)],
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(output.read_text(encoding="utf-8")), expected)
            self.assertIn("ch\u00e0o".encode("utf-8"), output.read_bytes())
            self.assertIn("Wrote 1 words", result.stdout)
            self.assertIn(str(output), result.stdout)

    def test_cli_rejects_invalid_input_without_output_or_content_leak(self):
        with tempfile.TemporaryDirectory() as temporary:
            source = Path(temporary) / "input.json"
            output = Path(temporary) / "words.json"
            source.write_text(
                json.dumps({"words": [{"word": "private-test-content", "start": 0}]}),
                encoding="utf-8",
            )
            result = subprocess.run(
                [sys.executable, str(SCRIPT), str(source), str(output)],
                capture_output=True, text=True,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("words[0].end", result.stderr)
            self.assertNotIn("private-test-content", result.stdout + result.stderr)
            self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
