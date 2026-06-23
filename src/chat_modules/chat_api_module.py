import dotenv
from langchain_core.prompts.chat import ChatPromptTemplate
from langchain_core.runnables.base import RunnableSequence, RunnableSerializable
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_openai import ChatOpenAI
from langchain_groq import ChatGroq
from typing import Literal
import os


compatible_keys: list[str] = ['OPENAI_API_KEY', 'GROQ_API_KEY', 'GOOGLE_API_KEY'] # to get sure that only that keys are checked

# Load the api_keys
def load_dotenv():
    dotenv.load_dotenv()

def check_key_in_env(key: str):
    if key not in compatible_keys:
        raise ValueError(f"Unsupported API: {key}")
    if key not in os.environ:
        dotenv.load_dotenv()
        api_key = os.getenv(key)
        if not api_key:
            raise ValueError(f'{key} environment variable is not set')

def check_specific_api_key(api:Literal['openai', 'groq', 'gemini']): 
    keys = {
        'openai': 'OPENAI_API_KEY',
        'groq': 'GROQ_API_KEY',
        'gemini': 'GOOGLE_API_KEY'
    }
    check_key_in_env(keys[api])
        
# Chat api functions
def chat_api(model_config:Literal['llama-instant',
                                  'llama-versatile', 
                                  'llama4-maverick', 
                                  'llama4-scout',
                                  'gemma',
                                  'gpt-4o-mini', 
                                  'gpt-4-turbo',
                                  'o4-mini', 
                                  'gemini-1.5-flash', 
                                  'gemini-2.0-flash', 
                                  'gemini-2.5-flash',
                                  'gemini-2.5-pro',
                                  'gemini-2.5-flash-lite',],
            # TODO: Deepseek
             temperature:float = 0,
             max_tokens:int|None = None
             ) -> ChatOpenAI|ChatGroq:
    
    """
    Selects a chat model based on the input string.

    Args:
        model_config (Literal['llama-instant','llama-versatile','gemma','openai']): The type of chat model to use
        temperature (float, optional): The temperature to use for the model. Defaults to 0.2.

    Returns:
        ChatOpenAI|ChatGroq: The selected chat model
    """
    if model_config in ['gpt-4o-mini', 'o4-mini', 'gpt-4-turbo']:
        check_specific_api_key('openai')
        chat = ChatOpenAI
    elif model_config in ['gemini-1.5-flash', 'gemini-2.0-flash', 'gemini-2.5-flash', 'gemini-2.5-pro', 'gemini-2.5-flash-lite']:
        check_specific_api_key('gemini')
        chat = ChatGoogleGenerativeAI
    elif model_config in ['llama-instant', 'llama-versatile', 'gemma', 'llama4-maverick', 'llama4-scout']:
        check_specific_api_key('groq')
        model_dict = {
            'llama-instant': 'llama-3.1-8b-instant',
            'llama-versatile': 'llama-3.3-70b-versatile',
            'gemma': 'gemma2-9b-it',
            'llama4-maverick': 'meta-llama/llama-4-maverick-17b-128e-instruct',
            'llama4-scout': 'meta-llama/llama-4-scout-17b-16e-instruct',
        }
        model_config = model_dict[model_config]
        chat = ChatGroq
    else:
        raise ValueError(f'Invalid model config: {model_config}')
    return chat(model=model_config,temperature=temperature, max_tokens=max_tokens)

def chat_chain_creator(chat:ChatOpenAI|ChatGroq,
                        messages:list[tuple[str,str]],
                        parser=None 
                        ) -> RunnableSequence|RunnableSerializable:
    """
    Creates a chain that uses a ChatModel to answer a question based on the messages.

    Args:
        chat_model (ChatOpenAI|ChatGroq): The chat model to use.
        messages (list[tuple[str,str]]): The messages to use to prompt the chat model.
        parser (str|None): The parser to use. If None, the parser is not used.

    Returns:
        RunnableSequence|RunnableSerializable: The created chain.
    """
    chat_prompt = ChatPromptTemplate.from_messages(messages)
    if parser:
        chain = chat_prompt | chat | parser   
        return chain 
    chain = chat_prompt | chat
    return chain

# TESTING
if __name__ == "__main__":
    chain = chat_chain_creator(chat=chat_api('gemini-1.5-flash', max_tokens=10),
                               messages=[('human','{question}')])
    print(chain.invoke({'question':'Gimme a response using 20 tokens'}))