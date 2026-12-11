"""Step 1: the smallest possible Chainlit app - an echo bot (no AI yet).

Run:  chainlit run app/1_simple_chatbot.py -w
"""

import chainlit as cl


@cl.on_message
async def on_message(message: cl.Message):
    await cl.Message(content=f"You said: {message.content}").send()
