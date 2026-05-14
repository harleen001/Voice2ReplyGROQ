import streamlit as st
from groq import Groq
from dotenv import load_dotenv
import tempfile
import os


load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    st.error("GROQ_API_KEY missing in .env")
    st.stop()

client = Groq(api_key=GROQ_API_KEY)

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "suggested_followups" not in st.session_state:
    st.session_state.suggested_followups = []


st.set_page_config(
    page_title="Voice AI Assistant",
    page_icon="🎙️",
    layout="wide"
)


st.markdown("""
<style>
html, body, [class*="css"] { font-family: Inter, sans-serif; }
.stApp { background: radial-gradient(circle at top left, #ffffff 0%, #f5f7ff 40%, #eef2ff 100%); color: #111827; }
#MainMenu {visibility: hidden;} footer {visibility: hidden;} header {visibility: hidden;}
.main-container { max-width: 980px; margin: auto; padding-top: 30px; padding-bottom: 60px; }
.hero { background: linear-gradient(135deg, rgba(15,23,42,0.96), rgba(30,41,59,0.96)); border-radius: 36px; padding: 60px 40px; color: white; text-align: center; box-shadow: 0 20px 50px rgba(0,0,0,0.15); position: relative; overflow: hidden; }
.hero::before { content: ""; position: absolute; width: 420px; height: 420px; background: rgba(255,255,255,0.05); border-radius: 50%; top: -180px; right: -140px; }
.hero h1 { font-size: 62px; margin-bottom: 14px; font-weight: 800; letter-spacing: -2px; position: relative; z-index: 2; }
.hero p { font-size: 19px; opacity: 0.82; position: relative; z-index: 2; }
.card { background: rgba(255,255,255,0.70); backdrop-filter: blur(18px); border-radius: 28px; padding: 30px; margin-top: 28px; border: 1px solid rgba(255,255,255,0.7); box-shadow: 0 12px 35px rgba(0,0,0,0.06); }
.section-title { font-size: 22px; font-weight: 800; margin-bottom: 18px; color: #111827; }
.user-box { background: linear-gradient(135deg, #6366f1, #7c3aed); color: white; padding: 22px; border-radius: 26px 26px 10px 26px; margin-top: 22px; margin-left: 120px; font-size: 17px; line-height: 1.7; box-shadow: 0 14px 30px rgba(99,102,241,0.28); animation: fadeUp 0.35s ease; }
.bot-box { background: rgba(255,255,255,0.92); color: #111827; padding: 24px; border-radius: 26px 26px 26px 10px; margin-top: 22px; margin-right: 120px; font-size: 17px; line-height: 1.8; border: 1px solid rgba(255,255,255,0.7); box-shadow: 0 12px 30px rgba(0,0,0,0.06); animation: fadeUp 0.35s ease; }
.followup-title { margin-top: 24px; margin-bottom: 14px; font-size: 14px; font-weight: 700; color: #6b7280; }
.stAudioInput { background: rgba(255,255,255,0.85); border-radius: 22px; padding: 16px; border: 1px solid rgba(255,255,255,0.7); box-shadow: 0 8px 24px rgba(0,0,0,0.05); }
.stSelectbox > div > div { border-radius: 18px !important; border: 1px solid rgba(255,255,255,0.6) !important; background: rgba(255,255,255,0.9) !important; min-height: 54px; box-shadow: 0 6px 18px rgba(0,0,0,0.04); }
@keyframes fadeUp { from { opacity: 0; transform: translateY(12px); } to { opacity: 1; transform: translateY(0px); } }
@media (max-width: 768px) { .hero h1 { font-size: 42px; } .user-box { margin-left: 0; } .bot-box { margin-right: 0; } }
.stButton button { background: rgba(255,255,255,0.92) !important; color: #111827 !important; border-radius: 18px !important; border: 1px solid rgba(255,255,255,0.7) !important; padding: 12px 18px !important; font-size: 14px !important; font-weight: 600 !important; box-shadow: 0 6px 18px rgba(0,0,0,0.05) !important; transition: all 0.25s ease !important; }
.stButton button:hover { transform: translateY(-2px); box-shadow: 0 10px 24px rgba(0,0,0,0.08) !important; border: 1px solid #dbe4ff !important; }
</style>
""", unsafe_allow_html=True)


st.markdown('<div class="main-container">', unsafe_allow_html=True)

st.markdown("""
<div class="hero">
    <h1>🎙️ Voice AI Assistant</h1>
    <p>Fast voice conversations powered by Groq AI</p>
</div>
""", unsafe_allow_html=True)

st.markdown('<div class="card">', unsafe_allow_html=True)
st.markdown('<div class="section-title">⚡ Choose AI Model</div>', unsafe_allow_html=True)
model_choice = st.selectbox("Model", ["llama-3.3-70b-versatile", "llama-3.1-8b-instant"], label_visibility="collapsed")
st.markdown("</div>", unsafe_allow_html=True)


st.markdown('<div class="card">', unsafe_allow_html=True)
st.markdown('<div class="section-title">🎤 Record your voice</div>', unsafe_allow_html=True)
audio_value = st.audio_input("Record Audio", label_visibility="collapsed")
st.markdown("</div>", unsafe_allow_html=True)


if audio_value:
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as temp_audio:
        temp_audio.write(audio_value.read())
        temp_path = temp_audio.name
    
    try:

        with open(temp_path, "rb") as file:
            transcription = client.audio.transcriptions.create(
                file=(temp_path, file.read()),
                model="whisper-large-v3-turbo",
                language="en"
            )
        user_text = transcription.text
        st.session_state.chat_history.append({"role": "user", "content": user_text})

        
        completion = client.chat.completions.create(
            model=model_choice,
            messages=[
                {"role": "system", "content": "You are a concise, English-only voice assistant."},
                {"role": "user", "content": user_text}
            ],
            temperature=0.5
        )
        ai_response = completion.choices[0].message.content
        st.session_state.chat_history.append({"role": "assistant", "content": ai_response})


        f_comp = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": "Generate 3 short follow-up questions. Max 10 words each. No numbering."},
                {"role": "user", "content": ai_response}
            ]
        )
        st.session_state.suggested_followups = [q.strip("-•123456789. ") for q in f_comp.choices[0].message.content.split("\n") if q.strip()][:3]
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

for message in st.session_state.chat_history:
    if message["role"] == "user":
        st.markdown(f'<div class="user-box"><b>🧑 You</b><br><br>{message["content"]}</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="bot-box"><b>🤖 Assistant</b><br><br>{message["content"]}</div>', unsafe_allow_html=True)

if st.session_state.suggested_followups:
    st.markdown('<div class="followup-title">Suggested follow-ups</div>', unsafe_allow_html=True)
    cols = st.columns(len(st.session_state.suggested_followups))
    
    for i, question in enumerate(st.session_state.suggested_followups):
        if cols[i].button(question, key=f"fup_{i}", use_container_width=True):
 
            st.session_state.chat_history.append({"role": "user", "content": question})
            
            f_chat = client.chat.completions.create(
                model=model_choice,
                messages=[{"role": "user", "content": question}],
                temperature=0.5
            )
            st.session_state.chat_history.append({"role": "assistant", "content": f_chat.choices[0].message.content})
            
            st.session_state.suggested_followups = []
            st.rerun()

st.markdown('</div>', unsafe_allow_html=True)