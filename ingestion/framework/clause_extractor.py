from ingestion.framework.patterns import HEADING_PATTERNS


class ClauseExtractor:

    def extract(self, text: str) -> list:
        """
        Extract clauses from the framework document.

        Candidate headings are identified using the configured
        heading patterns. Numeric candidates are validated
        using the clause numbering hierarchy.
        """

        for pattern_index, pattern in enumerate(HEADING_PATTERNS):

            matches = list(pattern.finditer(text))

            if not matches:
                continue

            if pattern_index == 0:

                matches = self._filter_numeric_matches(
                    matches
                )

            if matches:

                return self._build_clauses(
                    matches,
                    text
                )

        return []

    def _filter_numeric_matches(self, matches) -> list:

        valid_matches = []

        current_parent = None
        last_child = None

        for match in matches:

            clause_id = match.group("id").strip()

            # -------------------------------------------------
            # Child clause: 3.1, 3.2, 3.3...
            # -------------------------------------------------

            if "." in clause_id:

                parts = clause_id.split(".")

                if len(parts) != 2:
                    continue

                parent_id = parts[0]

                try:
                    child_id = int(parts[1])
                except ValueError:
                    continue

                # Child must belong to current parent
                if current_parent != parent_id:
                    continue

                # First child must start at .1
                if last_child is None:

                    if child_id != 1:
                        continue

                # Subsequent children must increment
                elif child_id != last_child + 1:

                    continue

                valid_matches.append(match)

                last_child = child_id

                continue

            # -------------------------------------------------
            # Top-level clause: 1, 2, 3, 4...
            # -------------------------------------------------

            try:
                parent_id = int(clause_id)

            except ValueError:
                continue

            # Reject obvious years / long numeric values
            if parent_id >= 100:
                continue

            # -------------------------------------------------
            # First parent
            # -------------------------------------------------

            if current_parent is None:

                valid_matches.append(match)

                current_parent = str(parent_id)

                last_child = None

                continue

            # -------------------------------------------------
            # New parent must increment
            # -------------------------------------------------

            expected_parent = int(current_parent) + 1

            if parent_id != expected_parent:
                continue

            valid_matches.append(match)

            current_parent = str(parent_id)

            last_child = None

        return valid_matches

    def _build_clauses(
        self,
        matches,
        text: str
    ) -> list:

        clauses = []

        for index, match in enumerate(matches):

            start = match.start()

            if index < len(matches) - 1:

                end = matches[index + 1].start()

            else:

                end = len(text)

            content = text[start:end].strip()

            clauses.append(
                {
                    "clause_id":
                        match.group("id").strip(),

                    "title":
                        match.group("title").strip(),

                    "content":
                        content
                }
            )

        return clauses