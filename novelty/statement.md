# Novelty Statement

## Scalable Repository-Level C-to-Rust Translation

This paper reports original research on repository-level C-to-Rust translation with large language models (LLMs). Some prior techniques run tests to order the translation or have the LLM build parts of the Rust skeleton, and agentic techniques leave most of these decisions to LLM agents.

Our main contribution, Rustine, plans the translation with static analysis before calling an LLM. It uses the C program's dependence graph to order translation units, build a compilable Rust skeleton, and pick each prompt's dependencies. The LLM then translates and repairs one unit at a time. We also introduce adaptive in-context learning: when a compiler error persists, Rustine retrieves or generates a repair example indexed by the Rust error code. Without these examples, unsafe constructs roughly doubled across subjects.

Rustine compiled all 22 repositories, the largest with 18,130 lines; no baseline did so with DeepSeek models. With Claude Haiku 5.5, it matched or beat the agentic ReCodeAgent's assertion pass rate on every repository, at 77.6% lower cost and in 78.9% less time on average. Both the translation technique and the repair strategy are new, so the paper goes beyond additional empirical results or minor variants of prior work.
