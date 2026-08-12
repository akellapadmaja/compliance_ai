# Compliance AI

## Project Overview

Compliance AI is a Retrieval-Augmented Generation (RAG) based system designed to assess an organization's internal documents against regulatory/framework requirements.

The current implementation provides an end-to-end pipeline that:

- Reads a framework document
- Identifies clauses from the framework
- Extracts explicit compliance requirements
- Generates embeddings for organization document chunks
- Stores embeddings in ChromaDB
- Retrieves relevant organizational evidence for individual requirements
- Uses an LLM to evaluate the requirement against the retrieved evidence
- Produces a compliance status, reasoning, and matched evidence

The current implementation is a working prototype and is being developed further toward a production-oriented Compliance AI solution.

---

## Current Architecture

The current system is divided into two major pipelines:

### 1. Framework Ingestion Pipeline

Framework Document
        |
        v
Document Reading
        |
        v
Clause Extraction
        |
        v
Requirement Extraction
        |
        v
Framework Requirements

Clauses are identified using pattern-based extraction for structures such as:

. Section
. Clause
. Chapter
. Article
. Annex
. Annexure
. Appendix
. Schedule
. Numbered clauses

The extracted clauses are then passed to an LLM to identify explicit compliance requirements.

2. Organization Document and Retrieval Pipeline

Organization Documents
        |
        v
Document Reading / Cleaning
        |
        v
Chunking
        |
        v
BGE Embeddings
        |
        v
ChromaDB
        |
        v
Semantic Retrieval
        |
        v
Distance Threshold Filtering
        |
        v
Relevant Evidence
        |
        v
LLM Compliance Analysis
        |
        v
Compliance Result

For each framework requirement, the system retrieves the most relevant organization document chunks and provides only the relevant evidence to the LLM for assessment.


Current Implementation:

1.Framework Clause Extraction

Framework clauses are currently identified using regular-expression based patterns.
This approach was selected because regulatory/framework documents commonly contain identifiable structural markers. Pattern-based extraction provides a deterministic first stage for identifying the framework structure without relying entirely on an LLM.

2. Requirement Extraction:

After clause extraction, each clause is sent to the LLM with instructions to identify explicit compliance requirements. 
The requirement extraction prompt instructs the model to:

. Extract every explicit compliance requirement
. Keep one requirement per object
. Avoid merging separate requirements
. Ignore explanations and informative text
. Return structured JSON

The extracted requirements are associated with their corresponding:

. Clause ID
. Clause title
. Requirement text

3. Embedding Model:

The current embedding model is BAAI/bge-base-en-v1.5
It is implemented using the sentence-transformers library. The model is used to generate embeddings for organization document chunks and user/query text.

Embeddings are normalized before storage and retrieval.

- Why BGE?

The project requires semantic similarity rather than relying only on exact keyword matching.

For example, a framework requirement may use different terminology from an organization's policy document while expressing a related concept. Semantic embeddings allow the system to identify such conceptual similarity. Keyword-only retrieval is planned as a future enhancement through hybrid search.

4. Vector Database:

The current vector database is: ChromaDB
ChromaDB is configured using its persistent local client. ChromaDB was selected for the current prototype because, 
    . It is simple to integrate with Python
    . It supports vector similarity search
    . It provides persistent local storage
    . It does not require an external vector database service for the prototype
    . It avoids additional API/service costs during development
    . It allows the retrieval architecture to be developed locally

Potential production alternatives include managed vector databases such as Pinecone, cloud-native vector storage options depending on scalability, security and organizational requirements.

5. Retrieval:

The current retrieval implementation uses semantic vector similarity.

Requirement
     |
     v
Requirement Embedding
     |
     v
ChromaDB Similarity Search
     |
     v
Top-K Organization Chunks
     |
     v
Distance Threshold
     |
     v
Relevant Evidence

The current configuration retrieves the top 5 candidates. A distance threshold is then applied so that retrieved chunks that are not sufficiently similar are excluded before being sent to the LLM. This was introduced because simply sending a fixed number of top-K chunks to the LLM can result in unrelated evidence being considered during compliance analysis.

6. Compliance Analysis:

The compliance analyzer compares one framework requirement against the retrieved organization evidence.

The LLM is instructed to:

. Use only the supplied organization evidence
. Avoid outside knowledge
. Avoid assumptions
. Ignore unrelated evidence
. Evaluate evidence against the specific requirement
. Verify qualifiers and conditions explicitly

The current output structure contains:

{
    "status": "",
    "reason": "",
    "matched_evidence": []
}

And supported compliance statuses include:
 . Compliant
 . Partially Compliant
 . Non-Compliant
 . Insufficient Evidence
 . Not Applicable


 Prototype Validation:

 The current pipeline has been tested using:

    . A fictional RBI-style framework document
    . Multiple organization policy documents
    . Multiple framework clauses and requirements

The prototype successfully performs the complete flow from framework ingestion through requirement extraction, organization document indexing, semantic retrieval, evidence filtering, and LLM-based compliance assessment.

The system has demonstrated different outcomes such as:

    . Compliant
    . Partially Compliant
    . Insufficient Evidence

