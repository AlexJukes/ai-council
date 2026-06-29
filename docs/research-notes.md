# AI Council — Research Notes

Compiled research on multi-model routing, debate, and synthesis architectures.

## Key Papers

### Mixture-of-Agents (MoA) — Together AI
- **Paper**: "Mixture-of-Agents Eliminates the Accuracy-Optimality Tradeoff in LLMs" (Jun 2024)
- **ArXiv**: https://arxiv.org/abs/2406.04692
- **Code**: https://github.com/togetherAI/MoA
- Multi-layered: N proposer models answer in parallel → aggregator LLM synthesises → feeds next layer
- Open-source models only achieved 65.1% LC win rate on AlpacaEval 2.0, beating GPT-4o (~57.5%)
- Sweet spot: 3 layers, 3-6 models per layer

### Multi-Agent Debate — MIT
- **Paper**: "Improving Factuality and Reasoning through Multiagent Debate" (May 2023)
- **ArXiv**: https://arxiv.org/abs/2305.14325
- **Code**: https://github.com/composable-models/llm_debate
- Models answer independently, then see each other's answers and revise (3-5 rounds)
- Risk: "collapse" where all agents converge on wrong answer
- Follow-up on diversity: https://arxiv.org/abs/2305.19118

### Self-Consistency — Google
- **Paper**: "Self-Consistency Improves Chain of Thought Reasoning" (Mar 2022)
- **ArXiv**: https://arxiv.org/abs/2203.11171
- Sample N CoT paths from same model → majority vote
- GSM8K: 57% → 74% with self-consistency
- Extension — Universal Self-Consistency: https://arxiv.org/abs/2311.17311 (LLM selects most consistent answer for free-form text)

### LLM-Blender
- **Paper**: "LLM-Blender: Ensembling Large Language Models with Pairwise Ranking and Generative Fusion" (Jun 2023)
- **ArXiv**: https://arxiv.org/abs/2306.02561
- **Code**: https://github.com/yuchenlin/LLM-Blender
- Pairwise ranking → select best → optional generative fusion

### More Agents Is All You Need
- **ArXiv**: https://arxiv.org/abs/2402.05120
- Scaling law: even copies of the same model improve with majority voting (diminishing but monotonic gains)

### FrugalGPT — Stanford
- **ArXiv**: https://arxiv.org/abs/2305.05176
- **Code**: https://github.com/stanford-futuredata/FrugalGPT
- Cascade: try cheap model first, escalate if confidence low
- Also includes score aggregation variant (council-like)

## Frameworks Supporting Composition

| Framework | Pattern | URL |
|---|---|---|
| LangGraph | Map-reduce / Send API | github.com/langchain-ai/langgraph |
| AutoGen | GroupChat + manager agent | github.com/microsoft/autogen |
| CrewAI | Hierarchical / consensual | github.com/crewAIInc/crewAI |
| DSPy | Ensemble module | github.com/stanfordnlp/dspy |
| ChatHub | Side-by-side (human aggregator) | chathub.gg |

## Pattern Taxonomy

1. **Map-Reduce Synthesis** (MoA, LangGraph): fan out → aggregator LLM synthesises → final answer
2. **Iterative Debate** (MIT Debate): models argue and revise over rounds
3. **Voting/Majority** (Self-Consistency): N samples → majority vote (best for verifiable answers)
4. **Ranking + Selection** (LLM-Blender): pairwise ranker → select/fuse best
5. **Router/Cascade** (FrugalGPT, RouteLLM): classify query → route to appropriate model
6. **Hierarchical/Manager** (AutoGen, CrewAI): manager delegates to specialists → synthesises

## Key Insights

- LLM-based aggregation > simple voting for open-ended generation
- Diversity matters: different architectures/training = more signal for synthesiser
- 3 layers is the sweet spot for MoA; diminishing returns after
- The judge/synthesiser should be as strong or stronger than the proposers
- Cost multiplies by N agents (×layers for multi-layer MoA)
- Parallel fan-out adds only 1 round-trip; multi-layer adds 1 per layer
- Debate risks collapse; single-round aggregation avoids this
