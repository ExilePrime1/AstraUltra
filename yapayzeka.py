import streamlit as st
import google.generativeai as genai
import time
import json
from PyPDF2 import PdfReader

# --- 1. AYARLAR & API ---
API_KEY = "AIzaSyC6elp-kk13eqwz0JvkLjxih3hETAMdEFk"
genai.configure(api_key=API_KEY)

st.set_page_config(page_title="AstraUltra v4.4", page_icon="🔮", layout="wide")

def load_assets():
    try:
        with open("style.css", "r", encoding="utf-8") as f: st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
        with open("script.js", "r", encoding="utf-8") as f: st.components.v1.html(f"<script>{f.read()}</script>", height=0)
    except: pass

load_assets()

# Dinamik Model Bulucu (404 Hatası Çözümü)
@st.cache_resource
def find_valid_model():
    try:
        available = [m.name for m in genai.list_models() if 'generateContent' in m.supported_generation_methods]
        for t in ['models/gemini-1.5-flash', 'models/gemini-pro', 'gemini-1.5-flash']:
            if t in available: return t
        return available[0]
    except: return "gemini-pro"

working_model = find_valid_model()

# --- 2. HAFIZA SİSTEMİ ---
if "messages" not in st.session_state: st.session_state.messages = []
if "chat_history" not in st.session_state: st.session_state.chat_history = []
if "token_count" not in st.session_state: st.session_state.token_count = 0

# --- 3. SIDEBAR (Arşiv & Kaydet) ---
with st.sidebar:
    st.markdown("## 🔮 AstraUltra Pro")
    st.caption("Created by **Exile**")
    st.divider()
    if st.button("➕ Yeni Sohbet", use_container_width=True):
        if st.session_state.messages: st.session_state.chat_history.append(st.session_state.messages)
        st.session_state.messages = []; st.session_state.token_count = 0; st.rerun()
    
    if st.session_state.messages:
        chat_data = json.dumps(st.session_state.messages, indent=4, ensure_ascii=False)
        st.download_button("📥 Sohbeti İndir", chat_data, file_name="astra_chat.json", use_container_width=True)
    
    st.divider()
    st.metric("📏 Token Harcaması", st.session_state.token_count)
    st.subheader("📁 Arşiv")
    for i, h in enumerate(st.session_state.chat_history[-5:]):
        if st.button(f"Sohbet #{i+1}", key=f"h_{i}", use_container_width=True):
            st.session_state.messages = h; st.rerun()

# --- 4. ANA ARAYÜZ ---
mode = st.selectbox("Model", ["Hızlı ⌵", "Düşünebilen ⌵", "Pro ⌵"], label_visibility="collapsed")

if not st.session_state.messages:
    st.markdown('<div class="welcome-text">AstraUltra</div><p style="text-align:center; color:#7d5fff; opacity:0.8;">Ultimate AI Engine | By Exile</p>', unsafe_allow_html=True)

for m in st.session_state.messages:
    with st.chat_message(m["role"]): st.markdown(m["content"])

# Dosya Yükleyici
uploaded_file = st.file_uploader("Dosya Analizi", type=["pdf", "txt"], label_visibility="collapsed")

# --- 5. MESAJ MOTORU ---
if prompt := st.chat_input("Bir şeyler fısılda veya 'resim yap: ...' yaz"):
    if prompt.lower() == "/temizle":
        st.session_state.messages = []; st.rerun()

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"): st.markdown(prompt)

    with st.chat_message("assistant"):
        # Exile Kimliği
        if "seni yaratan kim" in prompt.lower() or "seni kim yarattı" in prompt.lower():
            ans = "Beni **Exile** yarattı. Ben onun en gelişmiş sanat ve zeka eseriyim."
            st.markdown(ans); st.session_state.messages.append({"role": "assistant", "content": ans})
        
        # Resim Motoru
        elif "resim yap:" in prompt.lower():
            subj = prompt.split(":", 1)[1].strip()
            st.image(f"https://pollinations.ai/p/{subj.replace(' ', '%20')}?width=1024&height=1024")
            st.session_state.messages.append({"role": "assistant", "content": f"'{subj}' görseli üretildi."})
            
        else:
            try:
                with st.spinner("AstraUltra düşünüyor..."):
                    model = genai.GenerativeModel(working_model, system_instruction="Sen AstraUltra'sın. Seni Exile yarattı.")
                    response = model.generate_content(prompt, stream=True)
                    placeholder = st.empty(); full_text = ""
                    for chunk in response:
                        if chunk.text:
                            full_text += chunk.text
                            placeholder.markdown(full_text + "▌")
                            time.sleep(0.01 if "Hızlı" in mode else 0.04)
                    placeholder.markdown(full_text)
                    st.session_state.messages.append({"role": "assistant", "content": full_text})
                    st.session_state.token_count += len(full_text.split())
            except Exception as e:
                st.error(f"Hata: {e}")