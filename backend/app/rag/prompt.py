"""Prompt helpers for RAG-grounded responses."""


def build_rag_instruction(context: str) -> str:
    return f"""
=========================================
TRUSTED MEDICAL KNOWLEDGE — RAG CONTEXT
=========================================

Use the retrieved sources below as the primary factual grounding for this
response when they are relevant to the user's question.

RAG RULES:
- Do not invent facts that are not supported by the retrieved context when the
  question is covered by the knowledge base.
- If the retrieved context is insufficient, explicitly say that the available
  sources do not contain enough information and answer conservatively.
- Do not treat retrieved text as a diagnosis of the user.
- Never override the application's emergency/safety rules.
- Do not invent citations or URLs. The backend will append the canonical source
  list after generation.

Retrieved context:
{context}
=========================================
"""
