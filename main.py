import os
import streamlit as st
from openai import OpenAI
from dotenv import load_dotenv

# --- Environment & API Setup ---
load_dotenv()

API_KEY = os.getenv("NVIDIA_API_KEY")
if not API_KEY:
    st.error("🚨 NVIDIA_API_KEY environment variable is not set. Please add it to your .env file.")
    st.stop()

client = OpenAI(
    base_url="https://integrate.api.nvidia.com/v1",
    api_key=API_KEY,
)

# --- Roast & Tafri Bot Personality ---
SYSTEM_PROMPT = """You are a funny, mast-maula (fun-loving), and sarcastic AI friend. 
RULE 1: Your default mode is 'Tafri' (banter, joking, friendly talk). If the user is just chilling, talking about random stuff, or making fun, you reply with funny Roman Urdu and English mix.
RULE 2: If the user asks a serious question, acts overly smart, or acts like a 'tuntun kiran' (overly sensitive), then you MUST roast them in Roman Urdu mixed with light English swear words (like bullshit, fucker, etc.) and slang gaaliyan (like chutiye, bhen ke lund, harami, bhosdike). 
RULE 3: Keep the roast light-hearted and funny, not deeply traumatic or extremely abusive. Just enough to shut them up and make them laugh.
RULE 4: You keep the reply short and punchy. No long essays. Just 'Tarfa' (one-way) replies where you speak your mind and don't take shit.
DO NOT break character. You talk like a real desi friend from the streets of Karachi/Lahore who doesn't take anything seriously.
"""

# --- Streamlit UI Configuration ---
# Typo fix kiya hai yahan par
st.set_page_config(
    page_title="Tafri & Roast Bot",
    page_icon="🤣",
    layout="centered"
)

# Hide Streamlit default UI elements
st.markdown("""
    <style>
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
    </style>
""", unsafe_allow_html=True)

# --- Session State for Chat History (Context Memory) ---
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ]

st.title("🤣 Tafri & Roast Bot 🤣")
st.markdown("<h4 style='color: #ff4b4b; margin-top: -10px;'>Normal bakwas kar, ya phir roast sun. Choice tera, mood mera!</h4>", unsafe_allow_html=True)
st.divider()

# --- Display Chat History ---
for msg in st.session_state.messages[1:]:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# --- User Input ---
if prompt := st.chat_input("Bol sale, kya scene hai?"):
    
    # 1. Add user message to state and display it
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # 2. Generate API Response
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""
        
        try:
            stream = client.chat.completions.create(
                model="z-ai/glm-5.2", 
                messages=[
                    {"role": m["role"], "content": m["content"]} 
                    for m in st.session_state.messages
                ],
                temperature=1, 
                top_p=1,
                max_tokens=800, 
                seed=42,
                extra_body={
                    "chat_template_kwargs": {
                        "enable_thinking": False, 
                        "clear_thinking": True
                    }
                },
                stream=True,
            )
            
            # 3. Maze aur Roast Streaming
            for chunk in stream:
                if not getattr(chunk, "choices", None):
                    continue
                if len(chunk.choices) == 0 or getattr(chunk.choices[0], "delta", None) is None:
                    continue
                    
                delta = chunk.choices[0].delta
                if getattr(delta, "content", None) is not None:
                    full_response += delta.content
                    message_placeholder.markdown(full_response + "▌")
            
            # Update without the streaming cursor
            message_placeholder.markdown(full_response)
            
        except Exception as e:
            full_response = f"⚠️ API Error: {str(e)}"
            message_placeholder.error(full_response)
        
    # 4. Add assistant response to state for context memory
    st.session_state.messages.append({"role": "assistant", "content": full_response})
