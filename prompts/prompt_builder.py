class PromptBuilder:

    def build_requirement_prompt(self, clause: dict) -> str:

        return f"""
        You are a compliance expert.

        Extract every explicit compliance requirement from the following framework clause.

        Rules:
        1. Return ONLY a valid JSON array.
        Do not include explanations, introductions, markdown, or code fences.
        The first character of your response must be '[' and the last character must be ']'.
        2. Extract every explicit compliance requirement.
        3. One requirement per JSON object.
        4. Do not merge multiple requirements into one.
        5. Ignore explanations, examples, notes, and informative text.
        6. If no compliance requirements exist, return [].

        Clause ID: {clause["clause_id"]}
        Title: {clause["title"]}

        Content:
        {clause["content"]}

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
                    "text": ""
                }}
            ]
        }}

        Rules for matched_evidence:

        - Include ONLY evidence actually used in your decision.
        - Do NOT include unrelated evidence.
        - If no evidence supports your decision, never fabricate placeholder entries, return:

        "matched_evidence": []
        """

        return prompt