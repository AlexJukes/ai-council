# AI Council

Simplest possible prototype of an "AI council" — a single query is routed to multiple LLMs in parallel, their answers are collected, and a synthesiser model produces a final response that's better than any individual answer.

This is a **single-layer Mixture-of-Agents (MoA)** pattern: fan out → collect → synthesise.

## How It Works

```
Question ──┬──► Model A ──┐
            ├──► Model B ──┼──► Synthesiser ──► Final Answer
            └──► Model C ──┘
```

1. **Fan out**: The question is sent to N diverse models in parallel (via OpenRouter)
2. **Collect**: All responses are gathered
3. **Synthesise**: A strong "synthesiser" model reads all responses and writes a new answer that identifies agreements, notes disagreements, and combines the best insights

## Quick Start

```bash
pip install openai
export OPENROUTER_API_KEY=sk-or-v1-your-key
python council.py "What are the trade-offs of microservices vs monoliths?"
```

Get an OpenRouter API key at [openrouter.ai/keys](https://openrouter.ai/keys).

## Configuration

Edit the constants at the top of `council.py`:

- `COUNCIL_MODELS` — list of models that form the council. Pick diverse models for maximum signal (different architectures/training = different perspectives).
- `SYNTHESISER_MODEL` — the model that synthesises all responses. Should be strong; can be the same as a council member or different.

Browse available models at [openrouter.ai/models](https://openrouter.ai/models).

## Why This Works

Research (particularly Together AI's [Mixture-of-Agents paper](https://arxiv.org/abs/2406.04692)) shows that combining multiple weaker models via LLM-based aggregation can outperform a single stronger model. The key insights:

- **Diversity matters**: Models with different architectures/training provide more signal to the synthesiser
- **LLM aggregation > voting**: Having a model read all responses and write a new answer outperforms majority voting for open-ended questions
- **Diminishing returns**: 3–6 models is the sweet spot; more adds cost without proportional gains

## Architecture Patterns

This prototype implements the simplest pattern (single-layer map-reduce). The broader AI council space includes:

- **Multi-layer MoA**: Stack multiple propose-aggregate layers (output of layer N feeds layer N+1)
- **Iterative debate**: Models see each other's answers and revise over multiple rounds
- **Voting/self-consistency**: Multiple samples + majority vote (best for verifiable answers like math)
- **Ranking + fusion**: Pairwise ranker selects best response, then generative fusion combines elements

See `docs/research-notes.md` for the full research landscape.

## Roadmap

- [ ] Config file support (YAML/TOML)
- [ ] Streaming responses
- [ ] Multi-layer MoA support
- [ ] Cost tracking per run
- [ ] Web UI

## License

MIT
