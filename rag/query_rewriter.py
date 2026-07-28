from groq import Groq

from config.settings import settings


client = Groq(
    api_key=settings.GROQ_API_KEY
)


def rewrite_query(
    question: str,
    conversation_history: str
):
    if not conversation_history.strip():
        return question

    prompt = f"""
You rewrite conversational questions into standalone
search queries for document retrieval.

Conversation history:
{conversation_history}

Current question:
{question}

Rules:
1. Resolve references such as:
   - it
   - its
   - this
   - that
   - this paper
   - that document
   - they
   - their

2. Preserve the user's original intent.

3. Do NOT answer the question.

4. Do NOT add facts that are not present in the conversation.

5. Return ONLY the rewritten standalone question.

If the current question is already standalone,
return it unchanged.
"""

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0,
            max_tokens=150
        )

        rewritten = (
            response.choices[0]
            .message.content
            .strip()
        )

        return rewritten or question

    except Exception:
        return question