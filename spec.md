# Spec — Multi-Model Comparison Tool

## Goal

Ask one question to four LLMs via OpenRouter and show each answer with its speed and cost, so I can compare models for a real task.

## Input

* A single question (string). Hardcode first; later read from input.

## Output (per model)

* answer text
* latency (seconds)
* tokens (in/out)
* cost (USD)

## Models (OpenRouter IDs)

| Model | Input | Output |
|---|---|---|
| meta-llama/llama-3.1-8b-instruct | $0.02/M | $0.03/M |
| qwen/qwen-2.5-7b-instruct | $0.04/M | $0.10/M |
| qwen/qwen-2.5-72b-instruct | $0.36/M | $0.40/M |
| google/gemini-2.5-flash-lite | $0.10/M | $0.40/M |

## Pipeline

1. Load OPENROUTER_API_KEY from `.env`.
2. For each model: send the question, time the call, read token usage.
3. cost = in_tokens * in_price + out_tokens * out_price.
4. Print all four results side by side.

## Error handling

* Wrap each model call in try/except; on failure, log it and continue.

## Done when

* One run shows four answers, each with speed and cost.
* One failing model does not stop the others.
* No API key appears in the code.

## Model Selection Rationale

* **Llama 3.1 8B Instruct**: Ultra-low-cost open-source model from Meta, ideal for fast and cheap inference.
* **Qwen 2.5 7B Instruct**: Lightweight Qwen model with strong instruction-following at minimal cost.
* **Qwen 2.5 72B Instruct**: Larger Qwen model offering higher quality with still-affordable pricing.
* **Gemini 2.5 Flash-Lite**: Google's ultra-low-cost, low-latency model optimized for speed and scalability.

This combination prioritizes cost efficiency while still spanning a range of model sizes and providers, helping users find the best quality-to-cost ratio for their specific use case.
