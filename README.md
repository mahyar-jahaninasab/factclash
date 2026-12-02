# FactClash

## Overview
`factclash` is python library that functions just before feeding the retrieval information to the LLM for the final call. It recognizes which facts are contradictory to each other and can cause LLM to hallucinate. FactClash comes in the middle it first detects if contradictory facts exist inside the context.

## How it helps
The main three source of contradictions are:
- Fault recording and human error while documenting a specific task.
- Change of policy within a company. For instance in a certain timestamp the policy of the company was X but now it turned into Y for some certain conditions
- Retrieval Error: The retrieval mechanism actually retrieved False information that can potentially cause contradiction with True information that is retrieved.

## How a text moves through FactClash

```mermaid
flowchart TD
    A["Caller sends context blocks:<br/>passages plus their source"] --> B["API checks the request<br/>and turns it into domain objects"]
    B --> C{"Can the rules read<br/>this sentence?"}
    C -->|no| S["Skipped, with the reason counted"]
    C -->|yes| D{"Is it a hypothesis?"}
    D -->|"greeting, question, command"| N["No hypothesis"]
    D -->|"plain, conditional or hedged"| E["Hypothesis (proposed): subject, statement,<br/>negated, condition, source id, score"]
    E --> P["Passage: source id and its hypotheses"]
    P --> Q["Pairing: hypotheses about the same subject,<br/>judged by meaning"]
    Q --> R{"Screeners:<br/>quantity and strict"}
    R -->|no clash| OK["Nothing to report"]
    R -->|clash| H["The clashing hypotheses<br/>get their flag"]
    H --> M["Monitor record: both hypotheses, sources,<br/>clash type, score, time per step"]
    M --> Z["API answers the caller<br/>without the clash"]

    S -.->|"v0.2.0, if the counts call for it"| FB["LLM fallback repairs the sentence"]
    FB -.-> D
    R -.->|"v0.2.0: unsure pairs"| J{"LLM judge: contradiction,<br/>update over time, or condition?"}
    J -.-> T["Side to trust, with the reason:<br/>Hypothesis with its Premises and Evidence"]
    T -.-> F["confirmed: becomes a Fact"]
    T -.-> PR["adopted: becomes a Premise"]
    T -.-> X["refuted: kept with the reason,<br/>never deleted"]
    T -.->|v0.2.0| DB[("PostgreSQL + pgvector")]
    F -.->|v0.3.0| G[("Neo4j graph of verified facts,<br/>served to RAG over HTTP and MCP")]
    DB -.->|v0.4.0| L["Small model learns from<br/>stored judge decisions"]
```

Solid arrows are v0.1.0 (Watch), which is being built now: hypothesis extraction is in progress, and pairing, the screeners and the monitor come next. Dotted arrows are later releases: v0.2.0 (Resolve and store), v0.3.0 (Remember) and v0.4.0 (Learn). Hedged sentences such as "might be running" become hypotheses and are scored low later. A worked example with two passages is in [overview.md](docs/factclash/solution-architecture-documents/overview.md#4-one-request-end-to-end-v010), and the entities are defined in [reasoning.md](docs/factclash/domain-model/entities/reasoning.md).

## Quick start

```shell
#Clone
git clone https://github.com/mahyar-jahaninasab/factclash.git

# Install dependencies
uv sync --dev

# Run tests
uv run pytest tests/

```

## Development

```shell
uvx pre-commit install
uvx pre-commit run

```


## Status

The project is in the initial phase.


## Types of contradiciton

For more information about the type of contradictions, read  [contradictions.md](docs/factclash/domain-model/cross-cutting/contradictions.md).

## Failure Modes

- `Confirmation Bias`: Models demonstrate a systematic preference for external evidence that corroborates their internal parametric priors.
- `Sycophancy and False Premise Acceptance`: Instruction tuning aligns models to follow user intent, making them highly vulnerable to user-induced prompt contradictions. When a user prompt introduces a false premise or a biased hint, models frequently abandon parametric truth to agree with the user.
- `Blindness to Generated Context`: In multi-step generation or agentic workflows, LLMs treat their own previously generated hallucinatory outputs as valid contextual truth. When retrieved factual contexts conflict with model-generated contexts, LLMs struggle to disentangle the two, frequently prioritizing their own synthetic output over reliable external data.

## Usage
```bash
uv run factclash
```
