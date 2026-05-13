from IndianLawAI.member1.normalization import normalize_query
from IndianLawAI.member3.LegalRAG_new import LegalRetrievalSystemNew
from IndianLawAI.member4.reasoner import generate_legal_verdict

# RETRIEVER

INPUT_JSONL_ACTS = '/content/drive/MyDrive/IndianLawAI/member2/acts.jsonl'
INPUT_JSONL_JUDG = '/content/drive/MyDrive/IndianLawAI/member2/judgments_new_m3.jsonl'
OUTPUT_FAISS_ACTS = '/content/drive/MyDrive/IndianLawAI/member2/acts_faiss_m3.faiss'
OUTPUT_FAISS_JUDG = '/content/drive/MyDrive/IndianLawAI/member2/judg_faiss_final.faiss'

retriever = LegalRetrievalSystemNew(
    acts_faiss_path = OUTPUT_FAISS_ACTS,
    judgments_faiss_path = OUTPUT_FAISS_JUDG,
    acts_jsonl_path = INPUT_JSONL_ACTS,
    judgments_jsonl_path = INPUT_JSONL_JUDG
)

def prepare_reasoner_context(member3_output, max_chars=400):

    statutes = []
    cases = []

    acts = member3_output.get("acts", [])
    judgments = member3_output.get("judgments", [])

    for act in acts:
        text = act["text"].replace("\n", " ").strip()

        statutes.append(
            f"Act: {act['name']}\n"
            f"Section: {act['section']}\n"
            f"Text: {text}"
        )

    for case in judgments:
        text = case["text"].replace("\n", " ").strip()

        cases.append(
            f"Case: {case['name']}\n"
            f"Text: {text}"
        )

    statutes_str = "\n\n---\n\n".join(statutes)
    cases_str = "\n\n---\n\n".join(cases)

    return statutes_str, cases_str


# INTEGRATOR OF ALL MODULES

def run_legal_pipeline(user_query: str):

    print("\n==============================")
    print("USER QUERY:", user_query)
    print("==============================\n")

    #  Normalize Query
    normalized = normalize_query(user_query)

    print("Normalized Query:")
    print(normalized, "\n")
    # normailizedQuery = normalized.get("normalized_query","")

    # Combine for retrieval
    retrieval_query = (
        normalized.get("normalized_query", "") + ". " +
        normalized.get("keywords","") + ". " +
        normalized.get("semantic_expansion", "") + " " +
        normalized.get("legal_principles", "") + ". " +
        normalized.get("hypothetical_snippet", "")
    )

    # print("retrieval query: ", retrieval_query)

    reranker_query = (
      normalized.get("normalized_query", "") + "." +
      normalized.get("keywords", "")
    )

    # Retrieve Acts and Judgements
    retrieval_output = retriever.retrieve(retrieval_query,reranker_query)

    #Printing top acts and judgements
    #---------------------------------------
    print("Top Acts Retrieved:")
    for act in retrieval_output["acts"][:5]:
        print(f"- {act['name']} Sec {act['section']} (score={act['retrieval_score']:.4f})")

    print("\n Top Judgments Retrieved:")
    for case in retrieval_output["judgments"][:5]:
        print(f"- {case['name']} (score={case['retrieval_score']:.4f})")

    # Formater for Reasoner
    statutes, cases = prepare_reasoner_context(retrieval_output)

    # print("statutes that are passed to llm: ", statutes)
    # print("cases that are passed to llm: ", cases)

    # Reasoning

    retrieved_texts = {}

    for act in retrieval_output["acts"]:
        label = f"{act['name']} Section {act['section']}"
        retrieved_texts[label] = act["text"]

    for case in retrieval_output["judgments"]:
        label = case["name"]
        retrieved_texts[label] = case["text"]

    result = generate_legal_verdict(
        query=user_query,
        statutes=statutes,
        cases=cases
    )

    print("\n FINAL VERDICT:")

    return {
      "verdict": result,
      "retrieved_texts": retrieved_texts
    }