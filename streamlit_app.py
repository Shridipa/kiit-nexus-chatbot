import streamlit as st
from rag_chain import build_chain, is_greeting, has_greeting_prefix, get_random_greeting, is_goodbye

# Page config
st.set_page_config(
    page_title="KIITMate",
    page_icon="🎓",
    layout="centered"
)

st.title("🎓 KIITMate — KIIT Virtual Assistant")
st.caption("Powered by KIIT NEXUS · Free Stack: Groq + ChromaDB + HuggingFace")
st.divider()

# Build chain once and cache it in session
if "chain" not in st.session_state:
    with st.spinner("Loading KIITMate... (first load takes ~30 seconds)"):
        st.session_state.chain = build_chain()
        st.session_state.messages = []

# Display chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])
        if msg["role"] == "assistant" and msg.get("sources"):
            st.caption(f"📄 Sources: {', '.join(msg['sources'])}")

# Input
user_input = st.chat_input("Ask anything about KIIT...")

if user_input:
    # Show user message
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.write(user_input)

    # ---- Greeting logic ----
    with st.chat_message("assistant"):
        # Case 0: Goodbye
        if is_goodbye(user_input):
            answer = "Have a good Day !! Hope i helped !!"
            sources = []
            st.write(answer)

        # Case 1: Pure greeting (e.g., "Hi", "Good morning", "Hey!")
        elif is_greeting(user_input):
            answer = get_random_greeting()
            sources = []
            st.write(answer)

        # Case 2: Greeting prefix + real query (e.g., "Hi, what are the hostel fees?")
        elif has_greeting_prefix(user_input):
            greeting_prefix = get_random_greeting() + "\n\n"
            with st.spinner("Thinking..."):
                result  = st.session_state.chain({"question": user_input})
                answer  = greeting_prefix + result["answer"]
                sources = list({
                    d.metadata.get("source", "unknown")
                    for d in result.get("source_documents", [])
                })
            st.write(answer)
            if sources:
                st.caption(f"📄 Sources: {', '.join(sources)}")

        # Case 3: Normal query — no greeting at all
        else:
            with st.spinner("Thinking..."):
                result  = st.session_state.chain({"question": user_input})
                answer  = result["answer"]
                sources = list({
                    d.metadata.get("source", "unknown")
                    for d in result.get("source_documents", [])
                })
            st.write(answer)
            if sources:
                st.caption(f"📄 Sources: {', '.join(sources)}")

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer,
        "sources": sources
    })