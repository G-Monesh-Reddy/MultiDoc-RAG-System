import json
from urllib import response
from google import genai
from typing import AsyncGenerator
from config import GOOGLE_API_KEY
from vector_store import vector_store


class RAGEngine:
    def __init__(self):
        # Gemini model
        self.client = genai.Client(api_key=GOOGLE_API_KEY)
        self.model = "gemini-2.5-flash"

    # 🔥 Query Rewrite with safe fallback
    def rewrite_query(self, query: str, history: list[dict]) -> str:
        if not history:
            return query

        history_text = "\n".join(
            [f"{msg['role']}: {msg['content']}" for msg in history[-3:]]
        )

        prompt = f"""Given the conversation history and a new user query, rewrite the query into a standalone query.
If already standalone, return as is.

History:
{history_text}

User Query: {query}

Standalone Query:"""

        try:
            response = self.client.models.generate_content(
            model=self.model,
            contents=prompt
            )


            rewritten = response.text.strip()
            return rewritten if rewritten else query

        except Exception as e:
            print(f"Query rewrite error: {e}")
            return query  # 🔥 fallback (avoid quota crash)

    # 🔥 Main streaming response
    async def generate_streaming_response(
        self, query: str, history: list[dict]
    ) -> AsyncGenerator[str, None]:

        try:
            # 1. Rewrite query
            standalone_query = self.rewrite_query(query, history)

            # 2. Retrieve chunks
            chunks = vector_store.hybrid_search(standalone_query, top_k=5)

            if not chunks:
                yield "data: " + json.dumps({
                    "token": "Please upload a document first or no relevant information found."
                }) + "\n\n"
                yield "data: [DONE]\n\n"
                return

            # 3. Prepare context
            context_parts = []
            sources = []

            for chunk in chunks:
                source = chunk["metadata"].get("source", "Unknown")
                page = chunk["metadata"].get("page", "?")

                context_parts.append(
                    f"[Source: {source}, Page: {page}]\n{chunk['text']}"
                )

                src_info = {"source": source, "page": page}
                if src_info not in sources:
                    sources.append(src_info)

            context = "\n\n".join(context_parts)

            # 4. Prompt
            prompt = f"""You are a precise AI assistant.

Answer ONLY using the provided context.
If answer not found, say: "I cannot find the answer in the documents."

Context:
{context}

Question:
{query}

Answer:"""

            # 5. Generate streaming response
            response = self.client.models.generate_content_stream(
                model=self.model,
                contents=prompt
            )

            for chunk in response:
                if chunk.text:
                    yield "data: " + json.dumps({"token": chunk.text}) + "\n\n"

            # 6. Send sources
            yield "data: " + json.dumps({"sources": sources}) + "\n\n"
            yield "data: [DONE]\n\n"

        except Exception as e:
            error_msg = str(e)
            print(f"[ERROR] RAG Engine: {error_msg}")

            # 🔥 Quota handling
            if "quota" in error_msg.lower() or "429" in error_msg:
                message = "⚠️ Quota exceeded. Please try again after some time."
            else:
                message = "⚠️ Something went wrong. Please try again."

            yield "data: " + json.dumps({"token": message}) + "\n\n"
            yield "data: [DONE]\n\n"


# Global instance
rag_engine = RAGEngine()