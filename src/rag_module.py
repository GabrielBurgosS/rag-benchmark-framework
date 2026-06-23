from pydantic import BaseModel, Field
from typing import Literal

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_openai import ChatOpenAI
from langchain_groq import ChatGroq
from langchain_google_genai import ChatGoogleGenerativeAI

from src.vectordb_module.vectordb_functions import similarity_search, compare_vectorstores
from src.chat_modules.chat_api_module import chat_api, chat_chain_creator

# --- Container classes for the RAG output ---

##  -- Singular Rag Outputs of retrieved Documents -- 
### Simple
class SimpleRag_SingleOutput(BaseModel):
	document:Document = Field(description='Document Retrieved')
	score:float = Field(description='Relevance Score (Depending on type)')
### Reranking
class RerankingRag_SingleOutput(BaseModel):
	document:Document = Field(float, description='Document Retrieved')
	final_score:float = Field(float, description='Relevance Score (Depending on type)')
	first_score:float = Field(float, description='Relevance Score (Depending on type)')
	token_usage:dict = Field(dict, description='Token Usage details')
### Hierarchical Indices
class HierarchicalRag_SingleOutput(BaseModel):
	document:Document = Field(description='Document Retrieved')
	summary:Document = Field(description='Summary')
	score:float = Field(description='Relevance Score (Depending on type)')
	summary_score:float = Field(description='Relevance Score (Depending on type)')

##  -- Full Rag Outputs -- 
### Common
class RagOutput(BaseModel):
	rag_type:Literal['simple', 'reranking', 'hierarchical'] = Field(description='Type of RAG')

	def get_context_text_list(self) -> list[str]:
		"""Returns a list of context texts from the retrieved documents."""
		return [result.document.page_content for result in self.context_results]
	
	def get_context_as_text(self) -> str:
		text = ''
		for i, result in enumerate(self.context_results, start = 1):
			text+= f'{i}- \n{result.document.page_content}\n'
		return text
	
### Simple
class SimpleRagOutput(RagOutput):
	rag_type:Literal['simple', 'reranking', 'hierarchical'] = Field('simple', description='Type of RAG')
	k:int = Field(description='Number of documents retrieved')
	context_results:list[SimpleRag_SingleOutput] = Field(description='Documents retrieved')
### Reranking
class RerankingRagOutput(RagOutput):
	rag_type:Literal['simple', 'reranking', 'hierarchical'] = Field('reranking', description='Type of RAG')
	k:int = Field(description='Number of documents retrieved')
	top_k:int = Field(description='Number of documents to rerank')
	context_results:list[RerankingRag_SingleOutput] = Field(description='Documents retrieved')
	non_relevant_documents:list[RerankingRag_SingleOutput] = Field(description='Documents not retrieved')
### Hierarchical Indices
class HierarchicalRagOutput(RagOutput):
	rag_type:Literal['simple', 'reranking', 'hierarchical'] = Field('hierarchical', description='Type of RAG')
	k:int = Field(description='Number of documents retrieved')
	k_summaries:int = Field(description='Number of summaries retrieved')
	summary_results:list[SimpleRag_SingleOutput] = Field(description='Summaries Retrieved')
	context_results:list[SimpleRag_SingleOutput] = Field(description='Detailed documents retrieved')

# --- RAG Functions ---

## -- Simple RAG --
def simple_rag(db:Chroma, 
			   query:str, 
			   k:int = 3,
			   filter_criteria:dict|None = None
			   ) -> SimpleRagOutput:
	"""
	Performs a simple RAG query on the given vectordb.

	Args:
		vectordb (Chroma): The vector database to query.
		query (str): The query to perform.
		k (int, optional): The number of documents to retrieve. Defaults to 3.

	Returns:
		SimpleRagOutput: A SimpleRagOutput object containing the results of the query.
	"""
	# Similarity search
	results = similarity_search(db=db, query=query, k=k, filter=filter_criteria)
	# Output Generation
	output_results = []
	for result in results:
		output_results.append(SimpleRag_SingleOutput(document=result[0], score=result[1]))
	return SimpleRagOutput(rag_type='simple',
						   k=k,
						   context_results=output_results)
	

## -- Reranking Rag --

