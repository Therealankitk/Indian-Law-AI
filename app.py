import sys
sys.path.append('/content/drive/MyDrive')
import streamlit as st
import time
import html

st.set_page_config(
    page_title="Indian Law AI",
    page_icon="⚖️",
    layout="wide"
)

st.markdown("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Mea+Culpa&family=Passions+Conflict&family=Pirata+One&family=Tangerine:wght@400;700&display=swap');
        
        .block-container {
            padding-top: 2rem;
        }
        
        .stApp {
            background-color: #0a0a0a;
        }
        
        header[data-testid="stHeader"] {
            background-color: #0a0a0a;
        }
        
        h1 {
            font-family: 'Pirata One', serif;
        }
        p, span {
            font-family: 'Pirata One', serif;
        }
        
        div[data-testid="stExpander"] {
            background-color: #1a1a1a;
            border: 1px solid #b8860b;
            border-radius: 8px;
            margin-bottom: 0.5rem;
        }

        div[data-testid="stExpander"] summary {
            color: #ffd700;
            font-family: serif;
            font-size: 1rem;
        }

        div[data-testid="stExpander"] summary:hover {
            color: #ffc200;
        }

        div[data-testid="stExpander"] div[data-testid="stExpanderDetails"] {
            color: #cccccc;
            font-family: serif !important; 
            font-size: 1rem;
            line-height: 1.8;
            border-top: 1px solid #b8860b;
            padding-top: 0.8rem;
        }
        
    </style>
    
    <h1 style='text-align: center;'>Indian Law A I</h1>
    <p style='text-align: center; color: gray; font-size: 1.1rem;'>
        Ask any legal question and get an instant analysis based on Indian Acts and Supreme Court Judgements
    </p>
    <hr>
""", unsafe_allow_html=True)

if "models_loaded" not in st.session_state:
    with st.spinner("Loading models, please wait (this may take a few minutes)..."):
        from IndianLawAI.pipeline.integrator import run_legal_pipeline
        from IndianLawAI.common.modelLoaders import get_groq_model
        get_groq_model()
        st.session_state.pipeline = run_legal_pipeline
    st.session_state.models_loaded = True
    st.rerun()
    

if st.session_state.get("models_loaded", False):
  col1, col2, col3 = st.columns([1,3,1])


  with col2:
      st.markdown("<p style='color: white;font-size:1.4rem'>Enter your legal query</p>", unsafe_allow_html=True)
      input_col, button_col = st.columns([8, 1])
      
      with input_col:
          user_query = st.text_input(
              label="",
              placeholder="e.g. Can a police officer arrest without a warrant?",
              label_visibility="collapsed"
          )
      with button_col:
          analyze_button = st.button("⚖️", use_container_width=True)
          
      if analyze_button or user_query:
          if not user_query.strip():
              st.warning("Please enter a legal query!")
          else:
              with st.spinner("Analyzing your query..."):
                  run_legal_pipeline = st.session_state.pipeline
                  result = run_legal_pipeline(user_query)
                  
              verdict = result["verdict"]
              classification = verdict["classification"]
              confidence = int(verdict["confidence"]*100)
              
              color_map = {
                  "ALLOWED": "#00C853",
                  "LIKELY_ALLOWED": "#2979FF",
                  "UNCERTAIN": "#FFD600",
                  "LIKELY_UNLAWFUL": "#FF6D00",
                  "UNLAWFUL": "#D50000"
              }
              
              color = color_map.get(classification, "#ffffff")
              
              st.markdown("<hr>", unsafe_allow_html=True)
              
              st.markdown(f"""
                  <div style='text-align: center; margin-top: 1rem;'>
                      <h1 style='color: {color}; font-family: Cinzel, serif; font-size: 3rem;'>
                          {classification}
                      </h1>
                      <p style='color: gray;'>Confidence: {confidence}%</p>
                  </div>
              """, unsafe_allow_html=True)

              st.markdown("<hr>", unsafe_allow_html=True)
              
              st.markdown(f"""
                  <div style='text-align: center; margin: 1rem 4rem;'>
                      <h4 style='color: white; font-size: 2rem'>Explanation</h4>
                      <p style='color: #cccccc; font-family: serif; font-size: 1.1rem; line-height: 1.8;'>
                          {verdict["explanation"]}
                      </p>
                  </div>
              """, unsafe_allow_html=True)

              st.markdown("<hr>", unsafe_allow_html=True)
              
              # Legal References
              st.markdown("<h4 style='text-align: center; color: white; font-size: 2rem;'>Legal References</h4>", unsafe_allow_html=True)

              acts_col, cases_col = st.columns(2)

              with acts_col:
                  st.markdown("<h5 style='color: white; font-family: Cinzel, serif;'>📜 Acts & Sections</h5>", unsafe_allow_html=True)
                  if not verdict["sections"]:
                    st.markdown("<p style='color: #555; font-size:0.9rem;font-family: Georgia;'>No relevant acts found.</p>", unsafe_allow_html=True)
                  else:
                    for section in verdict["sections"]:
                        for key, text in result["retrieved_texts"].items():
                            if section in key or key in section:
                                with st.expander(section):
                                    st.markdown(f"<p style='font-family: Georgia, serif; font-size: 0.95rem; line-height: 1.8; color: #cccccc;'>{html.escape(text).replace('\n', '<br>')}</p>", unsafe_allow_html=True)
                                break

              with cases_col:
                  st.markdown("<h5 style='color: white;'>⚖️ Case Laws</h5>", unsafe_allow_html=True)
                  if not verdict["cases"]:
                    st.markdown("<p style='color: #555; font-size:0.9rem;font-family: Georgia;'>No relevant cases found.</p>", unsafe_allow_html=True)
                  else:
                    for case in verdict["cases"]:
                        for key, text in result["retrieved_texts"].items():
                            if case in key or key in case:
                                with st.expander(case):
                                    st.markdown(f"<p style='font-family: Georgia, serif; font-size: 0.95rem; line-height: 1.8; color: #cccccc;'>{html.escape(text).replace('\n', '<br>')}</p>", unsafe_allow_html=True)
                                break
              
              st.markdown("<br>", unsafe_allow_html=True)

              st.markdown("""
                  <div style='text-align: center; padding: 1rem; border-top: 1px solid #333;bottom: 0;'>
                      <p style='color: #555; font-size: 0.85rem; font-family: Georgia, serif;'>
                          ⚠️ This tool is for informational purposes only and does not constitute legal advice. 
                          Please consult a qualified legal professional for advice tailored to your situation.
                      </p>
                  </div>
              """, unsafe_allow_html=True)
    


# I am building Indian Law AI - a legal RAG pipeline. Pipeline: Module 1 normalizes query via Groq API (Llama 3.3 70B) → Module 3 uses BGE-M3 + FAISS + BGE-Reranker to retrieve top 4 acts/judgements from acts.jsonl (40.8MB), judgments.jsonl (1.07GB), acts_faiss_m3.faiss (140.5MB), judg_faiss_final.faiss (2.07GB) → Module 4 classifies via Groq into LAWFUL/LIKELY_ALLOWED/UNCERTAIN/LIKELY_UNLAWFUL/UNLAWFUL. Integrator returns {verdict: {classification, confidence, explanation, sections, cases}, retrieved_texts: {name: text}}. Groq replaced Qwen. Files on Google Drive, runs on Colab. Phase 1 done: Streamlit UI built locally with dummy data - dark theme, Pirata One font, st.form input, color coded banner, gold expanders with html.escape+newline fix, partial match logic for sections/cases, disclaimer. Phase 2 next: FastAPI + ngrok on Colab. Phase 3 final: HF Spaces + HF Dataset repo for large files + ZeroGPU for BGE models.