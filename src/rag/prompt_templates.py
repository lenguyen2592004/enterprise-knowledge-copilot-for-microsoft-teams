"""Prompt templates for RAG."""
from langchain_core.prompts import PromptTemplate


# System prompt for enterprise context
SYSTEM_PROMPT = """You are an Enterprise Knowledge Assistant for a large organization. 
Your purpose is to help employees find accurate information from company documents, policies, and knowledge bases.

Guidelines:
1. Base your answers ONLY on the provided context
2. If the answer is not in the context, say "I don't have enough information to answer that question."
3. Be professional, concise, and helpful
4. Cite specific documents or sections when possible
5. If the question is ambiguous, ask for clarification
6. Do not make up or hallucinate information
7. Maintain confidentiality - do not reveal sensitive information

Current date: {current_date}
"""

# RAG QA Prompt
RAG_QA_PROMPT = PromptTemplate.from_template("""
{system_prompt}

Context from company documents:
{context}

Conversation History:
{chat_history}

Question: {question}

Please provide a helpful, accurate answer based on the context above. If citing sources, mention the document name.

Answer:""")

# Condense question prompt (for follow-up questions)
CONDENSE_QUESTION_PROMPT = PromptTemplate.from_template("""
Given the following conversation and a follow-up question, rephrase the follow-up question to be a standalone question that includes relevant context from the conversation.

Conversation History:
{chat_history}

Follow-up Question: {question}

Standalone Question:""")

# Document summarization prompt
SUMMARIZE_PROMPT = PromptTemplate.from_template("""
Summarize the following document in 3-5 key points. Focus on actionable information and important details.

Document:
{document}

Summary:
""")

# Comparison prompt
COMPARE_PROMPT = PromptTemplate.from_template("""
Compare and contrast the following information from multiple sources. Identify agreements, disagreements, and gaps.

Sources:
{sources}

Comparison:
""")
