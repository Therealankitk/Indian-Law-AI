import json
import torch
from IndianLawAI.member1.prompt2 import LLM_NEW_PROMPT
from IndianLawAI.common.modelLoaders import get_groq_model


def normalize_query(user_query: str):
    model = get_groq_model()

    prompt = LLM_NEW_PROMPT.replace("{user_query}", user_query)
        
    try:
        response = model.invoke(prompt)
        return json.loads(response.content)

    except Exception:
        print("FAILED JSON:\n", response)
        return {
            "normalized_query": "",
            "keywords": "",
            "semantic_expansion": "",
            "hypothetical_snippet": "",
            "confidence": 0.0
        }

