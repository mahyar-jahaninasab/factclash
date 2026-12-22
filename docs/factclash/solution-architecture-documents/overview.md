# FactClash: Solution Architecture Overview

| Field | Value |
| --- | --- |
| Date | 2026-11-21, updated 2026-12-21 |
| Author(s) | mahyar |
| Status | Draft |

## 1. Context

FactClash sits between an application that builds context for an LLM and the LLM itself.

- **Caller:** an application that retrieves passages (a RAG pipeline or an agent). It sends them to FactClash before its LLM call, with each source's details and reliability score.
- **The caller's LLM:** receives the context. FactClash never calls it. (FactClash's own LLM judge, from v0.2.0, is a separate model.)
- **Monitor output:** one JSON log line per flagged clash in v0.1.0. The store is added in v0.2.0.
- **PostgreSQL with pgvector (v0.1.0):** keeps the hypotheses, their vectors and their cluster memberships across requests (§3.1).
- **Later:** an LLM provider for the judge (v0.2.0), the full store in PostgreSQL (v0.2.0), Neo4j (v0.3.0).

## 2. Package layout

Code is grouped by layer, following Architecture Patterns with Python (where `core/` is called the domain and `api/` an entrypoint). Dependencies point inward: `api/` → `services/` → `core/` ← `adapters/`. Inside a layer, each feature gets its own subfolder once it has code there (for example `adapters/hypothesis_extraction/`).

```
src/factclash/
├── core/        entities, business rules, interfaces
├── services/    use cases
├── adapters/    implementations that talk to the outside world
└── api/         the FastAPI app (later cli/ and mcp/ beside it)
```

| Package | Holds | First used |
| --- | --- | --- |
| `core/` | Entities and value types (Source, Fact, Evidence, Hypothesis, Premise, status records, Passage, Clash); business rules that need no outside library (the rule-based screeners; pairing inside a cluster); and the interfaces the outer layers implement: hypothesis extractor, embedder, clusterer, clustering store, screener, monitor, store, judge | v0.1.0 |
| `services/` | Use cases, one per thing FactClash does: check a context (v0.1.0), cluster hypotheses (v0.1.0), resolve unsure pairs (v0.2.0), store and retrieve facts (v0.2.0, v0.3.0), train a cheaper tier (v0.4.0). Each receives its adapters through the interfaces in `core/`. | v0.1.0 |
| `adapters/` | Implementations that talk to the outside world: spaCy hypothesis extractor, embedding model, HDBSCAN clusterer (scikit-learn), PostgreSQL with pgvector clustering store (v0.1.0), JSON log monitor, NLI screener (v0.2.0), LLM judge client (v0.2.0), PostgreSQL store with pgvector (v0.2.0), Neo4j fact graph (v0.3.0), model training (v0.4.0) | v0.1.0 |
| `api/` | The FastAPI app, routes, the dependencies that choose which adapters to plug in, and the API's request and response schemas | v0.1.0 |
| `cli/`, `mcp/` | Other ways in, with the same job as `api/`: the evaluation command (CD-11) and the MCP server (CD-24) | later |

### Rules

- `core/` imports nothing else from FactClash, and nothing from FastAPI, spaCy, scikit-learn or database libraries.
- `services/` imports only `core/`. It never names a concrete adapter.
- `adapters/` import `core/` to implement its interfaces, plus their own external library.
- `api/` (and later `cli/`, `mcp/`) wires everything together: it builds the adapters, passes them to the services, and converts between API schemas and `core/` objects. API schemas never reach `core/`.
- Every interface in `core/` has a fake for tests (Architecture Patterns, ch. 2).

## 3. Components

| Component | Where | Job | In | Out |
| --- | --- | --- | --- | --- |
| API | `api/` | Validates the request, converts it to domain objects, calls the use case, answers the caller | HTTP request | HTTP response without the clash |
| Check-a-context use case | `services/` | Runs extraction, pairing, screening and monitoring for one request; from v0.2.0 also sends unsure pairs to the judge | Domain context | Hypotheses with flags |
| Hypothesis extractor | interface in `core/`, spaCy version in `adapters/` | Checks each sentence, skips the ones its rules can't read reliably with a reason, and turns the rest into hypotheses (plain and conditional); from v0.2.0, skipped sentences can go to an LLM fallback | Passages with sources | Hypotheses, skipped sentences with reasons |
| Clustering | use case in `services/clustering/`; embedder, clusterer and clustering store interfaces in `core/`; embedding model, HDBSCAN (scikit-learn) and PostgreSQL with pgvector in `adapters/` | Groups the hypotheses about the same thing, judged by meaning rather than exact wording, and keeps the groups across requests (§3.1) | New hypotheses | Clusters and the unclustered hypothesis ids |
| Pairing | `core/` | Pairs the hypotheses inside each cluster, instead of every hypothesis with every other. A hypothesis in two clusters is paired in both. | Clusters | Candidate pairs |
| Screeners | interface and rule-based screeners in `core/`; NLI screener in `adapters/` (v0.2.0) | One strategy per kind of clash, all behind one interface. Each pair goes through each screener. | Candidate pairs | Clash type and score per pair |
| Monitor | interface in `core/`, JSON log version in `adapters/` | Records each flagged clash | Flagged clash | One JSON log line |
| Judge | interface in `core/`, LLM client in `adapters/` (v0.2.0) | Makes the final call on pairs the screeners are unsure about | Unsure pairs | Decision with a reason |
| Store | interface in `core/`, PostgreSQL with pgvector in `adapters/` (v0.2.0) | Keeps context, facts, premises, hypotheses and judge decisions; finds entries that mean the same thing | Domain objects | Stored records, similar entries |
| Fact graph | `adapters/` (v0.3.0) | Holds verified facts as a graph for GraphRAG | Verified facts | Graph queries |
| Learner | use case in `services/`, trainer in `adapters/` (v0.4.0) | Trains the cheaper tiers on judge decisions | Judge decisions | Models that take over confident cases |

