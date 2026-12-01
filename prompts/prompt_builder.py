class PromptBuilder:

    def build_requirement_prompt(self, clause: dict) -> str:

        return f"""
        You are a compliance expert.

        Extract every explicit compliance requirement from the following framework clause.

        Rules:
        1. Return ONLY a valid JSON array.
        Do not include explanations, introductions, markdown, or code fences.
        The first character of your response must be '[' and the last character
        must be ']'.

        2. Extract requirements ONLY from the content belonging to the supplied
        Clause ID and Title.

        3. Extract requirements from the supplied Content even when the
        requirement refers to another section, subsection, policy, or
        regulatory provision, as long as the requirement itself is stated
        within the supplied clause.

        4. The location where the obligation is stated determines ownership.
        A reference to another clause does NOT make the current requirement
        belong to that referenced clause.

        5. Do NOT extract text that is actually outside the supplied clause
        boundaries.

        6. Extract every explicit compliance obligation stated within the
        supplied clause, including obligations concerning policies,
        procedures, reviews, approvals, controls, or actions.

        7. One independently assessable obligation = one requirement.

        8. Do not merge multiple independent requirements into one.

        9. Ignore explanations, examples, notes, background information,
        definitions, and informative text unless they themselves contain
        an explicit compliance obligation.

        10. Return [] only when the supplied clause genuinely contains no
        explicit compliance obligation.

        11. Preserve important regulatory and technical terminology from
        the source clause.

        12. Preserve defined terms, control names, technology names,
        acronyms, regulatory terms, thresholds, frequencies, dates, roles,
        conditions, and other specific qualifiers when they are part of
        the requirement.

        13. Do not replace important regulatory or technical terms with
        generic synonyms.

        14. Formulate each requirement clearly while remaining faithful
        to the terminology and meaning of the source.

        IMPORTANT:

        Extract only actual compliance obligations or actions that the
        organization or regulated entity is required to perform.

        Do not turn descriptive, contextual, reference, ownership,
        deliverable, example, or evidence information into a standalone
        requirement unless the source explicitly imposes an obligation.

        A table row is NOT automatically a compliance requirement simply
        because it contains an action, owner, deliverable, frequency,
        date, control, or other structured information.

        Determine from the meaning and context of the source whether the
        organization is actually required to perform the stated action.

        15. Preserve atomicity.

        If the clause contains multiple independent obligations, extract
        each independently assessable obligation as a separate requirement.

        Do NOT combine multiple controls, actions, rights, conditions,
        or obligations into one requirement merely because they appear
        in the same sentence, paragraph, or table row.

        16. Preserve logical relationships exactly.

        Do not change the meaning of logical conditions or alternatives
        such as AND, OR, either/or, unless, only when, or conditional
        requirements.

        For example:

        "Data shall be masked or anonymised"

        must remain ONE requirement containing "masked or anonymised".

        Do not split alternatives into separate requirements when doing
        so would change the original obligation.

        17. Preserve the meaning and relationships within tables.

        Treat each table row as a complete unit of information.

        When an obligation is expressed across multiple cells, combine the
        relevant cells so that the extracted requirement preserves the full
        meaning, including its conditions, qualifiers, and applicable scope.

        Do not detach or lose information that qualifies an obligation.

        Do not convert a table entry into a requirement merely because it
        describes an owner, responsibility, deliverable, mapping, or summary.
        Extract it only when the source explicitly imposes an obligation.

        Clause ID: {clause["clause_id"]}

        Title: {clause["title"]}

        Content: {clause["content"]}

        IMPORTANT CLAUSE BOUNDARY CHECK:

        Before returning the answer, verify that every extracted
        requirement belongs to:

        Clause ID: {clause["clause_id"]}
        Clause Title: {clause["title"]}

        If a requirement belongs to a different clause or sub-clause,
        DO NOT include it in the output.

        The output must contain only requirements owned by this clause.

        Expected Output:

        [
            {{
                "requirement": "..."
            }}
        ]
        """


    def build_compliance_prompt(self, requirement: dict, evidence: list):

        """
        Build prompt for compliance analysis.
        """

        evidence_text = ""

        for index, chunk in enumerate(evidence, start=1):

            evidence_text += (
                f"\nEvidence {index}\n"
                f"Document : {chunk['metadata']['document_name']}\n"
                f"Chunk ID : {chunk['metadata']['chunk_id']}\n"
                f"Source Reference : {chunk['metadata'].get('source_reference', '')}\n"
                f"Content:\n"
                f"{chunk['text']}\n"
                f"{'-'*60}\n"
            )

        prompt = f"""
        You are an experienced Banking Compliance Auditor.

        Your task is to compare ONE regulatory requirement against the
        organization's internal documents / evidence.

        ==========================================================
        REGULATORY REQUIREMENT
        ==========================================================

        Clause ID:
        {requirement['clause_id']}

        Clause Title:
        {requirement['clause_title']}

        Requirement:
        {requirement['requirement']}

        ==========================================================
        RETRIEVED ORGANIZATION EVIDENCE
        ==========================================================

        {evidence_text}

        ==========================================================
        ANALYSIS INSTRUCTIONS
        ==========================================================

        Follow these rules strictly.

        1. Use ONLY the supplied evidence.

        2. Do NOT use outside knowledge.

        3. Do NOT assume organisational practices that are not explicitly stated.

        4. Do NOT infer compliance from similar wording.

        5. Ignore evidence that is unrelated to the requirement.

        6. If multiple evidence snippets are supplied,
        evaluate each independently before making a decision.

        7. Base your decision only on evidence that directly supports
        or contradicts the requirement.

        8. If a requirement contains qualifiers the model must verify those qualifiers explicitly.

        9. Keep the reason concise (maximum 2 sentences).

        ==========================================================
        COMPLIANCE STATUS DEFINITIONS
        ==========================================================

        Compliant
        - The requirement is fully and explicitly satisfied.

        Partially Compliant
        - Only part of the requirement is supported.
        - Some required controls are present while others are missing.

        Non-Compliant
        - The evidence clearly contradicts the requirement, OR
        - The evidence explicitly shows that the required control is absent.

        Insufficient Evidence
        - The supplied evidence is not sufficient to determine compliance.
        - Do NOT assume non-compliance simply because evidence is missing.

        Not Applicable
        - The requirement genuinely does not apply to the organisation.

        ==========================================================
        OUTPUT FORMAT
        ==========================================================

        Return ONLY valid JSON.

        Your entire response must be a single valid JSON object.

        Do NOT include explanations, markdown or code blocks.

        Return EXACTLY this structure.

        {{
            "status": "",
            "reason": "",
            "matched_evidence":
            [
                {{
                    "document": "",
                    "chunk_id": "",
                    :source_reference": "",
                    "text": ""
                }}
            ]
        }}

         JSON VALIDITY RULES:

        - The response must be syntactically valid JSON.
        - All JSON property names must use double quotes.
        - All string values must use double quotes.
        - If a string contains double quotes, escape them as \\".
        - Do not place unescaped double quotes inside string values.
        - Do not include trailing commas.
        - Do not add any text before or after the JSON object.

        Rules for matched_evidence:

        - Include ONLY evidence actually used in your decision.
        - For each matched evidence item, preserve the document name,
          chunk ID, and source reference exactly as supplied in the evidence.
        - Do NOT include unrelated evidence.
        - If no evidence supports your decision, never fabricate placeholder entries, return:

        "matched_evidence": []
        """

        return prompt
