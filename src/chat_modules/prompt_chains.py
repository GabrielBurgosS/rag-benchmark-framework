from src.chat_modules.parsers import AnswerOutputParser
from src.chat_modules.chat_api_module import chat_chain_creator

from langchain_openai import ChatOpenAI
from langchain_groq import ChatGroq
from langchain_core.runnables.base import RunnableSerializable
from typing import Literal

## -- PROMPT CHAINS -- ##
## NOTE: Add your own RAG chain in this section here: Must have {question} and {context} parameter at least
## TODO: Add non RAG competitors

output_parser_message = \
'''Make sure to output the correct alternative and the final answer in lowercases and surrounded by the "<<>>" signs, in the following format:
    answer = <<alternative here>>, <<final answer>>'''

# -- Non-RAG --
# Non COT
def simple_template(chat:ChatGroq|ChatOpenAI) -> RunnableSerializable:
    """
    A template that uses a chat model to solve a given math problem.

    Args:
        chat (ChatGroq|ChatOpenAI): The chat model to use for solving the problem.

    Returns:
        RunnableSerializable: A runnable sequence that can be invoked with the math problem.
    """
    # TODO: Pedir justificar la respuesta
    messages = [('system', 'You are a helpful assistant that solve math problems.'),
                ('system', output_parser_message),
                ('human', 'Solve the following problem:\n{question}')
                ]
    return chat_chain_creator(chat=chat, messages=messages)
# COT
def simple_cot_template(chat:ChatGroq|ChatOpenAI) -> RunnableSerializable:
    """
    A template that uses a chat model to solve a given math problem step-by-step.

    Args:
        chat (ChatGroq|ChatOpenAI): The chat model to use for solving the problem.

    Returns:
        RunnableSerializable: A runnable sequence that can be invoked with the math problem.
    """
    
    messages = [('system', 'You are a helpful assistant that answer math problems.'),
                ('system', 'After you answer the question'+output_parser_message.lower()),
                ('human', 'Solve step by step the following problem:\n{question}')
                ]
    return chat_chain_creator(chat=chat, messages=messages)

# -- RAG --
# Non-COT
def rag_template(chat:ChatGroq|ChatOpenAI) -> RunnableSerializable:
    """
    A template that uses a chat model to solve a given math problem based on retrieval context.

    Args:
        chat (ChatGroq|ChatOpenAI): The chat model to use for solving the problem.

    Returns:
        RunnableSerializable: A runnable sequence that can be invoked with the math problem and the context.
    """
    messages = [('system', 'You are a helpful assistant that solve math problems based on retrieval context.'),
                ('system', output_parser_message),
                ('human', 'Based on the context provided solve the following problem:\n{context}\n\nQuestion:\n{question}')
                ]
    return chat_chain_creator(chat=chat, messages=messages)
# COT
def rag_cot_template(chat:ChatGroq|ChatOpenAI) -> RunnableSerializable:
    """
    A template that uses a chat model to solve a given math problem step-by-step based on retrieval context.

    Args:
        chat (ChatGroq|ChatOpenAI): The chat model to use for solving the problem.

    Returns:
        RunnableSerializable: A runnable sequence that can be invoked with the math problem and the context.
    """
    messages = [('system', 'You are a helpful assistant that solve math problems based on retrieval context.'),
                ('system', output_parser_message),
                ('human', 'Based on the context provided solve step by step the following problem:\n{context}\n\nQuestion:\n{question}')
                ]
    return chat_chain_creator(chat=chat, messages=messages)
    
# Testing
if __name__ == "__main__":
    pass
