from langchain.schema import BaseOutputParser
import re

# Lanngchain Parsers
#NOTE: Currently not being used
class AnswerOutputParser(BaseOutputParser):
	def parse(self, text:str):
		"""Parse the output of an LLM call."""
		return text.strip().split("answer =")

# Custom parsers
def extract_answer(text:str) -> list[str]|None:
    """Extract the content from << >> in a string.

    Args:
        text (str): El string del que se extraer  el contenido.

    Returns:
        list: A list of strings content extracted, or None if no content is found.
    """
    result= re.findall(r'<<(.*?)>>', text)
    return result if result else None

if __name__ == "__main__":
    text= "Hola, la respuesta es <<B>>"
    answer = extract_answer(text)
    print(answer)  # ['B']