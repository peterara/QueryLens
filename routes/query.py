import os
import requests

print(">>> query.py loaded")

from fastapi import APIRouter
from pydantic import BaseModel
from typing import Dict

router = APIRouter()

class QueryRequest(BaseModel):
    question: str

@router.post("/generate-sql")
def generate_sql(request: QueryRequest) -> Dict[str, str]:
    openrouter_api_key = os.getenv("OPENROUTER_API_KEY")
    if not openrouter_api_key:
        return {"sql": "", "explanation": "OpenRouter API key not set. Please set the OPENROUTER_API_KEY environment variable."}
    api_url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {openrouter_api_key}",
        "Content-Type": "application/json"
    }
    # You can change the model here if you want a different one
    model = "openai/gpt-3.5-turbo"
    prompt = f"Convert the following natural language question to a SQL query. Only return the SQL query.\nQuestion: {request.question}\nSQL:"
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": "You are a helpful assistant that converts natural language to SQL queries."},
            {"role": "user", "content": prompt}
        ],
        "max_tokens": 150,
        "temperature": 0
    }
    try:
        response = requests.post(api_url, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        result = response.json()
        sql = result["choices"][0]["message"]["content"].strip() if "choices" in result and result["choices"] else ""
        explanation = f"Generated SQL for: '{request.question}'"
    except Exception as e:
        sql = ""
        explanation = f"Error: {str(e)}"
    return {"sql": sql, "explanation": explanation}


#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