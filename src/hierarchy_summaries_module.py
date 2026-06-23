from langchain_core.documents import Document
from langchain_core.messages.ai import AIMessage
from typing import Literal

from src.chat_modules.chat_api_module import chat_api, chat_chain_creator
from src.vectordb_module.load_and_split import load_document
from src.utils.cache_module import document_cache_function, single_document_cache_function
from src.utils.time_and_date_module import Timer

# LLM summary generation
def generate_text_summary(page_text:str,
						 llm:Literal['llama-instant',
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
									 'gemini-2.5-pro'] = 'gemini-1.5-flash',
						 temperature:float = 0.3,
						 max_in_characters:int = 6000,
						 max_out_tokens:int|None = 600,
						 ) -> AIMessage:
	"""
	Generate a concise summary of a page.

	Args:
		page_text (str): Text content of the page
		llm (str): LLM to use for summarization. Defaults to 'llama-instant'.
		temperature (float): Temperature for the LLM. Defaults to 0.3.
		max_in_characters (int): Maximum input characters for the summary model. Defaults to 6000.
		max_out_tokens (int): Maximum output tokens for the summary model. Defaults to 600.

	Returns:
		AIMessage: Generated summary
	"""
	# Define the system prompt to instruct the summarization model
	system_prompt = '''You are an expert summarization system.
	Create a detailed summary of the provided text. 
	Focus on capturing the main topics, key information, and important facts.
	Your summary should be comprehensive enough to understand what the page contains
	but more concise than the original.'''
	if max_out_tokens:
		system_prompt+= f'\nThe summary should not exceed {max_out_tokens} tokens in the summary.'

	# Truncate input text if it exceeds the maximum token limit
	if len(page_text) > max_in_characters:
		truncated_text = page_text[:max_in_characters]  
	else:
		truncated_text = page_text

	# Make a request to the OpenAI API to generate the summary
	chat = chat_api(model_config=llm, 
					temperature=temperature, 
					max_tokens=max_out_tokens)
	messages = [('system', system_prompt),
				('human', '# Page content:\n{text}')]
	chain = chat_chain_creator(chat, messages=messages)
	response = chain.invoke({'text':truncated_text})
	
	# Return the generated summary content
	return response

# Document summary generation
@single_document_cache_function
def page_doc_summary(page_doc: Document,
					 llm:Literal['llama-instant',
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
					 			 'gemini-2.5-pro'] = 'gemini-1.5-flash',
					 temperature:float = 0.3,
					 max_in_characters:int = 6000,
					 max_out_tokens:int|None = None,
					 ) -> Document:
	"""
	Generate a summary for a document.

	Args:
		doc (Document): Document to summarize
		llm (str): LLM to use for summarization. Defaults to 'llama-instant'.
		temperature (float): Temperature for the LLM. Defaults to 0.3.
		max_in_characters (int): Maximum input characters for the summary model. Defaults to 6000.
		max_out_tokens (int): Maximum output tokens for the summary model. Defaults to 600.

	Returns:
		Document: Document with summary
	"""
	# LLM summary generation
	page_text = page_doc.page_content
	response = generate_text_summary(page_text=page_text,
									 llm=llm,
									 temperature=temperature,
									 max_in_characters=max_in_characters,
									 max_out_tokens=max_out_tokens)

	# Create summary metadata
	summary_metadata = page_doc.metadata.copy()
	summary_metadata.update(response.usage_metadata) # update with AIMessage metdata
	summary_metadata.update({'is_summary': True, 
							'llm_model': llm,
							'temperature': temperature,
							'max_in_characters': max_in_characters,
							'max_out_tokens': max_out_tokens,}) # Update with summary generation data

	# Adding token details if exists
	if 'input_token_details' in response.usage_metadata:
		input_token_details = {'inp_tok_details-'+k:v for k,v in response.usage_metadata['input_token_details'].items()} # dict comprehension of metadata
		summary_metadata.pop('input_token_details', None) # pop original data in dict format
		summary_metadata.update(input_token_details) # update new data as keys: value comprehension
	if 'output_token_details' in response.usage_metadata:
		output_token_details = {'out_tok_details-'+k:v for k,v in response.usage_metadata['output_token_details'].items()} # same as input
		summary_metadata.pop('output_token_details', None)
		summary_metadata.update(output_token_details)

	# Document Generation
	summary_text = response.content
	summary_doc = Document(page_content=summary_text, 
						 	metadata=summary_metadata)

	# Return summary document
	return summary_doc

# Full per page document summaries
@document_cache_function
def load_and_generate_page_summaries(file_path:str,
									 llm:Literal['llama-instant',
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
									 			 'gemini-2.5-pro'] = 'gemini-1.5-flash',
									 temperature:float = 0.3,
									 max_in_characters:int = 6000,
									 max_out_tokens:int|None = None,
									 verbose:bool=False
									 ) -> list[Document]:
	"""
	Load a document and generate summaries for each page using the given LLM.

	Args:
		file_path (str): Path to the PDF file
		llm (str): LLM to use for summarization. Defaults to 'llama-instant'.
		temperature (float): Temperature for the LLM. Defaults to 0.3.
		max_in_characters (int): Maximum input characters for the summary model. Defaults to 6000.
		max_out_tokens (int): Maximum output tokens for the summary model. Defaults to 600.
		verbose (bool): Print messages about the summarization process. Defaults to False.
x
	Returns:
		list[Document]: A list of Document objects representing the summaries for each page.
	"""
	# Extract pages
	print(f'Loading {file_path} document...') if verbose else None
	document_pages = load_document(file_path=file_path)
	
	# Create summaries for each page
	print('Generating page summaries...') if verbose else None
	print('Summarizing pages...') if verbose else None
	summaries = []
	timer = Timer()
	for i, page in enumerate(document_pages):
		try:
			sum_doc = page_doc_summary(page_doc=page,
									   llm=llm,
									   temperature=temperature,
									   max_in_characters=max_in_characters,
									   max_out_tokens=max_out_tokens)
			# Append the summary text and metadata to the summaries list
			summaries.append(sum_doc)
		except:
			# Error in the process
			print(f'Error en página {i}')
			raise
		else:
			# Success
			print(f'Summarized page {i+1}/{len(document_pages)}') if (i % 10 == 0) and verbose else None
	print(f'{len(summaries)} summaries generated.')
	# Returning the result container
	time = timer.stop()
	print(f'Time in generating summaries: {time/60:.2f} min')
	print(f' -> {time/len(document_pages):.2f} sec/page')
	return summaries

if __name__ == '__main__':
	file_path = 'data/sources/test1.pdf'

	# Generate summaries
	summaries = load_and_generate_page_summaries(file_path=file_path,
												 llm='gpt-4o-mini',
												 temperature=0.3,
												 max_in_characters=6000,
												 max_out_tokens=600,
												 verbose=True)