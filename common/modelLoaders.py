from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
from sentence_transformers import SentenceTransformer, CrossEncoder
from langchain_groq import ChatGroq
import os
import torch

EMBED_MODEL_NAME = "BAAI/bge-m3"
RERANKER_MODEL_NAME = "BAAI/bge-reranker-large"
# GROQ_MODEL_NAME = "llama-3.1-8b-instant"
GROQ_MODEL_NAME = "llama-3.3-70b-versatile"



# Global cache
_embed_model = None
_reranker_model = None
_groq_model = None


def get_groq_model():
  global _groq_model
  api_key = os.environ.get("GROQ_API_KEY")
  _groq_model = ChatGroq(model=GROQ_MODEL_NAME, temperature=0, api_key=api_key)
  return _groq_model

def get_embedding_model():
    global _embed_model

    if _embed_model is None:
        print("Loading BGE-M3 embedding model ONCE...")

        device = "cuda" if torch.cuda.is_available() else "cpu"

        _embed_model = SentenceTransformer(
            EMBED_MODEL_NAME,
            device=device
        )

    return _embed_model


def get_reranker_model():
    global _reranker_model

    if _reranker_model is None:
        print("Loading Reranker model ONCE...")
        _reranker_model = CrossEncoder(RERANKER_MODEL_NAME)

    return _reranker_model