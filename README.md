# Compliance AI

**RAG-based regulatory compliance assessment: check internal policies against regulatory frameworks, with reasoning and supporting evidence for every requirement.**

![Status](https://img.shields.io/badge/status-working%20prototype-blue) ![Python](https://img.shields.io/badge/python-3.x-3776AB) ![FastAPI](https://img.shields.io/badge/backend-FastAPI-009688) ![React](https://img.shields.io/badge/frontend-React%20%2B%20Vite-61DAFB)

Compliance AI assesses an organization's policy and procedure documents against the requirements of a regulatory framework. It extracts requirements from the framework, retrieves the most relevant evidence from the organization's documents, and uses an LLM to produce a requirement-level compliance status with reasoning and the evidence behind it.

Built as an AI/ML internship project and implemented as a working end-to-end prototype.

\---

## Table of Contents

* [Why this project](#why-this-project)
* [How it works](#how-it-works)
* [Key features](#key-features)
* [Retrieval pipeline](#retrieval-pipeline)
* [Evidence-grounded assessment](#evidence-grounded-assessment)
* [Efficiency and recovery](#efficiency-and-recovery)
* [Application Screenshots](#application-screenshots)
* [Tech stack](#tech-stack)
* [Storage](#storage)
* [Prototype validation](#prototype-validation)
* [Limitations](#limitations)
* [Roadmap](#roadmap)
* [Disclaimer](#disclaimer)
* [Repository note](#repository-note)

\---

## Why this project

Compliance reviews are largely manual. Reviewers read a framework, identify each requirement, find the matching evidence across several policy documents, compare, and write up the gaps. This is slow, and gets harder as frameworks grow to hundreds of clauses and organizations maintain many policy documents.

Compliance AI automates the repetitive parts of that workflow so reviewers can spend their time validating results rather than searching for evidence.

## How it works

```mermaid
flowchart LR
    subgraph A["1. Framework ingestion"]
        F["Framework document"] --> C["Clause extraction"] --> R["Requirement extraction"] --> FR[("Framework repository")]
    end

    subgraph B["2. Organization documents"]
        O["Policy documents"] --> CH["Chunking"] --> E["Embeddings"] --> H["Hybrid retrieval"] --> RR["Reranking"]
    end

    subgraph C2["3. Assessment"]
        Q["Requirement"] --> EV["Evidence selection"] --> L["LLM assessment"] --> OUT["Status + reasoning + evidence"]
    end

    FR --> Q
    RR --> EV
```

1. **Ingest** a regulatory framework, extract its clauses, and pull out explicit compliance requirements.
2. **Process** the organization's policy documents: extract, clean, chunk, and embed them.
3. **Retrieve** evidence for each requirement using hybrid search followed by reranking.
4. **Assess** each requirement with an LLM, using only the retrieved evidence.
5. **Report** the status, reasoning, and supporting evidence per requirement.

## Key features

### Framework ingestion and management

* Pattern-based clause detection covering sections, clauses, chapters, articles, annexes, annexures, appendices, schedules, and numbered clauses.
* LLM-based extraction of explicit compliance requirements, stored with clause metadata.
* Central framework repository with publishing, version tracking, and active and historical versions.
* Admin-controlled framework management; users select from approved frameworks.

### Organization document processing

* Upload, text extraction, and cleaning.
* Recursive text chunking with metadata preserved.
* Embedding generation and persistent vector storage.

### Assessment output

For every requirement the system returns a **status**, the **reasoning**, and the **matched evidence**.

|Status|Meaning|
|-|-|
|Compliant|Evidence fully addresses the requirement|
|Partially Compliant|Evidence addresses part of the requirement|
|Non-Compliant|Evidence shows the requirement is not met|
|Insufficient Evidence|Not enough evidence to make a confident call|
|Not Applicable|Requirement does not apply|

### Interfaces

|Role|Can do|
|-|-|
|**Admin**|Upload and publish frameworks, maintain versions, manage repository data|
|**User**|Select an approved framework, upload organization documents, run assessments, view reports, review requirement-level results and evidence|

## Retrieval pipeline

Regulators and organizations rarely use identical wording, but exact terms and identifiers still matter. The pipeline combines both signals:

1. **Query:** the extracted requirement is the retrieval query.
2. **Semantic search:** the query is embedded with BGE and matched against organization chunks.
3. **Keyword search:** BM25 retrieves candidates on exact term relevance.
4. **Hybrid ranking:** the two rankings are merged with Reciprocal Rank Fusion (RRF).
5. **Reranking:** a cross-encoder rescores candidates on requirement-to-chunk relevance.
6. **Evidence selection:** the best evidence is passed to the compliance analyzer.
7. **Assessment:** the LLM evaluates the requirement against that evidence.

## Evidence-grounded assessment

The prompts instruct the LLM to:

* use **only** the supplied evidence, with no outside knowledge or unsupported assumptions;
* assess the specific requirement, including its qualifiers;
* cite the evidence that supports the conclusion;
* return *Insufficient Evidence* when the documents do not support a confident answer.

## Efficiency and recovery

* **Resumable requirement extraction:** retries skip runs that already succeeded and restart from the point of failure, avoiding unnecessary LLM calls.
* **Requirement-level checkpointing:** Compliance analysis saves completed requirement results progressively, allowing interrupted runs to resume without repeating completed work.
* **Content-based run identification:** Each analysis is assigned a SHA-256-based run ID derived from the framework ID and selected organization document content hashes. Matching content produces the same run identity, enabling safe checkpoint reuse when the document content matches.
* **Checkpoint validation:** Saved checkpoints are validated against the selected document content hashes before previously completed results are reused.



\## Application Screenshots



\### 1. Home Page





![Compliance AI Home](docs/images/home.png)



\### 2. Admin Dashboard





![Admin Dashboard](docs/images/admin-dashboard.png)



\### 3. Framework Upload and Review





![Framework Upload and Review](docs/images/upload-framework-review.png)



\### 4. User Dashboard





![User Dashboard](docs/images/user-dashboard.png)





\### 5. Analysis in Progress





![Compliance Analysis in Progress](docs/images/analysis-in-progress.png)



\### 6. Compliance Assessment Summary





![Assessment Summary](docs/images/assessment-summary.png)



\### 7. Requirement-Level Evidence





![Requirement Evidence](docs/images/requirement-evidence.png)



## Tech stack

|Component|Technology|
|-|-|
|Language|Python|
|Backend API|FastAPI, served with Uvicorn|
|Frontend|React, Vite|
|Database / ORM|PostgreSQL, SQLAlchemy|
|Document processing|PyMuPDF and related libraries|
|Chunking|Recursive character text splitting|
|Embeddings|`BAAI/bge-base-en-v1.5` via Sentence Transformers|
|Vector database|ChromaDB|
|Keyword retrieval|BM25|
|Rank fusion|Reciprocal Rank Fusion (RRF)|
|Reranking|Cross-encoder|
|LLM|Groq API|
|Document storage|Azure Blob Storage|
|Checkpointing|Persistent checkpoint files|

## Storage

|Store|Holds|
|-|-|
|**PostgreSQL**|Frameworks, versions, requirements, assessment records, report data|
|**ChromaDB**|Embedded organization document chunks for semantic retrieval|
|**Azure Blob Storage**|Uploaded organization documents|

## Prototype validation

The full workflow has been tested end to end: framework ingestion, clause and requirement extraction, publishing and version management, document upload and processing, embedding, hybrid retrieval, reranking, LLM assessment, report generation, and retrieval of saved reports. Both the Admin and User interfaces were exercised.

The prototype produced all of the main outcomes: Compliant, Partially Compliant, Non-Compliant, and Insufficient Evidence.

## Limitations

This is a working prototype. It does not replace professional compliance review or regulatory interpretation.

* LLM assessments need human validation.
* Retrieved evidence may miss wider context.
* Results depend on document formatting, extraction quality, and completeness.
* Framework interpretation can require domain expertise.
* Further evaluation is needed before any production or enterprise use.

Treat results as decision support, not as legal or regulatory conclusions.

## Roadmap

* [ ] **LLM reliability:** structured output validation, stronger evidence grounding, controlled retries, further safeguards against unsupported conclusions
* [ ] **Clause-level assessment:** assess a single clause or requirement without running a full assessment
* [ ] **Framework change analysis:** compare versions (new, modified, unchanged, removed clauses) and flag requirements that need reassessment
* [ ] **Evaluation:** a curated dataset to measure retrieval relevance, evidence coverage, extraction accuracy, assessment consistency, and unsupported-conclusion rate
* [ ] **Scalability and deployment:** cloud deployment, monitoring, performance optimization
* [ ] **Security:** authentication and authorization, role-based access control, audit logging, secure document handling

## Disclaimer

Compliance AI is an AI-assisted prototype for research, learning, and decision-support purposes. Its output is not legal advice or a definitive regulatory interpretation and should be reviewed by qualified compliance professionals.

## Repository note

Regulatory framework documents, organization policy documents, environment-specific configuration, credentials, and local development data are excluded from this repository.
