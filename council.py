"""
AI Council — simplest possible prototype.

Routes a question to multiple LLMs via OpenRouter, then synthesises
their answers into a single, better response. This is a single-layer
Mixture-of-Agents (MoA) pattern: fan out → collect → synthesise.

Usage:
    python council.py "What are the trade-offs of microservices vs monoliths?"

Requires:
    - openai package (pip install openai)
    - OPENROUTER_API_KEY environment variable
    - OpenRouter account (https://openrouter.ai)
"""

import os
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed

from openai import OpenAI

# ── Configuration ───────────────────────────────────────────────────────────

API_KEY = os.environ.get("OPENROUTER_API_KEY")
BASE_URL = "https://openrouter.ai/api/v1"

# The "council" — diverse models that bring different strengths.
# Swap or add models from https://openrouter.ai/models
COUNCIL_MODELS = [
    "anthropic/claude-3.5-sonnet",
    "openai/gpt-4o",
    "google/gemini-2.0-flash-001",
]

# The "synthesiser" — reads all council responses and writes the final answer.
# Should be a strong model; can be the same as a council member or different.
SYNTHESISER_MODEL = "anthropic/claude-3.5-sonnet"

# ── Core ────────────────────────────────────────────────────────────────────

client = OpenAI(base_url=BASE_URL, api_key=API_KEY) if API_KEY else None


def ask_model(model: str, question: str, system: str = "") -> str:
    """Send a question to a single model, return its answer."""
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": question})

    response = client.chat.completions.create(model=model, messages=messages)
    return response.choices[0].message.content


def council(question: str) -> dict:
    """
    Route a question to multiple models in parallel, then synthesise.

    Returns a dict with:
        - question: the original question
        - council_responses: {model_name: response} from each council member
        - synthesised_answer: the final synthesised response
    """
    if not client:
        sys.exit("Error: OPENROUTER_API_KEY not set. See .env.example")

    # 1. Fan out — ask each council member in parallel
    responses: dict[str, str] = {}
    with ThreadPoolExecutor(max_workers=len(COUNCIL_MODELS)) as pool:
        futures = {
            pool.submit(ask_model, model, question): model
            for model in COUNCIL_MODELS
        }
        for future in as_completed(futures):
            model = futures[future]
            try:
                responses[model] = future.result()
            except Exception as exc:
                responses[model] = f"[Error: {exc}]"

    # 2. Collect — format all council responses for the synthesiser
    council_output = "\n\n---\n\n".join(
        f"## {model}\n\n{answer}" for model, answer in responses.items()
    )

    synthesis_prompt = f"""You are the chair of an AI council. Multiple AI models were asked the same question. Your job is to synthesise their answers into a single, authoritative response.

Question: {question}

Council responses:

{council_output}

---

Provide a synthesised answer that:
1. Identifies where the models agree (high confidence)
2. Notes where they disagree (uncertainty)
3. Combines the best insights from all responses
4. Is more accurate and complete than any individual response

Synthesised answer:"""

    # 3. Synthesise — the aggregator produces the final answer
    final_answer = ask_model(SYNTHESISER_MODEL, synthesis_prompt)

    return {
        "question": question,
        "council_responses": responses,
        "synthesised_answer": final_answer,
    }


# ── CLI ─────────────────────────────────────────────────────────────────────


def main():
    if len(sys.argv) < 2:
        sys.exit('Usage: python council.py "your question here"')

    question = " ".join(sys.argv[1:])

    print(f"Question: {question}")
    print(f"Council: {', '.join(m.split('/')[-1] for m in COUNCIL_MODELS)}")
    print(f"Synthesiser: {SYNTHESISER_MODEL.split('/')[-1]}")
    print()

    result = council(question)

    print("=" * 70)
    print("SYNTHESISED ANSWER")
    print("=" * 70)
    print(result["synthesised_answer"])
    print()
    print("-" * 70)
    print("INDIVIDUAL COUNCIL RESPONSES")
    print("-" * 70)
    for model, answer in result["council_responses"].items():
        print(f"\n### {model}\n")
        print(answer)


if __name__ == "__main__":
    main()
