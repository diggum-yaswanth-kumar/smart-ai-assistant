from gemini_engine import generate_response_stream
from rag_engine import search_docs


def route_query(messages, user_query):

    context = search_docs(user_query)

    # If relevant document context exists
    if context:

        rag_prompt = f"""
You are an AI assistant answering questions using a document.

Use ONLY the relevant information from the context below.

Context:
{context}

Question:
{user_query}

Instructions:
- Answer the question concisely.
- Do NOT repeat the entire document.
- Only extract the relevant information.
"""

        rag_messages = messages.copy()

        rag_messages.append({
            "role": "system",
            "content": rag_prompt
        })

        return generate_response_stream(rag_messages)

    # If no document context found, answer normally
    return generate_response_stream(messages)