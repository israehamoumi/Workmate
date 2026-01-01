import streamlit as st
import os
from dotenv import load_dotenv
from workMate import BotpressClient
import time
from datetime import datetime

load_dotenv()

st.set_page_config(
    page_title="WorkMate Bot",
    page_icon="🤖",
    layout="centered",
    initial_sidebar_state="collapsed"
)

st.markdown("""
    <style>
    * {
        margin: 0;
        padding: 0;
    }
    
    body {
        background: #f8f9fa;
    }
    
    .main {
        max-width: 900px;
    }
    
    .header {
        text-align: center;
        padding: 1.5rem 0;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 12px;
        margin-bottom: 1.5rem;
    }
    
    .chat-wrapper {
        display: flex;
        flex-direction: column;
        gap: 1rem;
        padding: 1rem 0;
    }
    
    .message-group {
        display: flex;
        animation: slideIn 0.3s ease-in;
    }
    
    @keyframes slideIn {
        from {
            opacity: 0;
            transform: translateY(10px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    .message-user {
        justify-content: flex-end;
    }
    
    .message-bot {
        justify-content: flex-start;
    }
    
    .message-bubble {
        padding: 0.9rem 1.3rem;
        border-radius: 18px;
        max-width: 75%;
        word-wrap: break-word;
        font-size: 0.95rem;
        line-height: 1.4;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
    }
    
    .bubble-user {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
    }
    
    .bubble-bot {
        background: white;
        color: #333;
        border-left: 4px solid #667eea;
    }
    
    .message-time {
        font-size: 0.75rem;
        opacity: 0.6;
        margin-top: 0.3rem;
    }
    
    .choices-container {
        display: flex;
        flex-direction: column;
        gap: 0.6rem;
        margin-top: 1rem;
    }
    
    .typing-indicator {
        display: flex;
        gap: 4px;
        margin: 1rem 0;
    }
    
    .typing-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: #999;
        animation: bounce 1.4s infinite;
    }
    
    .typing-dot:nth-child(2) {
        animation-delay: 0.2s;
    }
    
    .typing-dot:nth-child(3) {
        animation-delay: 0.4s;
    }
    
    @keyframes bounce {
        0%, 80%, 100% {
            opacity: 0.3;
            transform: translateY(0);
        }
        40% {
            opacity: 1;
            transform: translateY(-10px);
        }
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if "client" not in st.session_state:
    st.session_state.client = BotpressClient()

if "messages" not in st.session_state:
    st.session_state.messages = []

if "conversation_id" not in st.session_state:
    st.session_state.conversation_id = os.getenv("CONVERSATION_ID")

if "loading" not in st.session_state:
    st.session_state.loading = False

if "user_created" not in st.session_state:
    st.session_state.user_created = False

# Header
st.markdown("""
    <div class="header">
        <h1>🤖 WorkMate Assistant</h1>
        <p style="margin-top: 0.5rem; opacity: 0.9;">Your intelligent support bot</p>
    </div>
""", unsafe_allow_html=True)

# Setup modal
if not st.session_state.user_created:
    with st.container():
        st.info("👤 **Please create your profile to start**")
        col1, col2 = st.columns(2)
        
        with col1:
            name = st.text_input("Full Name", placeholder="John Doe")
        
        with col2:
            user_id = st.text_input("User ID", placeholder="user_123")
        
        if st.button("Start Chat", use_container_width=True):
            if name and user_id:
                with st.spinner("Creating user..."):
                    try:
                        st.session_state.client.create_user(name, user_id)
                        st.session_state.user_created = True
                        st.success("✅ Profile created successfully!")
                        time.sleep(1)
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Error: {str(e)}")
            else:
                st.warning("Please fill in all fields")
        st.stop()

# Helper function to handle bot response
def handle_bot_response():
    """Listen to bot and add response to messages"""
    try:
        for response in st.session_state.client.listen_conversation(
            st.session_state.conversation_id
        ):
            if response.get("text"):
                msg_type = "bot_choice" if response.get("type") == "choice" else "bot_text"
                bot_timestamp = datetime.now().strftime("%H:%M")
                
                st.session_state.messages.append({
                    "type": msg_type,
                    "text": response.get("text", ""),
                    "id": response.get("id", ""),
                    "options": response.get("options", []) if msg_type == "bot_choice" else None,
                    "timestamp": bot_timestamp
                })
                return True
        return False
    except Exception as e:
        st.error(f"❌ Error receiving response: {str(e)}")
        return False

# Chat display
st.markdown('<div class="chat-wrapper">', unsafe_allow_html=True)

for idx, message in enumerate(st.session_state.messages):
    if message["type"] in ["user_text", "user_choice"]:
        st.markdown(f"""
            <div class="message-group message-user">
                <div style="display: flex; flex-direction: column; align-items: flex-end; width: 100%;">
                    <div class="message-bubble bubble-user">
                        {message["text"]}
                    </div>
                    <div class="message-time">{message.get("timestamp", "")}</div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    elif message["type"] == "bot_text":
        st.markdown(f"""
            <div class="message-group message-bot">
                <div style="display: flex; flex-direction: column; align-items: flex-start; width: 100%;">
                    <div class="message-bubble bubble-bot">
                        {message["text"]}
                    </div>
                    <div class="message-time">{message.get("timestamp", "")}</div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    elif message["type"] == "bot_choice":
        st.markdown(f"""
            <div class="message-group message-bot">
                <div style="display: flex; flex-direction: column; align-items: flex-start; width: 100%;">
                    <div class="message-bubble bubble-bot">
                        {message["text"]}
                    </div>
                    <div class="message-time">{message.get("timestamp", "")}</div>
                </div>
            </div>
        """, unsafe_allow_html=True)
        
        if "options" in message and message["options"]:
            st.markdown('<div class="choices-container">', unsafe_allow_html=True)
            for opt_idx, option in enumerate(message["options"]):
                # FIX: Use column to display button properly
                if st.button(
                    f"→ {option.get('label', 'Option')}",
                    key=f"choice_{idx}_{opt_idx}",
                    use_container_width=True,
                    disabled=st.session_state.loading
                ):
                    # Step 1: Add user choice to messages
                    timestamp = datetime.now().strftime("%H:%M")
                    st.session_state.messages.append({
                        "type": "user_choice",
                        "text": option.get("label", "Option"),
                        "timestamp": timestamp
                    })
                    
                    st.session_state.loading = True
                    st.rerun()
            
            st.markdown('</div>', unsafe_allow_html=True)

if st.session_state.loading:
    st.markdown("""
        <div class="message-group message-bot">
            <div class="typing-indicator">
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
            </div>
        </div>
    """, unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)

# Input section - NO FIXED POSITIONING
st.divider()

col1, col2 = st.columns([5, 1])

with col1:
    user_input = st.text_input(
        "Message",
        placeholder="Type your message here...",
        label_visibility="collapsed",
        disabled=st.session_state.loading
    )

with col2:
    send = st.button(
        "Send",
        use_container_width=True,
        disabled=st.session_state.loading or not user_input,
        type="primary"
    )

# Handle text message send
if send and user_input and not st.session_state.loading:
    timestamp = datetime.now().strftime("%H:%M")
    st.session_state.messages.append({
        "type": "user_text",
        "text": user_input,
        "timestamp": timestamp
    })
    
    st.session_state.loading = True
    st.rerun()

# Process pending actions (send message or choice)
if st.session_state.loading and len(st.session_state.messages) > 0:
    last_message = st.session_state.messages[-1]
    
    try:
        # Send text message
        if last_message["type"] == "user_text":
            st.session_state.client.create_message_text(
                st.session_state.conversation_id,
                last_message["text"]
            )
        
        # Send choice message
        elif last_message["type"] == "user_choice":
            # Find the original option to get value
            prev_choice_msg = None
            for msg in reversed(st.session_state.messages[:-1]):
                if msg["type"] == "bot_choice":
                    prev_choice_msg = msg
                    break
            
            option_value = last_message["text"]
            if prev_choice_msg and "options" in prev_choice_msg:
                for opt in prev_choice_msg["options"]:
                    if opt.get("label") == last_message["text"]:
                        option_value = opt.get("value", last_message["text"])
                        break
            
            st.session_state.client.create_message_choice(
                st.session_state.conversation_id,
                last_message["text"],
                option_value
            )
        
        # Wait for bot response
        time.sleep(1)
        if handle_bot_response():
            st.session_state.loading = False
            st.rerun()
        else:
            st.warning("⏱️ No response from bot")
            st.session_state.loading = False
            st.rerun()
    
    except Exception as e:
        st.error(f"❌ Error: {str(e)}")
        st.session_state.messages.pop()
        st.session_state.loading = False
        st.rerun()