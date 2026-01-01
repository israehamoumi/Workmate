import streamlit as st
import json
from workMate import BotpressClient, BASE_URI, CONVERSATION_ID

st.set_page_config(page_title="WorkMate", layout="wide", initial_sidebar_state="collapsed")

st.markdown("""
<style>
    :root {
        --primary-color: #00d4ff;
        --secondary-color: #0099cc;
        --dark-bg: #0a0e27;
        --card-bg: #1a1f3a;
    }
    
    body {
        background: linear-gradient(135deg, #0a0e27 0%, #1a1f3a 100%);
        color: #e0e0e0;
    }
    
    .main {
        background: linear-gradient(135deg, #0a0e27 0%, #1a1f3a 100%);
    }
    
    .stChatMessage {
        background: linear-gradient(135deg, rgba(0, 212, 255, 0.1) 0%, rgba(0, 153, 204, 0.05) 100%);
        border-left: 3px solid #00d4ff;
        padding: 15px;
        border-radius: 8px;
        backdrop-filter: blur(10px);
    }
    
    .stChatMessage[data-testid="chatMessage"]:has(.user) {
        background: linear-gradient(135deg, rgba(100, 200, 255, 0.1) 0%, rgba(50, 150, 200, 0.05) 100%);
        border-left-color: #64c8ff;
    }
    
    .stTextInput > div > div > input {
        background: rgba(26, 31, 58, 0.8);
        border: 1px solid #00d4ff;
        color: #e0e0e0;
        border-radius: 8px;
        padding: 12px;
    }
    
    .stButton > button {
        background: linear-gradient(135deg, #00d4ff 0%, #0099cc 100%);
        color: #0a0e27;
        border: none;
        border-radius: 8px;
        font-weight: bold;
        padding: 10px 20px;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        box-shadow: 0 0 20px rgba(0, 212, 255, 0.5);
        transform: translateY(-2px);
    }
    
    .thinking-box {
        background: linear-gradient(135deg, rgba(0, 212, 255, 0.15) 0%, rgba(0, 153, 204, 0.1) 100%);
        border: 1px solid rgba(0, 212, 255, 0.3);
        border-radius: 8px;
        padding: 12px;
        margin-bottom: 10px;
        font-style: italic;
        color: #00d4ff;
        animation: pulse 1.5s infinite;
    }
    
    @keyframes pulse {
        0%, 100% { opacity: 0.7; }
        50% { opacity: 1; }
    }
    
    .title-container {
        text-align: center;
        background: linear-gradient(135deg, #00d4ff 0%, #0099cc 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-size: 3em;
        font-weight: bold;
        margin-bottom: 20px;
        text-shadow: 0 0 30px rgba(0, 212, 255, 0.3);
    }
    
    .user-badge {
        background: linear-gradient(135deg, #00d4ff 0%, #0099cc 100%);
        color: #0a0e27;
        padding: 8px 16px;
        border-radius: 20px;
        font-weight: bold;
        display: inline-block;
        margin-bottom: 20px;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="title-container">⚡ WorkMate, your Corporate All in one Assistant</div>', unsafe_allow_html=True)

client = BotpressClient()

# Initialize session state (only once)
if "user_created" not in st.session_state:
    st.session_state.user_created = False
    st.session_state.user_id = None
    st.session_state.conversation_id = None
    st.session_state.messages = []
    st.session_state.cleared = False

# User Creation Screen
if not st.session_state.user_created:
    st.divider()
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.subheader("🚀 Welcome to WorkMate")
        st.write("Let's create your profile to get started")
        
        user_name = st.text_input("Enter your name", placeholder="Your name here")
        user_id = st.text_input("Enter a username", placeholder="your username")
        
        if st.button("Create User & Start Chat", use_container_width=True):
            if user_name and user_id:
                with st.spinner("Initializing your workspace..."):
                    user_response = client.create_user(user_name, user_id)
                    
                    conv_response = client.create_conversation(user_id)
                    
                    st.session_state.user_created = True
                    st.session_state.user_id = user_id
                    st.session_state.conversation_id = conv_response["conversation"]["id"]
                    st.session_state.messages = []
                    
                    st.success(f"Welcome {user_name}! 🎉")
                    st.rerun()
            else:
                st.error("Please fill in all fields")

# Chat Screen (only shows if user_created is True)
else:
    st.markdown(f'<div class="user-badge">👤 {st.session_state.user_id}</div>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        if st.button("🗑️ Clear Conversation", use_container_width=True):
            st.session_state.messages = []
            st.session_state.cleared = True
    
    with col3:
        if st.button("🔄 New Chat", use_container_width=True):
            st.session_state.user_created = False
            st.session_state.user_id = None
            st.session_state.conversation_id = None
            st.session_state.messages = []
            st.session_state.cleared = False
            st.rerun()
    
    st.divider()
    
    if not st.session_state.messages and st.session_state.conversation_id and not st.session_state.cleared:
        msgs = client.list_messages(conversation_id=st.session_state.conversation_id).get("messages", [])
        msgs = msgs[::-1]
        
        for message in msgs:
            role = "user" if message["userId"] == st.session_state.user_id else "assistant"
            text = message["payload"]["text"]
            st.session_state.messages.append({"role": role, "content": text})
    
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    if prompt := st.chat_input("What is up?"):
        st.session_state.cleared = False 
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        client.create_message(st.session_state.conversation_id, prompt)
        
        with st.chat_message("assistant"):
            thinking_placeholder = st.empty()
            thinking_placeholder.markdown('<div class="thinking-box">🧠 just a moment...</div>', unsafe_allow_html=True)
            
            response_box = st.empty()
            last_rendered_id = ""
            full_response = ""
            
            for message in client.listen_conversation(st.session_state.conversation_id):
                if message["id"] != last_rendered_id:
                    last_rendered_id = message["id"]
                    full_response = message["text"]
                    
                    thinking_placeholder.empty()
                    response_box.markdown(full_response)
                    st.session_state.messages.append(
                        {"role": "assistant", "content": full_response}
                    )