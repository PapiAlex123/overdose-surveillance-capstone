import streamlit as st

st.title("Streamlit Session State Test")

# Counter experiment
if "count" not in st.session_state:
    st.session_state.count = 0

st.subheader("Counter")

if st.button("Increment"):
    st.session_state.count += 1

st.write("Counter:", st.session_state.count)

st.divider()

# Chat experiment
st.subheader("Chat Session State")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

user_input = st.chat_input("Type a test message...")

if user_input:
    st.session_state.messages.append(
        {"role": "user", "content": user_input}
    )

    st.session_state.messages.append(
        {"role": "assistant", "content": f"You said: {user_input}"}
    )

    st.rerun()