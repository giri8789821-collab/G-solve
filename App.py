import os
import streamlit as st
from google import genai

# 1. ஆப்பின் தலைப்பு மற்றும் வடிவமைப்பு
st.set_page_config(page_title="நம்ம AI", page_icon="🤖")
st.title("🤖 நம்ம AI (Namma AI)")
st.write("வணக்கம்! படிப்பு, கணக்கு, பிசினஸ் அல்லது கோடிங் என எதைப் பற்றி வேண்டுமானாலும் தமிழிலும் ஆங்கிலத்திலும் கேளுங்கள்.")

# 2. பயனரின் தேவைக்கேற்ப Mode தேர்வு செய்தல்
mode = st.selectbox(
    "உங்களுக்கு எந்த உதவி வேண்டும்?",
    [
        "பொதுவான கேள்விகள் (General Chat)",
        "படிப்பு & கணக்கு (Study & Math)",
        "பிசினஸ் & கன்டென்ட் (Business & Creator)",
        "கோடிங் உதவியாளர் (Python & Coding)"
    ]
)

# 3. Secrets-லிருந்து பாதுகாப்பாக API Key-ஐ எடுத்தல்
api_key = st.secrets.get("GEMINI_API_KEY") or os.environ.get("GEMINI_API_KEY")

if api_key:
    client = genai.Client(api_key=api_key)

    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "last_interaction_id" not in st.session_state:
        st.session_state.last_interaction_id = None

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    if prompt := st.chat_input("உங்கள் கேள்வியை இங்கே டைப் செய்யவும்..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        system_instruction = f"You are a smart AI assistant in '{mode}' mode. Reply clearly in Tamil or English matching the user's language."

        with st.chat_message("assistant"):
            with st.spinner("யோசிக்கிறது..."):
                if st.session_state.last_interaction_id:
                    interaction = client.interactions.create(
                        model="gemini-4-hydrogen",
                        input=prompt,
                        system_instruction=system_instruction,
                        previous_interaction_id=st.session_state.last_interaction_id
                    )
                else:
                    interaction = client.interactions.create(
                        model="gemini-4-hydrogen",
                        input=prompt,
                        system_instruction=system_instruction
                    )

                reply = interaction.output_text
                st.markdown(reply)
                st.session_state.last_interaction_id = interaction.id
                st.session_state.messages.append({"role": "assistant", "content": reply})
else:
    st.error("API Key அமைக்கப்படவில்லை! Streamlit Settings -> Secrets பகுதியில் GEMINI_API_KEY-ஐச் சேர்க்கவும்.")
