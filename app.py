import streamlit as st
from google import genai
from github import Github

# પેજ સેટિંગ
st.set_page_config(page_title="My All-Rounder AI", page_icon="🤖", layout="centered")
st.title("🤖 My Self-Evolving AI")

# API Keys (Streamlit Secrets માંથી સુરક્ષિત રીતે આવશે)
GEMINI_API_KEY = st.secrets["GEMINI_API_KEY"]
GITHUB_TOKEN = st.secrets.get("GITHUB_TOKEN", "")
REPO_NAME = st.secrets.get("REPO_NAME", "") # દા.ત. username/My-AllRounder-AI

client = genai.Client(api_key=GEMINI_API_KEY)
MODEL = "gemini-2.5-flash"

# બે અલગ ચેટ માટે Tabs
tab1, tab2 = st.tabs(["💬 All-Rounder Chat", "🛠️ Self-Upgrade (Architect)"])

# ================= TAB 1: ALL-ROUNDER CHAT =================
with tab1:
    if "messages" not in st.session_state:
        st.session_state.messages = []

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if prompt := st.chat_input("કોઈ પણ સવાલ પૂછો (Coding, Gaming, Analysis)..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("વિચારી રહ્યું છું અને જવાબ ચેક કરી રહ્યું છું..."):
                # Self-Reflection Loop (પહેલો જવાબ -> ભૂલ સુધારવી -> ફાઈનલ જવાબ)
                draft = client.models.generate_content(
                    model=MODEL,
                    contents=f"તું એક એક્સપર્ટ All-Rounder AI છે. આ સવાલનો ઊંડો અને સચોટ જવાબ આપ: {prompt}"
                ).text
                
                final_ans = client.models.generate_content(
                    model=MODEL,
                    contents=f"સવાલ: {prompt}\nતારો પહેલો જવાબ: {draft}\nઆ જવાબમાં રહેલી ખામીઓ સુધારીને વધુ બેસ્ટ અને સ્પષ્ટ ફાઈનલ જવાબ આપ."
                ).text
                
                st.markdown(final_ans)
        st.session_state.messages.append({"role": "assistant", "content": final_ans})

# ================= TAB 2: SELF-UPGRADE ARCHITECT =================
with tab2:
    st.subheader("🛠️ AI કોડ અપગ્રેડ સેન્ટર")
    st.caption("અહીં કમાન્ડ આપો, AI પોતાનો કોડ વાંચશે અને નવું ફીચર ઉમેરશે.")

    upgrade_cmd = st.text_area("તમારે AI માં કયું નવું ફીચર ઉમેરવું છે?", placeholder="દા.ત. ચેટમાં વોઈસ બટન ઉમેર અથવા ડાર્ક થીમ સેટ કર...")

    if st.button("🚀 નવો કોડ તૈયાર કરો"):
        if not GITHUB_TOKEN or not REPO_NAME:
            st.warning("⚠️ ઓટો-અપગ્રેડ માટે પહેલા GitHub Token અને Repo Name સેટ કરવા પડશે.")
        elif upgrade_cmd:
            with st.spinner("AI પોતાનો વર્તમાન કોડ વાંચી રહ્યું છે..."):
                g = Github(GITHUB_TOKEN)
                repo = g.get_repo(REPO_NAME)
                file_content = repo.get_contents("app.py")
                current_code = file_content.decoded_content.decode("utf-8")

                ai_prompt = f"""
                તું એક Self-Evolving AI Architect છે. નીચે તારો પોતાનો વર્તમાન `app.py` કોડ છે:
                ```python
                {current_code}
                ```
                યુઝરનો અપગ્રેડ કમાન્ડ: {upgrade_cmd}
                
                આ કમાન્ડ મુજબ `app.py` નો સંપૂર્ણ અપડેટેડ Python કોડ લખ. 
                કોઈ વધારાની સમજૂતી વગર માત્ર ચોખ્ખો Python કોડ જ આપજે.
                """
                new_code = client.models.generate_content(model=MODEL, contents=ai_prompt).text
                new_code = new_code.replace("```python", "").replace("```", "").strip()
                
                st.session_state["proposed_code"] = new_code
                st.session_state["file_sha"] = file_content.sha
                st.success("✅ નવો કોડ તૈયાર છે! નીચે ચેક કરીને Approve કરો.")

    if "proposed_code" in st.session_state:
        st.code(st.session_state["proposed_code"], language="python")
        if st.button("✅ Approve & Upgrade AI Now"):
            g = Github(GITHUB_TOKEN)
            repo = g.get_repo(REPO_NAME)
            repo.update_file(
                "app.py",
                f"AI Self-Upgrade: {upgrade_cmd[:30]}",
                st.session_state["proposed_code"],
                st.session_state["file_sha"]
            )
            st.balloons()
            st.success("🎉 AI સફળતાપૂર્વક અપગ્રેડ થઈ ગયું! ૩૦ સેકન્ડમાં વેબસાઈટ રિફ્રેશ થશે.")
            del st.session_state["proposed_code"]
