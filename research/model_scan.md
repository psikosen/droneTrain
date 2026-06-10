# Model Research Scan

Generated: 2026-06-09 17:24:04 EDT

Project: AI Balloon Companion

Indoor soft floating companion that follows its owner, avoids obstacles, speaks, and shows emotion.

## Research Agents

- `model_scout` every 14 days: Track small LLM, VLM, detector, and tracker candidates for edge deployment. Outputs: research/model_scan.md, docs/model_research_2026.md.
- `sim_scout` every 30 days: Track simulator and sim-to-real options for hover/follow training. Outputs: docs/simulation_viewer.md.
- `hardware_safety_scout` every 30 days: Track flight-controller, range-sensor, battery, EDF, and failsafe requirements. Outputs: docs/hardware.md, docs/safety.md.

## Candidate Model Metadata

| Model | Task | Downloads | Likes | Gated | Last Modified | Notes |
| --- | --- | ---: | ---: | --- | --- | --- |
| [HuggingFaceTB/SmolVLM2-500M-Video-Instruct](https://huggingface.co/HuggingFaceTB/SmolVLM2-500M-Video-Instruct) | image-text-to-text | 628083 | 148 | False | 2025-04-08T07:25:40.000Z | transformers, onnx, safetensors, smolvlm, image-text-to-text |
| [LiquidAI/LFM2.5-350M](https://huggingface.co/LiquidAI/LFM2.5-350M) | text-generation | 83119 | 327 | False | 2026-06-03T17:31:38.000Z | transformers, safetensors, lfm2, text-generation, liquid |
| [LiquidAI/LFM2.5-VL-450M](https://huggingface.co/LiquidAI/LFM2.5-VL-450M) | image-text-to-text | 765520 | 184 | False | 2026-04-08T19:38:36.000Z | transformers, safetensors, lfm2_vl, image-text-to-text, liquid |
| [PekingU/rtdetr_r50vd](https://huggingface.co/PekingU/rtdetr_r50vd) | object-detection | 49147 | 33 | False | 2025-02-06T10:37:28.000Z | transformers, safetensors, rt_detr, object-detection, vision |
| [Ultralytics/YOLO11](https://huggingface.co/Ultralytics/YOLO11) | - | 7686 | 195 | False | 2026-01-26T17:50:33.000Z | ultralytics, en, zh, ja, ru |
| [google/functiongemma-270m-it](https://huggingface.co/google/functiongemma-270m-it) | text-generation | 168710 | 1012 | manual | 2026-01-14T09:33:54.000Z | transformers, safetensors, gemma3, gemma, google |
| [google/gemma-3-1b-it](https://huggingface.co/google/gemma-3-1b-it) | text-generation | 1658957 | 998 | manual | 2025-04-04T13:12:40.000Z | transformers, safetensors, gemma3_text, text-generation, conversational |
| [google/gemma-3-270m-it](https://huggingface.co/google/gemma-3-270m-it) | text-generation | 127163 | 593 | manual | 2025-08-14T07:35:07.000Z | transformers, safetensors, gemma3, gemma, google |
| [google/gemma-3n-E2B-it-litert-preview](https://huggingface.co/google/gemma-3n-E2B-it-litert-preview) | image-text-to-text | 0 | 584 | manual | 2025-05-20T20:11:35.000Z | image-text-to-text, arxiv:1905.07830, arxiv:1905.10044, arxiv:1911.11641, arxiv:1904.09728 |
| [google/gemma-4-12B-it-qat-w4a16-ct](https://huggingface.co/google/gemma-4-12B-it-qat-w4a16-ct) | any-to-any | 171853 | 20 | False | 2026-06-05T15:48:54.000Z | transformers, safetensors, gemma4_unified, image-text-to-text, any-to-any |
| [google/gemma-4-26B-A4B-it-qat-q4_0-unquantized](https://huggingface.co/google/gemma-4-26B-A4B-it-qat-q4_0-unquantized) | image-text-to-text | 1795 | 18 | False | 2026-06-05T15:48:51.000Z | transformers, safetensors, gemma4, image-text-to-text, conversational |
| [google/gemma-4-26B-A4B-it-qat-q4_0-unquantized-assistant](https://huggingface.co/google/gemma-4-26B-A4B-it-qat-q4_0-unquantized-assistant) | image-text-to-text | 438 | 7 | False | 2026-06-05T15:48:53.000Z | transformers, safetensors, gemma4_assistant, text-generation, image-text-to-text |
| [google/gemma-4-31B-it-qat-w4a16-ct](https://huggingface.co/google/gemma-4-31B-it-qat-w4a16-ct) | image-text-to-text | 25654 | 19 | False | 2026-06-05T15:48:54.000Z | transformers, safetensors, gemma4, image-text-to-text, conversational |
| [google/gemma-4-E2B-it-qat-mobile-ct](https://huggingface.co/google/gemma-4-E2B-it-qat-mobile-ct) | any-to-any | 1374 | 13 | False | 2026-06-05T20:33:30.000Z | transformers, safetensors, gemma4, image-text-to-text, any-to-any |
| [google/gemma-4-E2B-it-qat-mobile-transformers](https://huggingface.co/google/gemma-4-E2B-it-qat-mobile-transformers) | any-to-any | 1083 | 21 | False | 2026-06-05T20:31:18.000Z | transformers, safetensors, gemma4, any-to-any, base_model:google/gemma-4-E2B-it |
| [google/gemma-4-E4B-it-qat-mobile-ct](https://huggingface.co/google/gemma-4-E4B-it-qat-mobile-ct) | any-to-any | 1161 | 11 | False | 2026-06-05T20:34:27.000Z | transformers, safetensors, gemma4, image-text-to-text, any-to-any |
| [google/gemma-4-E4B-it-qat-mobile-transformers](https://huggingface.co/google/gemma-4-E4B-it-qat-mobile-transformers) | any-to-any | 451 | 13 | False | 2026-06-05T20:32:13.000Z | transformers, safetensors, gemma4, any-to-any, base_model:google/gemma-4-E4B-it |
| [google/gemma-4-E4B-it-qat-q4_0-gguf](https://huggingface.co/google/gemma-4-E4B-it-qat-q4_0-gguf) | any-to-any | 16610 | 35 | False | 2026-06-06T15:57:01.000Z | gguf, any-to-any, base_model:google/gemma-4-E4B-it-qat-q4_0-unquantized, base_model:quantized:google/gemma-4-E4B-it-qat-q4_0-unquantized, license:apache-2.0 |

## Control-Loop Rule

Flight control should use deterministic estimators, trackers, and safety gates. LLMs and VLMs belong in slower async loops for narration, scene summaries, debugging, tool routing, and emotion selection.