### Reranking Function using LLM
def rerank_documents_with_llm(rag_result: list[SimpleRag_SingleOutput],
							  query: str,
							  chat:ChatOpenAI|ChatGroq|ChatGoogleGenerativeAI,
							  ) -> list[RerankingRag_SingleOutput]:
	"""
	Reranks a list of documents using a LLM relevance scoring.

	Args:
		rag_result (list[SimpleRag_SingleOutput]): The list of documents to rerank.
		query (str): The query to evaluate the relevance with.
		llm (Literal['llama-instant', 'llama-versatile', 'gemma', 'gpt-4o-mini', 'gpt-4-turbo', 'o4-mini', 'gemini-1.5-flash', 'gemini-2.0-flash', 'gemini-2.5-flash', 'gemini-2.5-pro']): The LLM to use for scoring.
		temperature (int, optional): The temperature to use for the LLM. Defaults to 0.3.

	Returns:
		list[RerankingRag_SingleOutput]: A list of RerankingRag_SingleOutput objects containing the reranked documents.
	"""
	# Prompts
	## System prompt
	system_prompt = '''You are an expert at evaluating document relevance for search queries.
Your task is to rate documents on a scale from 0 to 10 based on how well they answer the given query.

Guidelines:
- Score 0-2: Document is completely irrelevant
- Score 3-5: Document has some relevant information but doesn't directly answer the query
- Score 6-8: Document is relevant and partially answers the query
- Score 9-10: Document is highly relevant and directly answers the query

You MUST respond with ONLY a single integer score between 0 and 10. Do not include ANY other text.'''
	## User Prompt
	user_prompt = '''Query: {query}

Document:
{doc_content}

Rate this document's relevance to the query on a scale from 0 to 10:'''

	## Chain creation
	llm_chain = chat_chain_creator(chat, messages=[('system',system_prompt),('human',user_prompt)])

	# Rerank Pipeline
	results = []
	for i,result in enumerate(rag_result):
		doc = result.document
		response = llm_chain.invoke({'query':query, 'doc_content':doc.page_content})
		results.append(RerankingRag_SingleOutput(document=doc, 
												 final_score=int(response.content), 
												 first_score=result.score,
												 token_usage=response.usage_metadata
												 ))
	return results

### Reranking RAG Full Process
def rerankingllm_rag(db:Chroma,
					 query:str,
					 chat:ChatOpenAI|ChatGroq|ChatGoogleGenerativeAI,
					 k:int = 20,
					 top_k:int = 5,
					 ) -> RerankingRagOutput:
	"""
	Performs a simple RAG context search in the vector store using the specified db and query and then a reranking using a LLM.

	Args:
		db (Chroma): The vector store to search in (previously loaded).
		k (int): The number of top similar documents to retrieve.
		query (str): The query to search for similar documents.
		top_k (int): The number of top similar documents to rerank.

	Returns:
		RagOutput: A RagOutput object containing the main info of the documents and their similarity scores.
	"""
	# First: Simple RAG
	first_result = simple_rag(db=db, 
						   	  k=k, 
						   	  query=query)
	# Second: Rerank Documents
	second_result = rerank_documents_with_llm(rag_result=first_result.context_results, 
											  query=query, 
											  chat=chat)
	# Sort by score
	docs = sorted(second_result, key=lambda x: x.final_score, reverse=True)
	relevant_docs = docs[:top_k]
	irrelevant_docs = docs[top_k:]

	return RerankingRagOutput(rag_type='reranking',
							  k=k,
							  top_k=top_k,
							  context_results=relevant_docs,
							  non_relevant_documents=irrelevant_docs)

## -- Hierarchy Rag --
def hirarchy_indices_rag(detailed_db:Chroma,
						 summary_db:Chroma,
						 query:str,
						 k_pages:int = 10,
						 k_chunks:int = 5
						 ) -> HierarchicalRagOutput:
	# Checking document match
	if not compare_vectorstores(detailed_db, summary_db, verbose=False, return_bool=True):
		raise ValueError('The two vector stores do not have the same documents')
	
	# First: Retrieve relevant summaries
	summary_results = simple_rag(db=summary_db,
							     k=k_pages, 
								 query=query)
	summary_docs = summary_results.context_results

	# Second: Collect pages from relevant summaries
	relevant_pages = [(result.document.metadata['title'], result.document.metadata['page']) for result in summary_docs]

	## Filter criteria
	filter_criteria = {
		"$or": [
		{"$and": [{"title": {"$eq": title}}, {"page": {"$eq": page}}]} 
		for title, page in relevant_pages
	]
	}

	# Third: Retrieve detailed chunks from relevant pages
	detailed_chunks = simple_rag(db=detailed_db, 
							  	 k=k_chunks, 
							  	 query=query, 
							  	 filter_criteria=filter_criteria).context_results
	# Output
	return HierarchicalRagOutput(rag_type='hierarchical',
								 k=k_chunks,
								 k_summaries=k_pages,
								 summary_results=summary_docs,
								 context_results=detailed_chunks)
		
	

if __name__ == "__main__":
	from src.vectordb_module.vectordb_functions import load_vectorstore
	from src.chat_modules.chat_api_module import chat_api
	chat = chat_api('llama-instant', 0.3)
	db = load_vectorstore('contemporary_mathematics-summ-gpt-4o-mini_0.3-OpenAI-large-max_in6000-out600', 'OpenAI-large')
	context = rerankingllm_rag_context(db, 'División entera', k=10, top_k=3, chat=chat)
	print(context)
	print(context.get_context_as_text())