from ingestion.framework.patterns import HEADING_PATTERNS


class ClauseExtractor:

    def extract(self, text: str) -> list:
        """
        Extract clauses from the framework document.

        Returns:
            [
                {
                    "clause_id": "...",
                    "title": "...",
                    "content": "..."
                }
            ]
        """

        for pattern in HEADING_PATTERNS:

            matches = list(pattern.finditer(text))

            if matches:
                return self._build_clauses(matches, text)

        return []

    def _build_clauses(self, matches, text: str) -> list:

        clauses = []

        for index, match in enumerate(matches):

            start = match.start()

            if index < len(matches) - 1:
                end = matches[index + 1].start()
            else:
                end = len(text)

            clauses.append({
                "clause_id": match.group("id").strip(),
                "title": match.group("title").strip(),
                "content": text[start:end].strip()
            })

        return clauses