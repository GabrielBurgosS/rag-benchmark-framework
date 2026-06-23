import json
from typing import Literal

from langchain_community.document_loaders import PyPDFLoader, JSONLoader, TextLoader
from langchain_experimental.text_splitter import SemanticChunker
from langchain_core.documents import Document
from langchain_text_splitters import (
    RecursiveCharacterTextSplitter, 
    MarkdownTextSplitter,
    ExperimentalMarkdownSyntaxTextSplitter,
    RecursiveJsonSplitter
    )

from src.vectordb_module.vectordb_functions import embedding_select
from src.utils.cache_module import document_cache_function

# Load Functions
def load_json(file_path:str) -> JSONLoader:
    loader = JSONLoader(file_path,
                        jq_schema   =".",
                        json_lines  =file_path.endswith(".jsonl"),
                        text_content= False)
    return loader

@document_cache_function
def load_document(file_path:str) -> list[Document]:
    """
    Load a document from a given file path and return a list of Document objects
    
    Args:
        file_path (str): The path to the file to load. File_path must end with .pdf, .txt, .md, .json or .jsonl

    Returns:
        list[Document]: A list of Document objects representing the document

    [Langchain Documents documentation](https://python.langchain.com/docs/integrations/document_loaders/)
    """
    # Loader selection
    if file_path.endswith(".pdf"):
        loader = PyPDFLoader(file_path) # PyPDF for pdfs
    elif file_path.endswith(".md") or file_path.endswith(".txt"):
        loader = TextLoader(file_path, encoding="utf-8")    # TextLoader for txt and md
    elif file_path.endswith(".json") or file_path.endswith(".jsonl"):
        loader = load_json(file_path)   # JSONLoader for json and jsonl
    else:   # Unsupported formats
        raise ValueError("Format file unsupported. File_path must end with .pdf, .txt, .md, .json or .jsonl")
    return loader.load()


# Split functions
def get_text_from_documents(documents:list[Document]) -> str:
    """Get the full text from a list of documents"""
    return '\n'.join([document.page_content for document in documents])

def semantic_split(emb:Literal['OpenAI','HuggingFace']) -> SemanticChunker:
    """Configurates the semantic splitter with the selected embedding"""
    embedding = embedding_select(emb)
    return SemanticChunker(embeddings=embedding)    
    # TODO: The parameter sentence_split_regex could be useful to separate sentences

@document_cache_function
def split_documents(documents:list[Document],
                    config:Literal['simple', 'mdsimple','mdexp','json','semantic'] = 'simple', 
                    csize:int|None=None, 
                    coverlap:int|None=None
                    ) -> list[Document]:
    """
    Load a list of documents and returns a list of splitted documents.
    
    Args:
        documents (list[Document]): A list of Document objects representing the document
        csize (int): The size of the chunks
        coverlap (int): The overlap of the chunks
        config (Literal['Simple', 'Recursive', 'Markdown','RecJSON','SemanticEXP'], optional): The type of splitter to use. Defaults to 'Simple'.
            Note: Simple configuration must have csize and coverlap parameters
        
    Raises:
        ValueError: If config is 'simple' and csize or coverlap is None

    Returns:
        list[Document]: A list of Document objects representing the document

    [Langchain Splitters documentation](https://python.langchain.com/docs/concepts/text_splitters/)
    """
    # Configuration selection
    if config == 'simple':
        if csize==None or coverlap==None:
            raise ValueError("Exception: csize and coverlap parameters are required for Simple splitter")
        splitter = RecursiveCharacterTextSplitter(chunk_size=csize, chunk_overlap=coverlap, length_function=len)
        return splitter.split_documents(documents)
    elif config == 'mdsimple':
        splitter = MarkdownTextSplitter()
        return splitter.split_documents(documents)
    elif config == 'semantic':
        splitter = semantic_split('OpenAI')
        return splitter.split_documents(documents)
    if config == 'mdexp':
        splitter = ExperimentalMarkdownSyntaxTextSplitter()
        text = get_text_from_documents(documents)       # this splitter requires a string
        return splitter.split_text(text)
    elif config == 'json':
        splitter = RecursiveJsonSplitter()
        json_dict = json.loads(documents[0].page_content)   # this splitter requires a dict
        return splitter.create_documents(texts=[json_dict])
    else:   # Unsupported configurations
        raise ValueError(f"Invalid config: {config}")


# Testing functions (not recommended for other purposes)
def load_and_split(file_path:str, config:Literal['simple', 'mdsimple','mdexp','json','semantic'] = 'simple', csize:int|None=None, coverlap:int|None=None) -> list[Document]:
    """Load a document from a given file path and returns a list of splitted documents"""
    documents = load_document(file_path)
    return split_documents(documents, config=config, csize=csize, coverlap=coverlap)


# TESTING
if __name__ == '__main__':
    test_file_1 = 'data/sources/Statistics-WEB.pdf'

    # Test 1
    print('--- Test 1 ---')
    print(load_and_split(test_file_1, config='simple', csize=600, coverlap=200), '\n------------\n')