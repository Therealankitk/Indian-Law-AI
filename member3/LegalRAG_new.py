import json
import faiss
import numpy as np
from IndianLawAI.common.modelLoaders import get_embedding_model, get_reranker_model
import os

class LegalRetrievalSystemNew:

    def __init__(self,
                 acts_faiss_path, acts_jsonl_path,
                 judgments_faiss_path, judgments_jsonl_path):

        print(f"Initializing retrieval system")

        self.model = get_embedding_model()
        self.reranker = get_reranker_model()   

        print("Loading FAISS indices...")
        self.acts_index = faiss.read_index(acts_faiss_path)
        self.judgments_index = faiss.read_index(judgments_faiss_path)

        print("Loading JSONL data...")
        self.acts_map = self._load_jsonl_data(acts_jsonl_path)
        self.judgments_map = self._load_jsonl_data(judgments_jsonl_path)

        # build case → chunks mapping
        self.case_to_chunks = {}

        for item in self.judgments_map.values():
            case = item.get("name")
            if case:
                self.case_to_chunks.setdefault(case, []).append(item)

        # sort chunks by section (VERY IMPORTANT)
        for case in self.case_to_chunks:
            self.case_to_chunks[case] = sorted(
                self.case_to_chunks[case],
                key=lambda x: x.get("section", 0)
            )

        print("System ready.\n")

    def _load_jsonl_data(self, file_path):

        data_map = {}

        if not os.path.exists(file_path):
            print(f"Warning: {file_path} not found.")
            return data_map

        with open(file_path, "r", encoding="utf-8") as f:
            for line in f:
                try:
                    record = json.loads(line)
                    cid = int(record["chunk_id"])
                    data_map[cid] = record
                except:
                    continue

        return data_map


    def retrieve(self, query_text, rerank_query,n_acts=5, m_judgments=5):

        query_text = f"Represent this legal query for retrieving relevant Indian statutes and judgments: {query_text}"

        query_vector = self.model.encode(
            [query_text],
            normalize_embeddings=True
        )

        

        query_vector = np.array(query_vector).astype("float32").reshape(1, -1)

        initial_k = 20

        D_acts, I_acts = self.acts_index.search(query_vector, k=initial_k)
        D_judgments, I_judgments = self.judgments_index.search(query_vector, k=initial_k)

        acts_results = self._fetch_from_map(I_acts[0], D_acts[0], self.acts_map, "Act")
        judgment_results = self._fetch_from_map(I_judgments[0], D_judgments[0], self.judgments_map, "Judgment")

        acts_results = self._rerank(rerank_query, acts_results, top_k=n_acts)
        judgment_results = self._rerank(rerank_query, judgment_results, top_k=m_judgments)

        
      
        return {
            "query": query_text,
            "acts": acts_results,
            "judgments": judgment_results
        }


    def _rerank(self, query, candidates, top_k=3):

        if len(candidates) == 0:
            return []
        
        

        # prepare (query, document) pairs
        pairs = [(query, c["text"]) for c in candidates]

        scores = self.reranker.predict(pairs)

        for c, s in zip(candidates, scores):
            c["rerank_score"] = float(s)

        # sort by reranker score
        candidates = sorted(candidates, key=lambda x: x["rerank_score"], reverse=True)

        
        
        return candidates[:top_k]


    def _fetch_from_map(self, indices, scores, data_map, source_type):

      results = []
      seen_cases = set()

      for idx, score in zip(indices, scores):

          if idx == -1 or idx not in data_map:
              continue

          item = data_map[idx]

          if source_type == "Judgment":

              case_name = item.get("name")

              if case_name is None or case_name in seen_cases:
                  continue

              seen_cases.add(case_name)

              case_chunks = self.case_to_chunks.get(case_name, [])
              if not case_chunks:
                  continue

              # last 2 chunks (safe choice)
              last_chunks = case_chunks[-2:] if len(case_chunks) >= 2 else case_chunks

              combined_text = (
                  item["text"] +
                  "\n\n[FINAL JUDGMENT]\n\n" +
                  " ".join([c["text"] for c in last_chunks])
              )

              result_item = {
                  "name": case_name,
                  "text": combined_text,
                  "retrieval_score": float(score),
                  "source_type": source_type
              }

              results.append(result_item)

          else:
              # acts same as before
              item_copy = item.copy()
              item_copy["retrieval_score"] = float(score)
              item_copy["source_type"] = source_type
              results.append(item_copy)

      return results