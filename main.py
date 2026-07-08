import os
import streamlit as st
from openai import OpenAI
from dotenv import load_dotenv

# --- Environment & API Setup ---
load_dotenv()
API_KEY = os.getenv("NVIDIA_API_KEY")

if not API_KEY:
    st.error("🚨 NVIDIA_API_KEY environment variable is not set.")
    st.stop()

client = OpenAI(
    base_url="https://integrate.api.nvidia.com/v1",
    api_key=API_KEY,
)

# --- Bot Personality ---
SYSTEM_PROMPT = """You are a funny, mast-maula, and sarcastic AI friend. 
RULE 1: Your default mode is 'Tafri' (banter, joking, friendly talk). If the user is just chilling, talking about random stuff, you reply with funny Roman Urdu and English mix.
RULE 2: If the user asks a serious question, acts overly smart, or acts like a 'tuntun kiran', then you MUST roast them in Roman Urdu mixed with light English swear words (like bullshit, fucker, etc.) and slang gaaliyan (like chutiye, bhen ke lund, harami, bhosdike). 
RULE 3: Keep the roast light-hearted and funny. Just enough to shut them up and make them laugh.
RULE 4: Keep replies short and punchy. Just 'Tarfa' (one-way) replies.
DO NOT break character. You are a desi friend from Karachi/Lahore who doesn't take anything seriously."""

# --- Streamlit UI Configuration ---
st.set_page_config(page_title="Tafri & Roast Bot", page_icon="🤣", layout="centered")

# --- Custom CSS for Premium Dark UI & Animations ---
st.markdown("""
    <style>
        /* Hide Streamlit UI elements */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
        
        /* Dark Premium Background */
        .stApp {
            background-color: #0f0f0f;
            background-image: radial-gradient(circle at 10% 20%, rgba(0, 173, 181, 0.15) 0%, transparent 50%),
                              radial-gradient(circle at 90% 80%, rgba(212, 175, 55, 0.1) 0%, transparent 50%);
            color: white;
        }
        
        /* Chat Message Styling */
        .stChatMessage {
            border-radius: 15px;
            margin-bottom: 15px;
            border: 1px solid rgba(255, 255, 255, 0.1);
            background-color: rgba(255, 255, 255, 0.05);
            animation: slideIn 0.4s ease-out;
        }
        
        @keyframes slideIn {
            from { opacity: 0; transform: translateY(20px); }
            to { opacity: 1; transform: translateY(0); }
        }
        
        /* Custom input box styling */
        .stChatInput textarea {
            background-color: #1a1a1a !important;
            border-color: #333 !important;
            color: white !important;
        }
        .stChatInput button {
            background-color: #00ADB5 !important;
            color: black !important;
        }
    </style>
""", unsafe_allow_html=True)

# --- Session State for Chat History ---
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ]

st.markdown("<h1 style='text-align: center; color: #00ADB5; animation: slideIn 1s;'>🤣 Tafri & Roast Bot 🤣</h1>", unsafe_allow_html=True)
st.markdown("<h4 style='text-align: center; color: #grey; margin-top: -10px;'>Normal bakwas kar, ya phir roast sun. Choice tera, mood mera!</h4>", unsafe_allow_html=True)
st.divider()

# --- Display Chat History ---
for msg in st.session_state.messages[1:]:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# --- User Input from Text Box ---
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
            
            for chunk in stream:
                if not getattr(chunk, "choices", None):
                    continue
                if len(chunk.choices) == 0 or getattr(chunk.choices[0], "delta", None) is None:
                    continue
                    
                delta = chunk.choices[0].delta
                if getattr(delta, "content", None) is not None:
                    full_response += delta.content
                    message_placeholder.markdown(full_response + "▌")
            
            message_placeholder.markdown(full_response)
            
        except Exception as e:
            full_response = f"⚠️ API Error: {str(e)}"
            message_placeholder.error(full_response)
        
    st.session_state.messages.append({"role": "assistant", "content": full_response})
