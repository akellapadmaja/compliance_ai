from sentence_transformers import CrossEncoder


class Reranker:

    def __init__(self):

        self.model = CrossEncoder(
            "cross-encoder/ms-marco-MiniLM-L-6-v2"
            )

    def rerank(self, query, results, top_k=5):

        if not results:
            return []

        pairs = [
            (query, result["text"])
            for result in results]

        scores = self.model.predict(pairs)

        ranked_results = sorted(
            zip(results, scores),
            key=lambda item: item[1],
            reverse=True
        )

        final_results = []

        for rank, (result, score) in enumerate(
            ranked_results[:top_k],
            start=1):

            result = result.copy()

            result["reranker_score"] = float(score)
            result["reranker_rank"] = rank

            final_results.append(result)

        return final_results