The distance threshold also prevents low-relevance organization chunks from being passed to the LLM.

Current Challenges:

1. Evidence Grounding: The LLM can occasionally introduce information that is not directly relevant to the retrieved evidence. Further prompt refinement and stronger evidence-grounding mechanisms are required to ensure that compliance decisions are based strictly on the supplied organization evidence.

2. Semantic Search Only: The current retrieval implementation uses semantic similarity. Some compliance requirements may contain important exact terms, identifiers, or phrases where keyword matching can be valuable.Hybrid search combining semantic and keyword retrieval is therefore planned.

3. Repeated Framework Requirement Extraction: Currently, framework requirements can be extracted during processing runs. However, regulatory frameworks generally remain stable for a period while organization documents may change more frequently. Repeatedly extracting the same framework requirements can result in unnecessary LLM calls and increased latency. A persistent framework repository is therefore planned.

Planned Architecture Enhancements:

1. Framework Repository: The framework will become controlled system data rather than being uploaded by every user. and the framework repository will act as the controlled source of truth for approved framework requirements.

2. Framework Versioning: Frameworks may change over time. Instead of reprocessing an entire framework every time a new version is received, future versions will be compared with the previous version.

The system will identify:

    . New clauses
    . Modified clauses
    . Unchanged clauses
    . Removed clauses

Only affected requirements would need to be reprocessed where appropriate. This can reduce unnecessary LLM calls and improve processing efficiency.

3. Hybrid Search: The current implementation uses semantic search.

Future retrieval will combine: Semantic Search + Keyword Search -> Hybrid Retrieval

This is intended to improve retrieval when both conceptual similarity and exact terminology are important.

4. Improved LLM Reliability: Future improvements will include:

    . More reliable structured output
    . Better requirement extraction prompts
    . Controlled retry handling
    . Stronger evidence-grounding instructions
    . Improved validation of LLM responses

The objective is to reduce hallucination and ensure that compliance conclusions remain evidence-based.

Planned User Experience:

The final system is planned to support different user modes rather than requiring every user to perform a complete document comparison.

Mode 1: Full Compliance Assessment: This mode provides an overall compliance assessment /report

Mode 2: Clause-Level Assesement: A user may want to assess only a particular framework clause instead of running a complete assessment. This allows users to ask questions such as: Does our organization comply with this particular requirement?

Mode 3: Framework Q&A: The system will also support questions about the framework itself without performing a compliance comparison. For Example, What does the framework require regarding customer due diligence?
This mode is intended to make the framework easier to understand and navigate.

Planned ADMIN and USER Model:
The framework document is planned to be controlled by an administrator.

Administrator: The Administrator will be responsibile for,
    . Uploading Frameworks
    . Managing Framework versions
    . Maintaining Framework Repository

User: The user will be responsible for,
    . Selecting an approved framework
    . Uploading organization documents
    . Running Compliance assessments
    . Performing Clause Level assessments
    . Asking Framework related questions
    . Viewing Compliance reports

User will not be able to modify the Framework content. 

Project Structure:

Compliance_AI/
│
├── chunking/
│   └── chunk_manager.py
│
├── document/
│   ├── cleaner.py
│   └── reader.py
│
├── embedding/
│   ├── base_embedding.py
│   ├── bge_embedding.py
│   └── embedding_factory.py
│
├── ingestion/
│   ├── framework/
│   │   ├── clause_extractor.py
│   │   ├── framework_handler.py
│   │   ├── patterns.py
│   │   └── requirement_extractor.py
│   │
│   └── organization/
│       └── organization_handler.py
│
├── llm/
│   ├── base_llm.py
│   ├── gemini.py
│   ├── groq.py
│   ├── llm_factory.py
│   └── ollama.py
│
├── prompts/
│   └── prompt_builder.py
│
├── reporting/
│   └── report_generator.py
│
├── retrieval/
│   ├── base_retriever.py
│   ├── retriever_factory.py
│   └── vector_retriever.py
│
├── services/
│   ├── analyser.py
│   └── compliance_analyzer.py
│
├── utils/
│   ├── exceptions.py
│   └── json_parser.py
│
├── validation/
│   ├── compliance_validator.py
│   └── evidence_retriever.py
│
├── vectorstore/
│   ├── base_vectorstore.py
│   ├── chroma_store.py
│   └── vectorstore_factory.py
│
├── config.py
├── main.py
├── test.py
└── requirements.txt

Technology Stack:
| Component           | Current Technology                    |
| ------------------- | ------------------------------------- |
| Language            | Python                                |
| Document Processing | PyPDF / document processing libraries |
| Chunking            | Recursive chunking                    |
| Embeddings          | BAAI/bge-base-en-v1.5                 |
| Embedding Library   | Sentence Transformers                 |
| Vector Database     | ChromaDB                              |
| Retrieval           | Semantic similarity search            |
| LLM                 | Groq / Llama 3.1 8B Instant           |
| Architecture        | Retrieval-Augmented Generation (RAG)  |


Current Status: The current implementation has reached a working end-to-end RAG compliance assessment pipeline.

Note: Regulatory/framework and organization documents used during development and testing are not included in this repository.

API keys and other environment-specific configuration are also excluded from version control.