# ⚖️ Indian Law AI

> An AI-powered legal judgement system that takes a legal query and classifies them into actionable categories backed by real Indian Acts and Supreme Court Judgements.

🚀 **Live Demo:** [huggingface.co/spaces/therealankit/Indian-Law-AI](https://huggingface.co/spaces/therealankit/Indian-Law-AI)

---

<!-- Add screenshot here -->
![Indian Law AI Screenshot](ILA.png)

---

## What it does

Ask any legal question in plain English and get an instant structured analysis:

- **Verdict** — LAWFUL / LIKELY ALLOWED / UNCERTAIN / LIKELY UNLAWFUL / UNLAWFUL
- **Confidence Score** — how confident the model is in its verdict
- **Explanation** — grounded in actual Indian law
- **Relevant Acts & Sections** — with full section text
- **Supporting Case Laws** — with relevant judgment excerpts

---

## Pipeline Architecture

```
User Query
    │
    ▼
┌─────────────────────────────────┐
│  Member 1 — Query Normalization │
│  Llama 3.3 70B via Groq API     │
│  Expands, normalizes, generates │
│  keywords & semantic expansion  │
└────────────────┬────────────────┘
                 │
                 ▼
┌─────────────────────────────────┐
│  Member 3 — Legal Retrieval     │
│  BGE-M3 embeddings              │
│  FAISS vector search            │
│  BGE-Reranker-Large reranking   │
│  Returns top Acts & Judgements  │
└────────────────┬────────────────┘
                 │
                 ▼
┌─────────────────────────────────┐
│  Member 4 — Verdict Generation  │
│  Llama 3.3 70B via Groq API     │
│  Reasons over retrieved context │
│  Returns structured JSON verdict│
└────────────────┬────────────────┘
                 │
                 ▼
         Structured Output
  {verdict, retrieved_texts}
```

---

## Project Structure

```
IndianLawAI/
├── app.py                        # Streamlit UI
├── requirements.txt              
├── Dockerfile                    
│
├── common/
│   └── modelLoaders.py           # Centralized model cache (BGE-M3, Reranker, Groq)
│
├── member1/                      # Query Normalization
│   ├── normalization.py          # Calls Groq to normalize and expand user query
│   └── prompt2.py                # Normalization prompt template
│
├── member2/                      # Data (stored in HF Dataset repo)
│   ├── acts.jsonl                # Indian Acts dataset
│   ├── judgments_new_m3.jsonl    # Supreme Court Judgements dataset
│   ├── acts_faiss_m3.faiss       # FAISS index for Acts (BGE-M3)
│   └── judg_faiss_final.faiss    # FAISS index for Judgements (BGE-M3)
│
├── member3/                      # Legal Retrieval
│   ├── LegalRAG_new.py           # FAISS search + BGE-Reranker reranking
│   └── QueryProcessor.py         
│
├── member4/                      # Verdict Generation
│   ├── reasoner.py               # Calls Groq to generate structured legal verdict
│   ├── validator.py              # Validates and parses model output
│   └── prompt.py                 # Verdict generation prompt template
│
└── pipeline/
    └── integrator.py             # Orchestrates Member 1 → 3 → 4, returns final output
```

---

## Models Used

| Model | Purpose |
|---|---|
| `meta-llama/llama-3.3-70b-versatile` via Groq | Query normalization + Verdict generation |
| `BAAI/bge-m3` | Dense vector embeddings for retrieval |
| `BAAI/bge-reranker-large` | Cross-encoder reranking of retrieved results |

---

## Data

| File | Size | Description |
|---|---|---|
| `acts.jsonl` | 40.8 MB | Indian Acts and Statutes |
| `judgments_new_m3.jsonl` | 1.07 GB | Supreme Court Judgements |
| `acts_faiss_m3.faiss` | 140.5 MB | FAISS index for Acts |
| `judg_faiss_final.faiss` | 2.07 GB | FAISS index for Judgements |

Large files are stored in a public [HF Dataset repo](https://huggingface.co/datasets/therealankit/indian-law-ai-data) and loaded into persistent storage at first startup.

---

## Verdict Classifications

| Verdict | Meaning |
|---|---|
| 🟢 LAWFUL | Clearly permitted under Indian law |
| 🔵 LIKELY ALLOWED | Probably permitted, minor caveats |
| 🟡 UNCERTAIN | Insufficient legal clarity |
| 🟠 LIKELY UNLAWFUL | Probably not permitted |
| 🔴 UNLAWFUL | Clearly prohibited under Indian law |

---

## Tech Stack

- **Frontend** — Streamlit
- **LLM** — Llama 3.3 70B via [Groq](https://groq.com)
- **Embeddings** — BGE-M3 (BAAI)
- **Reranker** — BGE-Reranker-Large (BAAI)
- **Vector Search** — FAISS
- **Deployment** — HuggingFace Spaces (Docker)

---

## Local Setup

```bash
git clone https://github.com/therealankit/Indian-Law-AI
cd Indian-Law-AI
pip install -r requirements.txt
```

Set your environment variables:
```bash
export GROQ_API_KEY=your_groq_api_key
```

Run the app:
```bash
streamlit run app.py
```

---

## Important Note
The system working in the above given URL is running on a CPU and is very slow. To boost the performance, it is recommended to use the system in a **GPU**. If your computer doesn't have one then you may use the Google Colab's free T4 GPU. This system was developed there and it gives a decent runtime. To make it work in your local computer, do download the dataset from the provided URL after cloning the repo.

---

## Disclaimer

### For any query regarding the system or permission to update the same 
    Feel free to contact me: ankitkundu2005@gmail.com

This tool is for informational purposes only and does not constitute legal advice. Please consult a qualified legal professional for advice tailored to your specific situation.
