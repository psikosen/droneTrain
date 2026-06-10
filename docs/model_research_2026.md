# Model Research - 2026-06-09 Update

This plan tracks current model choices for the companion and should be refreshed with:

```bash
python -m drone_train.research.agents --config configs/research_agents.yaml --out research/model_scan.md
```

## Current Recommendation

Gemma 3 is no longer the default for this project. As of this update, the Google watchlist should lead with Gemma 4 QAT/mobile variants for multimodal companion reasoning and keep Gemma 3 only as a legacy fallback or compatibility check.

| Capability | First Choice | Why | Flight Loop? |
| --- | --- | --- | --- |
| Owner/person detection | YOLO11/YOLO26 nano-class detector, with YOLO-World/YOLOE for dataset discovery | Deterministic boxes are easier to time, gate, and test than a VLM. | Detector output only, safety-gated. |
| Owner tracking | ByteTrack first, OC-SORT/BoT-SORT if needed | Smooths detector boxes and reduces identity jumps. | Yes, as deterministic tracking state. |
| Live camera scene summaries | `google/gemma-4-E2B-it-qat-mobile-transformers`; test `google/gemma-4-E4B-it-qat-mobile-transformers` if hardware allows | Gemma 4 E2B/E4B are current Google edge-oriented multimodal models with image/audio support and mobile QAT formats. | No. Async summaries only. |
| Personality/tool routing | `google/gemma-4-E2B-it-qat-mobile-transformers`, or `google/functiongemma-270m-it` for tiny structured tool calls | Gemma 4 adds native system-role support and function-calling capability; FunctionGemma remains useful if the Pi needs a much smaller intent router. | No. |
| Edge alternative | `LiquidAI/LFM2.5-350M` and `LiquidAI/LFM2.5-VL-450M` | Good non-Google candidates for small text/VLM experiments, especially if runtime packaging is easier. | No. |
| Offboard teacher on RTX 5090 | `google/gemma-4-12B-it-qat-w4a16-ct`, `google/gemma-4-26B-A4B-it-qat-q4_0-unquantized`, or `google/gemma-4-31B-it-qat-w4a16-ct` | Use larger models to critique logs, label scenes, design curriculum, and generate synthetic scenarios. | Offline only. |
| Speech | Whisper.cpp/faster-whisper plus Piper/Kokoro-style TTS | Mature local speech stack; easy to move between Pi and workstation. | No. |

## Notes From Current Sources

- The official Google Hugging Face org now lists Gemma 4 QAT mobile models, including E2B/E4B mobile transformer and compressed-tensor variants, and recently updated larger Gemma 4 QAT models: https://huggingface.co/google
- Google's Gemma 4 model card describes E2B/E4B as edge/mobile-oriented multimodal models with text, image, and audio support, plus 128K context for the small models: https://huggingface.co/google/gemma-4-E2B-it-qat-mobile-transformers
- Google AI docs list Gemma 4 memory planning numbers: E2B mobile around 1.1 GB and mobile text-only around 0.84 GB, E4B mobile around 2.5 GB and mobile text-only around 2.2 GB. These are load estimates only; camera, detector, OS, runtime, and KV cache still matter: https://ai.google.dev/gemma/docs/core
- Gemma 4 QAT formats include mobile-optimized, GGUF, compressed tensors, and unquantized QAT checkpoints. That gives us a path for Pi/edge tests, llama.cpp-style local tests, and 5090/vLLM experiments.
- Liquid LFM2.5 models remain worth measuring, but they should be alternatives rather than the primary Google-latest plan: https://huggingface.co/LiquidAI

## Architecture Rule

Use perception models to produce observations, not direct motor commands. The control path is:

camera/range sensors -> detector/tracker -> deterministic follow controller -> safety gate -> flight-controller setpoint

The personality path is separate:

camera/mic/logs -> VLM/ASR/LLM -> speech/emotion/memory/goals

Only validated goals enter the setpoint path.

## Practical Runtime Split

- 20 Hz: follow setpoints and safety gate.
- 5-15 Hz: detector/tracker, depending on Pi/accelerator latency.
- 0.1-1 Hz: VLM scene summary from selected frames or short clips.
- 0.2-2 Hz: personality, memory, emotion, and speech turns.
- Offline/5090: teacher labeling, sim curriculum generation, model comparison, and policy training.

If a model cannot consistently meet its assigned loop rate with thermal headroom, move it to the async path or run it on the 5090 dev machine during testing.
