from config import Config
from retrieval.vector_retriever import VectorRetriever
from retrieval.bm25_retriever import BM25Retriever
from retrieval.reranker import Reranker


class HybridRetriever:

    def __init__(self):

        self.vector_retriever = VectorRetriever()
        self.bm25_retriever = BM25Retriever()
        self.reranker = Reranker()

    def retrieve(self, query, top_k=None, source=Config.ORGANIZATION_SOURCE, document_ids=None):

        if top_k is None:
            top_k = Config.TOP_K

    # Get more candidates from both retrieval methods
        candidate_k = max(top_k * 2, 10)

        vector_results = self.vector_retriever.retrieve(
        query,
        candidate_k,
        source,
        document_ids
        )

        bm25_results = self.bm25_retriever.retrieve(
        query,
        candidate_k,
        source,
        document_ids
        )

        print(
        "VECTOR:",
        [
            (
                r["metadata"]["document_name"],
                r["metadata"]["chunk_id"]
            )
            for r in vector_results
        ]
        )

        print(
        "BM25:",
        [
            (
                r["metadata"]["document_name"],
                r["metadata"]["chunk_id"]
            )
            for r in bm25_results
        ]
        )

    # RRF creates candidate pool
        rrf_results = self._rrf(
        vector_results,
        bm25_results,
        candidate_k
        )

        print(
        "RRF:",
        [
            (
                r["metadata"]["document_name"],
                r["metadata"]["chunk_id"]
            )
            for r in rrf_results
        ]
        )

    # Cross-encoder reranking
        final_results = self.reranker.rerank(
        query,
        rrf_results,
        top_k
        )

        print("\n" + "=" * 80)
        print("FINAL RERANKED EVIDENCE")
        print("=" * 80)

        for result in final_results:

            print(
            f"\nReranker Rank : "
            f"{result['reranker_rank']}"
            )

            print(
            f"Document      : "
            f"{result['metadata']['document_name']}"
            )

            print(
            f"Chunk ID      : "
            f"{result['metadata']['chunk_id']}"
            )

            print(
            f"RRF Score     : "
            f"{result['rrf_score']:.6f}"
            )

            print(
            f"Reranker Score: "
            f"{result['reranker_score']:.4f}"
            )

            print("Text:")
            print("-" * 80)
            #print(result["text"])
            print(result["text"].encode("utf-8", errors="replace").decode("utf-8"))
            print("-" * 80)

        return final_results
    def _rrf(self, vector_results, bm25_results, top_k):

        scores = {}
        documents = {}

        for rank, result in enumerate(vector_results, start=1):

            chunk_key = (result["metadata"]["document_name"], result["metadata"]["chunk_id"])

            scores[chunk_key] = scores.get(chunk_key, 0) + 1 / (60 + rank)  #standard RRF constant to prevent high ranks domination

            documents[chunk_key] = result.copy()

            documents[chunk_key]["vector_rank"] = rank
            documents[chunk_key]["vector_distance"] = result.get("distance")


        for rank, result in enumerate(bm25_results, start=1):

            chunk_key = (result["metadata"]["document_name"], result["metadata"]["chunk_id"])

            scores[chunk_key] = scores.get(chunk_key, 0) + 1 / (60 + rank)

            if chunk_key not in documents:
                documents[chunk_key] = result.copy()

            documents[chunk_key]["bm25_rank"] = rank
            documents[chunk_key]["bm25_score"] = result.get("score")


        ranked_ids = sorted(scores, key=scores.get, reverse=True) #sorting by combind score

        final_results = []

        for rank, chunk_key in enumerate(ranked_ids[:top_k], start=1):

            result = documents[chunk_key].copy()

            result["rrf_rank"] = rank
            result["rrf_score"] = scores[chunk_key]

            final_results.append(result)

        print("\n" + "=" * 80)
        print("FINAL RRF EVIDENCE")
        print("=" * 80)

        for result in final_results:

            print(f"\nRRF Rank       : {result['rrf_rank']}")

            print(f"Document       : " f"{result['metadata']['document_name']}")

            print(f"Chunk ID        : " f"{result['metadata']['chunk_id']}")

            print(f"RRF Score       : " f"{result['rrf_score']:.6f}")

            if "vector_distance" in result:
                print( f"Vector Distance : " f"{result['vector_distance']}")

            if "bm25_score" in result:
                print(f"BM25 Score      : " f"{result['bm25_score']:.4f}")

            print("Text:")
            print("-" * 80)
            #print(result["text"])
            print(result["text"].encode("utf-8", errors="replace").decode("utf-8"))
            print("-" * 80)

        return final_results