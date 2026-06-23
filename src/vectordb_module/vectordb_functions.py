from src.utils.file_functions import check_foder_exists

# from chromadb import PersistentClient
import dotenv
from typing import Literal
from langchain_openai import OpenAIEmbeddings
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
import os


# Load the .env file
dotenv.load_dotenv()

# Auxiliar functions
def embedding_select(emb:Literal['OpenAI-large',
                                 'OpenAI-small',
                                 'HuggingFace']
                     ) -> OpenAIEmbeddings|HuggingFaceEmbeddings:
    """
    Selects an embedding function based on the input string.

    Args:
        emb (Literal['OpenAI','HuggingFace']): The type of embeddings to use

    Returns:
        OpenAIEmbeddings|HuggingFaceEmbeddings: The selected embedding function
    """
    if emb in ['OpenAI-large', 'OpenAI-small']:
        if emb == 'OpenAI-large':
            return OpenAIEmbeddings(model='text-embedding-3-large', api_key=os.getenv("OPENAI_API_KEY"))
        elif emb == 'OpenAI-small':
            return OpenAIEmbeddings(model='text-embedding-3-small', api_key=os.getenv("OPENAI_API_KEY"))
    elif emb == 'HuggingFace':
        return HuggingFaceEmbeddings(
                model_name="BAAI/bge-small-en-v1.5",  # Otra opcion: "sentence-transformers/all-MiniLM-l6-v2" + ligero y rapido, menor calidad/precision.
                model_kwargs={'device':'cpu'}, # Usar CPU para el embedding (para uso de gpu dependera del dispositivo)
                encode_kwargs={'normalize_embeddings': True} # Ni idea que hace tecnicamente, pero se recomendaba en la documentacion xp
                )
    else:
        raise ValueError(f"Invalid embedding type: {emb}")


# -- Chroma Vector DB Managment -- 

# -- Reading a VectorDB --
## To get a Chroma vector store as a variable
def load_vectorstore(db_dir:str, 
                     emb:Literal['OpenAI-large',
                                 'OpenAI-small',
                                 'HuggingFace']
                                 |None = None
                     ) -> Chroma:
    """
    Reads a Chroma vector store from the given directory.

    Args:
        emb (Literal['OpenAI','HuggingFace']): The type of embeddings to use
        db_dir (str): The path to the directory containing the vector store

    Returns:
        Chroma: The loaded vector store
    """
    CHROMA_PATH = ".vstore/"+db_dir
    db = Chroma(persist_directory=CHROMA_PATH, 
                embedding_function=embedding_select(emb) if emb else None)
    return db

## To read a container of documents
def get_documents_from_vectorstore(db_dir:str) -> dict:
    """
    Reads a list of documents from a Chroma vector store in the given directory.
    """
    return load_vectorstore(db_dir).get()
    #TODO: Implementar esto para asignar metadatos

# -- Creating a VectorDB from files --
def index_and_store(splitted_docs:list[Document], 
                    emb:Literal['OpenAI-large',
                                 'OpenAI-small',
                                 'HuggingFace'], 
                    output_dir:str
                    ) -> None:
    """
    Index the documents with the given embedding and store them in a Chroma vector store.
    
    Args:
        splitted_docs (list[Document]): A list of Document objects representing the document
        emb (Literal['OpenAI','HuggingFace']): The type of embeddings to use
        output_dir (str): The path to the output directory

    Returns:
        None
    """
    # clear the db first
    CHROMA_PATH = ".vstore/"+output_dir
    if check_foder_exists(CHROMA_PATH):
        raise FileExistsError('Output dir already exists.')
    # Create the vector store
    db = load_vectorstore(db_dir=output_dir, emb=emb)
    # index and store
    add_documents_to_vectorstore(db=db, docs=splitted_docs)
    print(f'Chroma VectorDB {output_dir} created succesfully in {CHROMA_PATH}')

# -- Modifying a VectorDB --
## Add documents
def add_documents_to_vectorstore(db:Chroma, 
                                 docs:list[Document]
                                 ) -> None:
    """
    Adds a list of documents to a Chroma vector store in the given directory.
    """
    while len(docs) > 500: # Chunking amount of files to avoid limits
        db.add_documents(documents=docs[:500])
        docs = docs[500:]
    db.add_documents(documents=docs)

## Delete a VectorDB
def delete_vectorstore(db_dir:str) -> None:
    """
    Deletes a Chroma vector store in the given directory.
    """
    load_vectorstore(db_dir).delete_collection()

# -- Functions over a VectorDB --
## Similarity search with score
def similarity_search(db:Chroma, 
                      k:int, 
                      query:str, 
                      return_score:bool = True, 
                      filter:dict[str,str]|None = None) -> list[tuple[Document, float]] | list[Document]:
    """
    Performs a similarity search in the vector store using the specified embedding and query.

    Args:
        db (Chroma): The vector store to search in (previously loaded).
        k (int): The number of top similar documents to retrieve.
        query: The query to search for similar documents. #TODO: Documentar
        return_score (bool, optional): If True, returns a list of tuples containing the documents and their similarity scores. If False, returns a list of documents. Defaults to True.

    Returns:
        list[tuple[Document, float]]: A list of tuples containing the documents and their similarity scores.
    """
    similarity_func = db.similarity_search_with_score if return_score else db.similarity_search
    return similarity_func(query=query, k=k, filter=filter)

## Get unique document titles on a vectorstore
def get_unique_documents(db:Chroma, as_list:bool = True) -> list[str]:
    docs = {metadata['title'] for metadata in db.get()['metadatas']}
    if as_list:
        docs = list(docs)
    return docs

# -- VectorDB comparison --
## Compare VectorDBs documents
def compare_vectorstores(db1:Chroma, 
                         db2:Chroma,
                         verbose:bool = True,
                         return_bool:bool = True
                         ) -> bool|None:
    #TODO: Documentar validacion
    docs_1 = get_unique_documents(db1, as_list=False)
    docs_2 = get_unique_documents(db2, as_list=False)
    are_equal = docs_1 == docs_2
    if verbose:
        if are_equal:
            print('VectorDBs are equal.')
        else:
            docs_1_not_in_2 = docs_1 - docs_2    
            docs_2_not_in_1 = docs_2 - docs_1
            docs_common = docs_1 & docs_2
            if docs_common:
                print('- Documents in both VectorDBs:')
                print(docs_common)
            if docs_1_not_in_2:
                print('- Documents in db1 but not in db2:')
                print(docs_1_not_in_2)
            if docs_2_not_in_1:
                print('- Documents in db2 but not in db1:')
                print(docs_2_not_in_1)
    if return_bool:
        return are_equal

# TESTING
if __name__ == '__main__':
    db1 = load_vectorstore('OpenStax-en-smallchunks-openai', 'OpenAI')
    db2 = load_vectorstore('test-smallchunks-openai')
    
    results = compare_vectorstores(db1, db2)
    print(results)