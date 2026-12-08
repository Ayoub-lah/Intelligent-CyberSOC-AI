"""Measure streaming inference for installed Ollama model variants."""
import argparse
import json
from statistics import median
from time import perf_counter

from ollama import Client

from backend.app.core.config import BASE_DIR, settings

SYSTEM = "Summarize the synthetic SOC observation in one sentence, without suggesting actions."
from llmops.provenance import provenance


def measure(client, model, observation, keep_alive):
    start = perf_counter()
    first_token_ms = None
    final = None
    for part in client.chat(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": observation},
        ],
        stream=True,
        keep_alive=keep_alive,
        options={"temperature": 0, "seed": 42, "num_predict": 128},
    ):
        if first_token_ms is None and part.message.content:
            first_token_ms = (perf_counter() - start) * 1000
        if part.done:
            final = part
    if first_token_ms is None or final is None or not final.eval_duration:
        raise RuntimeError("Missing token stream or inference timing")
    return {
        "ttft_ms": first_token_ms,
        "total_ms": (perf_counter() - start) * 1000,
        "tokens_per_second": (final.eval_count or 0) * 1e9 / final.eval_duration,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("models", nargs="+")
    parser.add_argument("--unload-after-request", action="store_true")
    args = parser.parse_args()
    data = json.loads((BASE_DIR / "data/evaluation/retrieval.json").read_text(encoding="utf-8"))
    client = Client(host=settings.OLLAMA_BASE_URL, timeout=settings.LLM_TIMEOUT, trust_env=False)
    keep_alive = 0 if args.unload_after_request else "5m"
    results = {}
    try:
        installed = {entry.model: entry for entry in client.list().models}
        for model in args.models:
            if model not in installed:
                parser.exit(1, f"Model not installed: {model}\n")
            samples = [measure(client, model, row["query"], keep_alive) for row in data]
            results[model] = {
                "digest": installed[model].digest,
                "quantization": (
                    installed[model].details.quantization_level if installed[model].details else None
                ),
                "medians": {
                    metric: round(median(sample[metric] for sample in samples), 3)
                    for metric in samples[0]
                },
                "samples": samples,
            }
    except (ConnectionError, OSError, RuntimeError) as error:
        parser.exit(1, f"Inference benchmark incomplete: {error}\n")
    print(json.dumps({
        "provenance": provenance("data/evaluation/retrieval.json", 'experiments/inference/run.py'),
        "keep_alive": keep_alive,
        "models": results,
    }, indent=2))


if __name__ == "__main__":
    main()
