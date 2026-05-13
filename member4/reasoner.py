import torch
import json
from IndianLawAI.member4.prompt import LLM_PROMPT
from IndianLawAI.common.modelLoaders import get_groq_model
import re

def generate_legal_verdict(query, statutes, cases):
    model = get_groq_model()
    prompt = LLM_PROMPT.format(
        query=query,
        statutes=statutes,
        cases=cases
    )
    response = model.invoke(prompt)
    print(response)

    try:
        clean_response = response.content.strip().removeprefix("```json").removesuffix("```").strip()

        result = json.loads(clean_response)

    except Exception:
        result = {
            "classification": "UNCERTAIN",
            "confidence": 0.0,
            "explanation": "The AI model failed to provide a verdict. Please report it in on our Github page.",
            "sections": [],
            "cases": []
        }

    return result
