# RealityCheck AI

> Don't just trust an answer. Check the reasoning.

RealityCheck AI is an evidence-first claim analysis system that evaluates factual claims against supplied evidence, independently verifies numerical assertions, detects contradictions, and explains what the evidence actually supports.

## What it does

RealityCheck AI can analyze a single claim or an uploaded PDF document.

### Single claim analysis

Users provide:

- A claim
- Supporting evidence

The system then:

1. Extracts important numerical facts.
2. Validates numerical claims independently with Python.
3. Analyzes evidence boundaries using a local LLM.
4. Identifies unsupported claims.
5. Checks whether causal conclusions are established.
6. Produces a final verdict.

### PDF document analysis

Users can upload a PDF and RealityCheck AI will:

1. Extract text from the document.
2. Automatically identify important factual claims.
3. Analyze the extracted claims.
4. Generate a claim-by-claim report.
5. Produce a document-level summary.

## Example

Claim:

> Students who use AI score 40% higher in exams.

Evidence:

> The AI group scored 78 on average, while the non-AI group scored 65.

RealityCheck independently calculates:

```text
(78 - 65) / 65 × 100 = 20%
