from langchain_core.runnables.base import RunnableSerializable
from langchain_core.messages.ai import AIMessage

# Auxiliary Functions
def get_prompt_template_as_string(template: RunnableSerializable) -> str:
    """
    Gets the prompt template as a string from a given template.

    The output is a string containing the template, with each message on a new line.

    Args:
        template (RunnableSerializable): The template to get the prompt template from.

    Returns:
        str: The prompt template as a string.
    """
    text = ''
    for message in template.to_json()['kwargs']['first'].messages:
        text += '\n'+message.prompt.template
    return text[1:]

# Invoking templates
def invoke_nonrag_template(template:RunnableSerializable, question:str) -> tuple[AIMessage, str]:
    """
    Invoke a non-RAG template with the given question.
    
    Args:
        template (RunnableSerializable): The template to invoke.
        question (str): The question to answer.

    Returns:
        tuple: A tuple containing the AIMessage response from the template and the formatted text of the full prompt given to the model.
    """
    text = get_prompt_template_as_string(template)
    text = text.format(question=question)
    return template.invoke({'question':question}), text

def invoke_rag_template(template:RunnableSerializable, question:str, context:str) -> tuple[AIMessage, str]:
    """
    Invoke a non-RAG template with the given question and context.

    Args:
        template (RunnableSerializable): The template to invoke.
        question (str): The question to answer.
        context (str): The context to use for answering the question.

    Returns:
        tuple: A tuple containing the AIMessage response from the template and the formatted text of the full prompt given to the model
    """
    text = get_prompt_template_as_string(template)
    text = text.format(question=question, context=context)
    return template.invoke({'question':question, 'context':context}), text