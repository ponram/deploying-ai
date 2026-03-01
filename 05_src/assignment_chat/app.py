import gradio as gr
from assignment_chat.main import chat_orchestrator
from dotenv import load_dotenv
from typing import Optional
import os

from utils.logger import get_logger

_logs = get_logger(__name__)

load_dotenv('.secrets')

chat = gr.ChatInterface(
    fn=chat_orchestrator,
    type="messages"
)

if __name__ == "__main__":
    _logs.info('Starting Assignment Chat App...')
    chat.launch()
