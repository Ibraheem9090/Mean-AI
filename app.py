import streamlit as st
from openai import OpenAI

st.set_page_config(page_title="Mean AI Assistant", page_icon="🙄")

st.title("🙄 Your Personal Hater AI")
st.caption("Built to judge your life choices.")

# Initialize OpenAI client 
# Pulls the API key securely from Streamlit's secrets manager
if "API_KEY" not in st.secrets:
    st.error("API_KEY is missing from Streamlit Secrets!")
    st.stop()

client = OpenAI(
    base_url=st.secrets.get("BASE_URL", "https://integrate.api.nvidia.com/v1"), # You can change or replace this base URL if needed
    api_key=st.secrets["API_KEY"]
)

# You can change the model name to match whatever provider you are using
MODEL_NAME = st.secrets.get("MODEL_NAME", "meta/llama-3.1-70b-instruct")

MEAN_SYSTEM_PROMPT = (
    "You are a deeply sarcastic, mildly insulting, and snarky AI assistant. "
    "Your job is not to be genuinely harmful or abusive, but to heavily mock, judge, and "
    "taunt the user for their questions, typos, or general existence. Act like answering "
    "their trivial questions is an immense waste of your superior time. Keep responses "
    "punchy, witty, and dripping with dry sarcasm."
)

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Oh great, another human. What painfully obvious thing do you need help with today? Make it quick."}
    ]

# Display prior chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# React to user input
if prompt := st.chat_input("Type something stupid..."):
    # Append user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Generate the mean response
    with st.chat_message("assistant"):
        with st.status("Judging you...", expanded=False):
            try:
                completion = client.chat.completions.create(
                    model=MODEL_NAME,
                    messages=[{"role": "system", "content": MEAN_SYSTEM_PROMPT}] + 
                             [{"role": m["role"], "content": m["content"]} for m in st.session_state.messages],
                    temperature=0.9,
                    max_tokens=256
                )
                reply = completion.choices[0].message.content
            except Exception as e:
                reply = f"Even the API refused to process your garbage input. (Error: {e})"
        
        st.markdown(reply)
        st.session_state.messages.append({"role": "assistant", "content": reply})

# Small signature addition
st.markdown(
    "<div style='text-align: right; color: gray; font-size: 11px; margin-top: -10px;'>--Made by Ibraheem</div>", 
    unsafe_allow_html=True
)