### 3.1 Clustering

Pairing compares only the hypotheses that are about the same thing. "The same thing" is decided by meaning: each hypothesis becomes a vector, and hypotheses whose vectors sit close together form a cluster. Clusters are kept across requests, so a new hypothesis meets the ones stored before it.

- **Saving:** every new hypothesis is embedded and saved with its vector, whatever happens next.
- **Between full runs:** a semantic search compares a new hypothesis with the clustered ones. For each cluster it counts the members with a similarity of 0.9 or more and turns that into a normalized score. The hypothesis joins every cluster whose score passes a threshold, so it can sit in more than one cluster. If no cluster passes, it stays unclustered.
- **Full run:** HDBSCAN clusters every stored hypothesis, clustered and unclustered together. Each hypothesis gets one cluster or none, every membership is replaced, and the cluster ids are numbered afresh.
- **What starts a full run:** the unclustered hypotheses can form a cluster of their own; or the clustered hypotheses have grown by more than 40% through joins since the last full run and the unclustered ones number about 70% of the smallest cluster.
- **First run:** nothing is clustered until 100 hypotheses are unclustered. Until then there is no run, the new ones stay unclustered, nothing is paired, and there is no error.
- **Like any other:** hypotheses from the same source, and hypotheses with no subject, are clustered like the rest.
- **Inside the adapters:** HDBSCAN marks noise as -1. That label never leaves the clusterer adapter; `core/` speaks only of clusters and unclustered ids.
- **Cluster ids:** they hold until the next full run. Nothing outside clustering keeps a cluster id between runs; pairing reads the clusters fresh each time.

| Table (PostgreSQL) | Holds |
| --- | --- |
| hypotheses | the statement and the other hypothesis fields, by hypothesis id |
| vectors (pgvector) | one vector per hypothesis id, with the version of the embedder that made it |
| memberships | hypothesis id → cluster id, one row per membership. The only place that says which hypotheses a cluster holds. |
| clusters | cluster id → the cluster's own properties |

Tickets: full runs and the first trigger (CD-31), the embedding model and the similarity threshold (CD-39, CD-40), the PostgreSQL tables (CD-41), joins between runs and the growth trigger (CD-42).

## 4. One request, end to end (v0.1.0)

Two retrieved passages: source A says "The cluster runs 3 replicas." and source B says "The cluster runs 5 replicas."

1. The caller sends both passages with their sources to the API (today `POST /api/v1/contradictions/nlp`).
2. `api/` validates the request against the API schemas, converts it into domain objects, builds the adapters (spaCy hypothesis extractor, embedder, clusterer, clustering store, JSON log monitor) and calls the check-a-context use case in `services/`.
3. The use case asks the hypothesis extractor for hypotheses. Both sentences pass the sentence check, so nothing is skipped, and it returns passage A with one hypothesis (subject "cluster", statement "The cluster runs 3 replicas.") and passage B with one hypothesis (subject "cluster", statement "The cluster runs 5 replicas.").
4. The clustering use case embeds both hypotheses and saves them. Say the store already holds enough hypotheses for clustering, and both land in the same cluster. Pairing in `core/` then makes one candidate pair from that cluster. (Until the store holds 100 unclustered hypotheses there is no first run, so both stay unclustered and nothing is paired; see next-steps.md, decision 14.)
5. The quantity screener sees the same subject, reads the numbers in the two sentences (3 and 5) and flags a clash with a score. The strict screener has nothing to say.
6. The clash's Hypothesis gets its flag. The use case hands the clash to the monitor, which writes one JSON log line with both hypotheses, their sources, the clash type, the score and the time each step took.
7. The API answers without the clash.

From v0.2.0, the use case sends pairs the screeners are unsure about to the judge, and stores the judge's decision, both through their interfaces in `core/`.

## 5. From the old code to this layout

Done in CD-37 (2026-11-24), files moved with no behaviour change:

| Before | Now |
| --- | --- |
| `app/main.py` | `api/main.py` |
| `contradictions/router.py`, `dependencies.py`, `schemas.py` | `api/router.py`, `api/dependencies.py`, `api/schemas.py` |
| `domain/schemas.py`, `domain/helpers.py` | `core/models.py`, `core/helpers.py` |
| `domain/dependencies.py` (loads the spaCy model) | `api/nlp_model.py` |
| `services/analyzer/preprocessor.py` | `adapters/hypothesis_extraction/spacy_extractor.py` |

Still to move:

| Today | Moves to |
| --- | --- |
| `services/analyzer/base.py` (analyzer interface, registry) | `core/` as the screener interface, once it no longer imports the API schemas |
| `services/analyzer/nlp_based.py` (`NLPAnalyzer`, fixed answer) | replaced by the screeners (CD-9, CD-4) |

## 6. Related documents

- [next-steps.md](../functional-requirements/next-steps.md): what FactClash does and the release plan
- [ADR-0001](../decision-records/ADR-0001.md): hybrid NLP and LLM architecture
- [ADR-0002](../decision-records/ADR-0002.md): hybrid NLI pipeline
- [reasoning.md](../domain-model/entities/reasoning.md): the reasoning entities
- [contradictions.md](../domain-model/cross-cutting/contradictions.md): contradiction types
- [spec.md](../functional-requirements/spec.md): input, detection and output
