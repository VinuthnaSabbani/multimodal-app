import os
import time
from dotenv import load_dotenv
from openai import OpenAI

# Load OPENROUTER_API_KEY (and any other vars) from .env into os.environ
load_dotenv()

# Point the OpenAI client at OpenRouter instead of api.openai.com
client = OpenAI(
    api_key=os.environ["OPENROUTER_API_KEY"],
    base_url="https://openrouter.ai/api/v1",
)

QUESTION = "What is the capital of France? Answer in one sentence."
TIMEOUT = 30  # seconds per model call

MODELS = [
    "meta-llama/llama-3.1-8b-instruct",
    "qwen/qwen-2.5-7b-instruct",
    "qwen/qwen-2.5-72b-instruct",
    "google/gemini-2.5-flash-lite",
]

# Prices per million tokens (as of 2026-06; verify at openrouter.ai/<model>)
PRICES = {
    "meta-llama/llama-3.1-8b-instruct": {"in": 0.02, "out": 0.03},
    "qwen/qwen-2.5-7b-instruct":        {"in": 0.04, "out": 0.10},
    "qwen/qwen-2.5-72b-instruct":        {"in": 0.36, "out": 0.40},
    "google/gemini-2.5-flash-lite":      {"in": 0.10, "out": 0.40},
}


def ask(question, model):
    start = time.time()
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": question}],
        max_tokens=512,
        timeout=TIMEOUT,
    )
    latency = time.time() - start

    answer = response.choices[0].message.content
    tokens_in = response.usage.prompt_tokens
    tokens_out = response.usage.completion_tokens

    p = PRICES[model]
    cost = (tokens_in / 1_000_000 * p["in"]) + (tokens_out / 1_000_000 * p["out"])

    return answer, latency, tokens_in, tokens_out, cost


results = []
for model in MODELS:
    try:
        answer, latency, tokens_in, tokens_out, cost = ask(QUESTION, model)
        results.append({"model": model, "answer": answer,
                        "latency": latency, "cost": cost, "error": None})
    except Exception as e:
        results.append({"model": model, "error": str(e)})

# Column widths
W_MODEL, W_ANSWER, W_LATENCY, W_COST = 36, 44, 9, 12

header = (f"{'MODEL':<{W_MODEL}}  {'ANSWER':<{W_ANSWER}}"
          f"  {'LATENCY':>{W_LATENCY}}  {'COST':>{W_COST}}")
print(header)
print("-" * len(header))

for r in results:
    model = r["model"]
    if r["error"]:
        err = ("ERROR: " + r["error"])[:W_ANSWER]
        print(f"{model:<{W_MODEL}}  {err:<{W_ANSWER}}  {'—':>{W_LATENCY}}  {'—':>{W_COST}}")
    else:
        preview = r["answer"].replace("\n", " ")
        if len(preview) > W_ANSWER:
            preview = preview[:W_ANSWER - 1] + "…"
        latency_str = f"{r['latency']:.2f}s"
        cost_str = f"${r['cost']:.6f}"
        print(f"{model:<{W_MODEL}}  {preview:<{W_ANSWER}}"
              f"  {latency_str:>{W_LATENCY}}  {cost_str:>{W_COST}}")
