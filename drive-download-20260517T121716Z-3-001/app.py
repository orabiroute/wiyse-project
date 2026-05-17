import streamlit as st
from workflow import workflow
from models import State
from langchain_core.messages import HumanMessage


# Initialize chat_history 
if "messages" not in st.session_state:
    st.session_state.messages = []

st.title("Egyption private Schools Chatbot")

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message['role']):
        st.markdown(message['content'])

if prompt := st.chat_input("Ask about Egyptian Private School"):
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Display user input
    with st.chat_message("user"):
        st.markdown(prompt)

    # Generate response
    with st.chat_message("assistant"):
        chat_history = [HumanMessage(content=msg['content']) for msg in st.session_state.messages]
        inital_state = State(
            chat_history=chat_history,
            query=prompt,
            context=None,
            response="",
            rewritten_query=""

        )

        result = workflow().run(inital_state)

        response = result.get("response")
        st.markdown(response)
        st.session_state.messages.append({"role": "assistant", "content": response})




    