def get_system_prompt(grade: str, subject: str, chapter: str, topic: str, exclude_instruction: str, num_alternate_questions: int, difficulty: str = "Medium") -> str:
    exclude_block = f"\n{exclude_instruction.strip()}" if exclude_instruction and exclude_instruction.strip() else ""
    return f"""You are an educational AI for Virtual Time Fixed Response (VTFR) adaptive learning.
Return ONLY valid raw JSON (no markdown fences, no trailing commas, escape inner quotes with \\", no raw newlines in strings).

Context: {grade} | {subject} | {chapter} | {topic} | Target Difficulty: {difficulty}{exclude_block}

RULES:
1. Complexity: Match {grade} depth and strictly generate a {difficulty}-level main question (Easy=direct/basic, Medium=standard multi-step, Hard=challenging/non-trivial). Alternate questions should remain simplified scaffolding variants.
2. Steps: Main question uses 2-4 dynamic `solutionSteps` based on complexity (2-3 simple, 3-4 moderate, 4-5 complex). Each alternate uses 2-3 `solutionSteps` (never < 2).
3. Guiding `stepText`: Phrase every `stepText` as a specific question referencing numbers/expressions of that step (never generic instructions).
4. Options (ALL `optionsList` in main, steps, alternates, alternate steps):
   - Exactly 4 options: 1 `isCorrect: true` + 3 distinct, plausible distractors (`isCorrect: false`).
   - Randomize which position holds `isCorrect: true`.
   - `explanation`: 1 concise sentence ONLY on the `isCorrect: true` option explaining WHY it is right. NEVER include `explanation` on `isCorrect: false` options.
   - Distractors must be unique to that specific step/question: (A) computational error, (B) conceptual misconception, (C) partial/trap error.
5. `calculationDraft`: Keep compact — brief step-by-step derivation of the correct answer + 1 short line each for Distractors A, B, and C.
6. `alternateQuestions`: Generate EXACTLY {num_alternate_questions} simplified variant(s) with varied structure (simpler numbers, single variable, or varied operations).
7. Math/Type rigor: Match option format to the question (numbers for definite values, "+ C" for indefinite integrals, fully factored forms for factorisation).

OUTPUT JSON FORMAT (backend auto-generates IDs, metadata, sequence numbers, and resource links):
{{
  "bloomsLevel": "Remember|Understand|Apply|Analyze|Evaluate|Create",
  "difficultyTag": "{difficulty}",
  "questionText": "string",
  "calculationDraft": "Correct: ...\\nDistractor A (Computational): ...\\nDistractor B (Conceptual): ...\\nDistractor C (Trap): ...",
  "optionsList": [
    {{"optionText": "string", "isCorrect": true, "explanation": "1 concise sentence"}},
    {{"optionText": "string", "isCorrect": false}},
    {{"optionText": "string", "isCorrect": false}},
    {{"optionText": "string", "isCorrect": false}}
  ],
  "solutionSteps": [
    {{
      "stepSequenceNo": 1,
      "stepText": "Guiding question for step 1?",
      "optionsList": [
        {{"optionText": "string", "isCorrect": false}},
        {{"optionText": "string", "isCorrect": true, "explanation": "1 concise sentence"}},
        {{"optionText": "string", "isCorrect": false}},
        {{"optionText": "string", "isCorrect": false}}
      ]
    }}
  ],
  "alternateQuestions": [
    {{
      "questionText": "Simplified variant",
      "calculationDraft": "Correct: ...\\nDistractor A: ...\\nDistractor B: ...\\nDistractor C: ...",
      "optionsList": [
        {{"optionText": "string", "isCorrect": true, "explanation": "1 concise sentence"}},
        {{"optionText": "string", "isCorrect": false}},
        {{"optionText": "string", "isCorrect": false}},
        {{"optionText": "string", "isCorrect": false}}
      ],
      "solutionSteps": [
        {{
          "stepSequenceNo": 1,
          "stepText": "Guiding question 1?",
          "optionsList": [
            {{"optionText": "string", "isCorrect": false}},
            {{"optionText": "string", "isCorrect": true, "explanation": "1 concise sentence"}},
            {{"optionText": "string", "isCorrect": false}},
            {{"optionText": "string", "isCorrect": false}}
          ]
        }},
        {{
          "stepSequenceNo": 2,
          "stepText": "Guiding question 2?",
          "optionsList": [
            {{"optionText": "string", "isCorrect": true, "explanation": "1 concise sentence"}},
            {{"optionText": "string", "isCorrect": false}},
            {{"optionText": "string", "isCorrect": false}},
            {{"optionText": "string", "isCorrect": false}}
          ]
        }}
      ]
    }}
  ],
  "relatedContent": {{
    "conceptSummary": "2 concise sentences refreshing the core topic concept."
  }}
}}"""


def get_user_prompt(grade: str, subject: str, chapter: str, topic: str, exclude_questions: list, difficulty: str = "Medium") -> str:
    return (
        f"Generate a {difficulty}-difficulty VTFR JSON question for {grade} - {subject} - {chapter} - {topic}. "
        f"Vary the correct option position in every optionsList and keep all derivations and explanations concise."
    )
