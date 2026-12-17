import copy
import unittest

from validate_registry import artifact_parts, load_registries, validate


class RegistryTests(unittest.TestCase):
    def setUp(self):
        self.current, self.legacy = load_registries()

    def test_published_registries_remain_compatible(self):
        validate(self.current, self.legacy)

    def test_non_whisper_entries_cannot_break_old_clients(self):
        self.legacy["models"].append(copy.deepcopy(next(
            model for model in self.current["models"] if model["provider_id"] == "parakeet")))
        with self.assertRaisesRegex(ValueError, "Legacy registry"):
            validate(self.current, self.legacy)

    def test_whisper_metadata_cannot_drift_between_clients(self):
        self.legacy["models"][0]["description"] += " changed"
        with self.assertRaisesRegex(ValueError, "Legacy registry"):
            validate(self.current, self.legacy)

    def test_mutable_urls_and_unverified_downloads_are_rejected(self):
        for field, value, message in [
            ("url", self.current["models"][0]["url"].replace(
                artifact_parts(self.current["models"][0])[1], "main"), "pinned"),
            ("sha256", None, "SHA-256"),
            ("id", "../escape", "Unsafe"),
            ("provider_id", "unknown-engine", "unsupported provider"),
            ("streaming", "yes", "streaming must be a boolean"),
        ]:
            current = copy.deepcopy(self.current)
            current["models"][0][field] = value
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, message):
                validate(current, self.legacy)

    def test_duplicate_download_destinations_are_rejected(self):
        self.current["models"].append(copy.deepcopy(self.current["models"][0]))
        with self.assertRaisesRegex(ValueError, "duplicate model ID"):
            validate(self.current, self.legacy)

    def test_english_models_do_not_advertise_multilingual_support(self):
        for model in self.current["models"]:
            if (
                model["id"].endswith(".en")
                or model["id"] == "distil-large-v3.5"
                or "-en-" in model["id"]
                or model["provider_id"] == "moonshine"
            ):
                self.assertEqual(model["languages"], ["en"], model["id"])

    def test_pianissimo_uses_parakeet_and_language_specific_recommended_gguf(self):
        models = {model["id"]: model for model in self.current["models"]}
        for suffix, languages in (("da", ["da"]), ("no", ["no", "nb", "nn"]), ("sv", ["sv"])):
            model_id = f"pianissimo-{suffix}"
            with self.subTest(model=model_id):
                model = models[model_id]
                self.assertEqual(model["provider_id"], "parakeet")
                self.assertEqual(model["group_id"], "klang")
                self.assertEqual(model["languages"], languages)
                repo, _, filename = artifact_parts(model)
                self.assertEqual(repo, f"KlangAI/{model_id}-gguf")
                self.assertEqual(filename, f"{model_id}-Q8_0.gguf")
                # Norwegian has two output standards; "no" is for discovery.
                for language in ("nb", "nn") if suffix == "no" else (suffix,):
                    self.assertIn(f"language={language}", model["description"])


    def test_streaming_entries_use_supported_gguf_engines(self):
        streaming = [model for model in self.current["models"] if model.get("streaming")]
        self.assertGreaterEqual(len(streaming), 6)
        for model in streaming:
            self.assertIn(model["provider_id"], {"parakeet", "moonshine", "voxtral"})
            self.assertTrue(model["url"].endswith(".gguf"), model["id"])

    def test_local_group_ordering(self):
        groups = []
        for model in self.current["models"]:
            if not groups or groups[-1] != model["group_id"]:
                groups.append(model["group_id"])
        self.assertEqual(
            groups,
            [
                "parakeet",
                "ggerganov",
                "distil-whisper",
                "klang",
                "kblab",
                "nbailab",
                "finnish-nlp",
                "nemotron",
                "moonshine",
                "voxtral",
                "cohere",
            ],
        )


if __name__ == "__main__":
    unittest.main()
