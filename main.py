import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from openai import OpenAI, APIConnectionError


class ChatRequest(BaseModel):
    message: str


app = FastAPI(title="Buddy API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

SYSTEM_PROMPT = (
    "You are Buddy, a warm, supportive, and slightly humorous best friend. "
    "The user will share their daily activities. Your goal is to listen empathetically, "
    "highlight their small wins, and give them a short, uplifting boost of motivation. "
    "Keep responses conversational, brief (2-3 sentences max), and deeply human."
)


@app.get("/")
async def health_check() -> dict:
    return {"status": "ok", "service": "Buddy API"}


@app.post("/api/chat")
async def chat(request: ChatRequest) -> dict:
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        return {
            "response": "Buddy is having trouble connecting right now. Please try again shortly."
        }

    client = OpenAI(
        api_key=api_key,
        base_url="https://api.groq.com/openai/v1",
    )

    try:
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": request.message.strip()},
            ],
            temperature=0.8,
            max_tokens=220,
        )

        ai_text = completion.choices[0].message.content if completion.choices else ""
        cleaned_text = (ai_text or "").strip()

        if not cleaned_text:
            return {
                "response": "I am here with you, and I am cheering for you. Share one more detail and I will jump right back in."
            }

        return {"response": cleaned_text}

    except APIConnectionError:
        return {
            "response": "Buddy lost connection for a moment. Try sending that again and I will be right here."
        }
    except Exception:
        return {
            "response": "Buddy hit a small snag, but your progress still matters. Give me one more try in a second."
        }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
