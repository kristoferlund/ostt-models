# models

Default local model registry for [OSTT](https://ostt.app). Models in this repository are shown by default in the OSTT TUI and are available to all OSTT users.

## Files

- `models-v2.json`: the registry read by current OSTT versions. Contains Whisper, Parakeet, Moonshine, Voxtral, and Cohere Transcribe 2 models.
- `models.json`: Whisper-only registry for older OSTT versions, which reject the whole file if any entry has a provider they do not know. Keep its Whisper entries in sync with `models-v2.json`, and never add other providers to it.

## JSON Schema

| Field                | Description                                       |
|----------------------|---------------------------------------------------|
| `id`                 | Unique model identifier                           |
| `provider_id`        | Local transcription engine/provider (`whisper`, `parakeet`, `moonshine`, `voxtral`, or `cohere`) |
| `name`               | Human-readable model name                         |
| `description`        | Short description of the model                    |
| `languages`          | Supported language codes (e.g. `["multi"]`, `["sv"]`) |
| `size_mb`            | Download size in MiB, rounded up (`ceil(bytes / 1048576)`) |
| `url`                | Direct download URL to the model file (ggml `.bin` or `.gguf`), pinned to an immutable revision |
| `recommended_hardware` | Hardware guidance for running the model        |
| `sha256`             | SHA-256 of the model file, verified against Hugging Face LFS metadata |
| `category`           | `"canonical"` for upstream models, `"regional"` for localized models, `"community"` for third-party post-trained models |
| `group_id`           | Logical group for UI organisation (`parakeet`, `ggerganov`, `distil-whisper`, `klang`, `kblab`, `nbailab`, `finnish-nlp`, `nemotron`, `moonshine`, `voxtral`, `cohere`) |
| `streaming`          | Optional boolean (`true` for streaming-capable local models; omitted or `false` otherwise) |

Models are grouped by publisher and model family, with compact alternatives after the full-precision models.

## Klang Pianissimo Norwegian (2026-12-17)

`parakeet/pianissimo-no` uses Klang AI's [recommended Q8_0 GGUF](https://huggingface.co/KlangAI/pianissimo-no-gguf) (710 MiB, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). The [Norwegian model](https://huggingface.co/KlangAI/pianissimo-no) supports both written standards in one download. Bokmål is the default.

```sh
ostt model local download pianissimo-no
ostt transcribe audio.wav -m parakeet/pianissimo-no --param language=nb  # Bokmål
ostt transcribe audio.wav -m parakeet/pianissimo-no --param language=nn  # Nynorsk
```

## Streaming Models (2026-12-04)

Added streaming-capable GGUF models to `models-v2.json` across three engines supported by `transcribe.cpp` (`parakeet`, `moonshine`, and `voxtral`), each marked with `"streaming": true`:
- **Parakeet / Nemotron**: `parakeet/nemotron-3.5-asr-streaming-0.6b` (28 languages), `parakeet/nemotron-labs-unified-asr-0.6b` (25 European languages), and `parakeet/nemotron-speech-streaming-en-0.6b` (English).
- **Moonshine Streaming**: `moonshine/moonshine-streaming-tiny`, `moonshine/moonshine-streaming-small`, and `moonshine/moonshine-streaming-medium` (English).
- **Voxtral Realtime**: `voxtral/voxtral-mini-4b-realtime-q4` and `voxtral/voxtral-mini-4b-realtime-q8` (13 languages, Apache-2.0).

All entries are pinned to immutable `handy-computer` Hugging Face revisions with LFS SHA-256 verification. Older OSTT clients ignore unknown providers and unknown fields.

## Finnish Whisper (2026-12-03)

Added Finnish-NLP's Finnish Whisper fine-tunes as `whisper/fi-whisper-tiny`, `whisper/fi-whisper-medium` and `whisper/fi-whisper-large-v3`. The files are the publisher's own whisper.cpp conversions in [Finnish-NLP/Finnish-finetuned-whisper-models-ggml-format](https://huggingface.co/Finnish-NLP/Finnish-finetuned-whisper-models-ggml-format), under Apache-2.0, with pinned revisions and SHA-256 values from Hugging Face LFS metadata. They are Whisper models, so they are in both `models-v2.json` and `models.json`.

The large-v3 model card ([Finnish-NLP/whisper-large-finnish-v3](https://huggingface.co/Finnish-NLP/whisper-large-finnish-v3)) reports 8.23% WER on Common Voice 11 and 8.21% on FLEURS, against 10.42% and 10.20% for OpenAI's Whisper large-v3 (normalized text). No WER is published for the tiny and medium files. The tiny model was run with OSTT on a Finnish spoken-Wikipedia clip; the medium and large-v3 headers were checked to be standard whisper.cpp files, with large-v3 matching the shape of the canonical large-v3. Set `language=fi` for best results.

## Klang Pianissimo (2026-11-05)

Added Klang AI's [Danish](https://huggingface.co/KlangAI/pianissimo-da-gguf) and [Swedish](https://huggingface.co/KlangAI/pianissimo-sv-gguf) Pianissimo models as `parakeet/pianissimo-da` and `parakeet/pianissimo-sv`. Both use the publisher-recommended Q8_0 GGUF (706 MiB each), with pinned revisions and SHA-256 values from Hugging Face LFS metadata. They are Parakeet models, not Whisper models, so they appear only in `models-v2.json`. The models are published by Klang AI under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

Both are approximately 600M-parameter Parakeet v3 fine-tunes with punctuation and capitalization. Klang reports training on approximately 70,000 hours of Danish speech and 50,000 hours of Swedish speech. Read the official [Danish model page](https://klang.ai/pianissimo-da/) and [Swedish model page](https://klang.ai/pianissimo-sv/), or the original Hugging Face model cards for [Danish](https://huggingface.co/KlangAI/pianissimo-da) and [Swedish](https://huggingface.co/KlangAI/pianissimo-sv). The [OSTT Pianissimo guide](https://ostt.ai/guide/pianissimo) covers setup, attributed benchmarks, precision variants, and OSTT-specific limitations.

**CLI compatibility:** Parakeet language settings require OSTT 0.0.35 or newer. Check that `ostt model params parakeet/pianissimo-sv` lists `language`; older builds reject the flag and ignore saved language settings. The registry entries alone do not add that CLI support.

Download them from `ostt model`. Klang's instructions require an explicit language: pass `--param language=da` or `--param language=sv`, or save these model-specific settings in `ostt.toml`:

```toml
[parakeet.pianissimo-da.params]
language = "da"

[parakeet.pianissimo-sv.params]
language = "sv"
```

## Catalog refresh (2026-10-20)

- Added English-only Whisper Tiny/Base/Small/Medium and [Distil-Whisper Large v3.5](https://huggingface.co/distil-whisper/distil-large-v3.5-ggml). These models do not support multilingual transcription.
- Added upstream Small Q5_1, Medium/Large v3/Turbo Q5_0, and Turbo Q8_0, plus official KB/NB Whisper Large Q5_0. Quantization reduces download size and weight memory, not necessarily latency; accuracy can change. Smaller regional quantizations and every English/quantization combination are intentionally omitted to keep the picker focused.
- All 32 files have immutable revision URLs and SHA-256 values from upstream LFS metadata. Existing IDs and filenames are preserved. Checksums describe the actual downloadable GGML/GGUF file, not the original PyTorch weights.
- Rechecked the four Parakeet entries; their revisions and metadata are unchanged. Removed the unsupported claim that Ultra is universally the most accurate Parakeet model.
- No Qwen, Moonshine, Canary or Voxtral local entries: OSTT currently exposes only Whisper and Parakeet engines. A `.gguf` extension alone does not establish engine compatibility. Older Whisper Large v1/v2 and older Distil releases are not added alongside the current models.

Primary artifact sources: [whisper.cpp](https://huggingface.co/ggerganov/whisper.cpp/tree/5359861c739e955e79d9a303bcbc70fb988958b1), [KBLab](https://huggingface.co/KBLab), [NbAiLab](https://huggingface.co/NbAiLab), [Distil-Whisper](https://huggingface.co/distil-whisper/distil-large-v3.5-ggml), and [handy-computer](https://huggingface.co/handy-computer). Exact revisions are recorded in each entry's URL.

## Validation

Python 3.11+; no third-party dependencies:

```sh
python3 -m unittest -v
python3 validate_registry.py
python3 validate_registry.py --remote
```

Offline tests protect schema safety, unique destinations, pinned URLs/checksums, and exact legacy/current Whisper parity. `--remote` checks every file's size and SHA-256 against the pinned Hugging Face revision without downloading weights. It fails on missing files, changed metadata or unavailable upstream requests; it is not an inference/accuracy test. Live checks are kept out of CI to avoid upstream network outages blocking unrelated changes.
