from pprint import pp
from typing import Literal

from langchain_core.documents import Document

from src.hierarchy_summaries_module import load_and_generate_page_summaries
from src.ui.ui_functions import yesorno
from src.utils.file_functions import (get_files_from_glob_path, 
									  display_folder_content, 
									  get_filename_from_path, 
									  get_readable_path)
from src.utils.pbar_module import SimplePbar
from src.vectordb_module.vectordb_functions import index_and_store, add_documents_to_vectorstore, load_vectorstore, delete_vectorstore
from src.vectordb_module.load_and_split import load_document, split_documents



sources_dir = 'data/sources' # Sources directory

# TODO: cache the splitted docs in memory

# Core functions
def generate_vectordb_from_file(file_path:str, # file
								splitter_config:Literal['simple', 'mdsimple','mdexp','json','semantic'], # splitter
								splitter_csize:int|None,
								splitter_coverlap:int|None,
								emb:Literal['OpenAI-large',
											'OpenAI-small'
											'HuggingFace'], # embedding
								output_dir:str
								) -> None:
	"""
	Generate a VectorStore from a given file using the specified splitter and embedding
	config.

	Args:
		file_path (str): The path to the file to load.
		splitter_config (Literal['simple', 'mdsimple','mdexp','json','semantic']): The type of splitter to use.
		splitter_csize (int|None): The size of the chunks. If None, the default size is used.
		splitter_coverlap (int|None): The overlap of the chunks. If None, the default overlap is used.
		emb (Literal['OpenAI','HuggingFace']): The type of embeddings to use.
		output_dir (str): The path to the output directory.
	"""
	# Launching message
	print('-- Generating VectorStore --')
	print(f' - File      : {file_path.split("/")[-1]}')
	print(f' - Splitter  : {splitter_config}')
	print(f' - Embedding : {emb}')
	print(f' - Output dir: {output_dir}')
	try:
		# Process
		pbar = SimplePbar(total=3, descr='Loading documents...')
		doc = load_document(file_path=file_path)      # loader
		pbar.update(desc='Splitting document...')
		splitted_doc = split_documents(documents=doc, 
									   config=splitter_config, 
									   csize=splitter_csize, 
									   coverlap=splitter_coverlap)     # splitter
		pbar.update(desc='Indexing and storing documents...')
		index_and_store(splitted_docs=splitted_doc, 
						emb=emb, 
						output_dir=output_dir)     # VectorStore
	except:
		# Exception
		pbar.set_description('ERROR')
		pbar.close()
		print(f'-- Error generating VectorStore --')
		print(f'INTERRUPTING PROCESS')
		raise
	else:
		# Success message
		pbar.update(desc='DONE')
		pbar.close()
		print(f'-- VectorStore processed successfully -- ')
		print(f'-- VectorStore saved in .vstore/{output_dir}. --')

def add_file_to_vectordb(file_path:str, # file
						 splitter_config:Literal['simple', 'mdsimple','mdexp','json','semantic'], # splitter
						 splitter_csize:int|None,
						 splitter_coverlap:int|None,
						 emb:Literal['OpenAI-large',
									 'OpenAI-small'
									 'HuggingFace'], # embedding
						 output_dir:str) -> None:
	"""
	Adds a document to an existing VectorStore in the given directory.
	
	This function is similar to generate_vectordb_from_file, but it does not create a new VectorStore. Instead, it adds the document to an existing VectorStore.
	
	Args:
		file_path (str): Path to the document to add to the VectorStore.
		splitter_config (Literal['simple', 'mdsimple','mdexp','json','semantic']): Splitter configuration.
		splitter_csize (int|None): Splitter chunk size.
		splitter_coverlap (int|None): Splitter chunk overlap.
		emb (Literal['OpenAI','HuggingFace']): Embedding type.
		output_dir (str): Directory where the VectorStore is located.
	"""
	print('-- Adding file to VectorStore --')
	print(f' - File      : {file_path.split("/")[-1]}')	
	print(f' - Splitter  : {splitter_config}')
	print(f' - Embedding : {emb}')
	print(f' - VectorDB: {output_dir}')
	try:
		pbar = SimplePbar(total=3, descr='Loading document...')
		doc = load_document(file_path=file_path)      # loader
		pbar.update(desc='Splitting document...')
		splitted_doc = split_documents(documents=doc, 
									   config=splitter_config, 
									   csize=splitter_csize, 
									   coverlap=splitter_coverlap)     # splitter
		pbar.update(desc='Indexing and storing documents...')
		add_documents_to_vectorstore(db_dir=output_dir,
									 emb=emb,
									 docs=splitted_doc)     # Document addition
	except:
		# Exception
		pbar.set_description('ERROR')
		pbar.close()
		print(f'-- Error adding file to VectorStore --')
		print(f'INTERRUPTING PROCESS')
		raise
	else:
		# Success message
		pbar.update(desc='DONE')
		pbar.close()
		print(f'-- File added to VectorStore successfully -- ')

def generate_vectordb_from_multiple_files(file_paths:list[str], # files
										  splitter_config:Literal['simple', 'mdsimple','mdexp','json','semantic'], # splitter
										  splitter_csize:int|None,
										  splitter_coverlap:int|None,
										  emb:Literal['OpenAI-large',
													  'OpenAI-small'
													  'HuggingFace'], # embedding
										  output_dir:str) -> None:
	"""
	Generates a VectorStore from multiple files.

	This function takes a list of files, splits each document using the given
	splitter configuration, generates embeddings for each chunk using the given
	embedding type, and stores them in a VectorStore in the given directory.

	Args:
		file_paths (list[str]): List of paths to the files to add to the VectorStore.
		splitter_config (Literal['simple', 'mdsimple','mdexp','json','semantic']): Splitter configuration.
		splitter_csize (int|None): Splitter chunk size.
		splitter_coverlap (int|None): Splitter chunk overlap.
		emb (Literal['OpenAI','HuggingFace']): Embedding type.
		output_dir (str): Directory where the VectorStore is located.
	"""
	print('-- Generating VectorStore --')
	print(f' - Files     : {[file.split("/")[-1] for file in file_paths]}')
	print(f' - Splitter  : {splitter_config}')
	print(f' - Embedding : {emb}')
	print(f' - Output dir: {output_dir}')
	try:
		print('Generating vectorstore...')
		vector_db = load_vectorstore(db_dir=output_dir, 
									 emb=emb)     # VectorStore
		print(f' -> Vectordb {output_dir} generated.')
		print('Adding files to vectordb...')
		pbar = SimplePbar(total=len(file_paths)*3, descr='Adding files...')
		for file in file_paths:
			filename = file.split('/')[-1]
			pbar.update(desc=f'Loading file {filename}...')
			doc = load_document(file_path=file)      # loader
			pbar.update(desc=f'Splitting file {filename}...')
			splitted_doc = split_documents(documents=doc, 
										   config=splitter_config, 
										   csize=splitter_csize, 
										   coverlap=splitter_coverlap)     # splitter
			pbar.update(desc=f'Indexing and storing file {filename}...')
			add_documents_to_vectorstore(vector_db,
										 emb=emb,
										 docs=splitted_doc)     # Document addition
	except:
		# Exception
		pbar.close()
		print(f'-- Error generating VectorStore --')
		print(f'INTERRUPTING PROCESS')
		raise
	else:
		# Success message
		pbar.update(desc='DONE')
		pbar.close()
		print(f'-- VectorStore processed successfully -- ')
		print(f'-- VectorStore saved in .vstore/{output_dir}. --')

def delete_vectorstore(output_dir:str) -> None:
	"""
	Deletes a VectorStore in the given directory.

	Args:
		output_dir (str): The directory where the VectorStore is located.
	"""
	print(f'-- Deleting VectorStore {output_dir} --')
	delete_vectorstore(output_dir)
	print(f'-- VectorStore {output_dir} deleted successfully --')
	
def splitter_configurations(config:Literal['Simple - small chunks', 
										   'Simple - big chunks',
										   'Simple - bigger chunks']
							) -> tuple[str, int, int]:
	if config == 'Simple - small chunks':
		return ('simple', 512, 128)
	elif config == 'Simple - big chunks':
		return ('simple', 1024, 256)
	elif config == 'Simple - bigger chunks':
		return ('simple', 1800,450)
	else:
		raise Exception('Invalid splitter configuration.')

def generate_vector_db(file_path:str|list[str],
					   folder_files:bool, # extract files from folder
					   splitter_config:Literal['simple', 'mdsimple','mdexp','json','semantic'], # splitter
					   splitter_csize:int|None,
					   splitter_coverlap:int|None,
					   emb:Literal['OpenAI-large',
								   'OpenAI-small'
								   'HuggingFace'], # embedding
					   output_dir:str):
	if folder_files:
		if not isinstance(file_path, str):
			raise Exception('If folder_files is True, file_path must be a string.')
		file_paths = get_files_from_glob_path(file_path+'/*')
		generate_vectordb_from_multiple_files(file_paths=file_paths,
											  splitter_config=splitter_config,
											  splitter_csize=splitter_csize,
											  splitter_coverlap=splitter_coverlap,
											  emb=emb,
											  output_dir=output_dir)
	else:
		if isinstance(file_path, list):
			generate_vectordb_from_multiple_files(file_paths=file_path,
												  splitter_config=splitter_config,
												  splitter_csize=splitter_csize,
												  splitter_coverlap=splitter_coverlap,
												  emb=emb,
												  output_dir=output_dir)
		else:	
			generate_vectordb_from_file(file_path=file_path,
										splitter_config=splitter_config,
										splitter_csize=splitter_csize,
										splitter_coverlap=splitter_coverlap,
										emb=emb,
										output_dir=output_dir)


# -- For hierarchical indices --
def generate_summaries_vector_db(file_path:str|list[str], 
								 folder_files:bool, # extract files from folder
								 output_dir:str,
								 emb:Literal['OpenAI-large',
											 'OpenAI-small'
											 'HuggingFace'], # embedding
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
											 'gemini-2.5-pro'] ='gemini-1.5-flash',
								 temperature:float = 0.3,
								 max_in_characters:int = 6000,
								 max_out_tokens:int = 600,
								 ) -> None:
	# File paths to process
	if folder_files:
		if not isinstance(file_path, str):
			raise Exception('If folder_files is True, file_path must be a string.')
		file_paths = get_files_from_glob_path(file_path+'/*')
	else:
		if isinstance(file_path, list):
			file_paths = file_path
		else:
			file_paths = [file_path]

	# Generate VectorStore
	print('-- Generating Summaries VectorStore --')
	print(f' - Files             :  {[file.split("/")[-1] for file in file_paths]}')
	print(f' - LLM Model         :  {llm} - temp: {temperature}')
	print(f' - Max in characters :  {max_in_characters}')
	print(f' - Max out tokens    :  {max_out_tokens}')
	try:
		print('Generating summaries vectorstore...')
		vector_db = load_vectorstore(db_dir=output_dir, 
									 emb=emb)     # VectorStore
		print(f' -> Vectordb {output_dir} generated.')
		print('Adding files to vectordb...')
		for i,file in enumerate(file_paths):
			filepath = get_readable_path(file)
			filename = get_filename_from_path(file)
			print(f'Generating Summaries from {filename}...')
			summaries = load_and_generate_page_summaries(file_path=filepath,
														 llm=llm,
														 temperature=temperature,
														 max_in_characters=max_in_characters,
														 max_out_tokens=max_out_tokens,
														 verbose=True)
			print(f'Indexing and storing file {filename}...')
			add_documents_to_vectorstore(db = vector_db,
										 docs = summaries)     # Document addition
			print(f'File {filename} added to vectordb. ({i+1}/{len(file_paths)})')
	except:
		# Exception
		print(f'-- Error generating VectorStore --')
		print(f'INTERRUPTING PROCESS')
		raise
	else:
		# Success message
		print(f'-- VectorStore processed successfully -- ')
		print(f'-- VectorStore saved in .vstore/{output_dir}. --')


# Main
if __name__ == '__main__':
	# User Parameters
	is_summary_vector_db:bool = False ## In case of a summary vector_db change it to true
	## If False: Focus on splitter configuration
	## If True: Focus on summary VectorDB configuration

	# - File Selection
	file:str|list[str] =  'openstax-en/ContemporaryMathematics-WEB.pdf' # Source selection: Could be a file, a list of files, or a folder
	folder_dir:bool = False # True: Select a folder; False: Select file

	# - Embedding
	embedding:Literal['OpenAI-large', 'OpenAI-small', 'HuggingFace'] = 'HuggingFace' # Embedding selection: OpenAI or HuggingFace

	# - Splitter Configuration (if is_summary_vector_db is False)
	splitter_configuration:Literal['Simple - small chunks', 
								   'Simple - big chunks', 
								   'Simple - bigger chunks', 
								   'Markdown Headers'] = 'Simple - big chunks'

	# - Summary VectorDB Configuration (if is_summary_vector_db is True)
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
				'gemini-2.5-pro'] = 'gpt-4o-mini'
	temperature:float = 0.3
	max_in_characters:int = 6000
	max_out_tokens:int = 600

	# - Output
	if is_summary_vector_db:
		output_dir:str = f'contemporary_mathematics-summ-{llm}_{temperature}-{embedding}-max_in{max_in_characters}-out{max_out_tokens}-{splitter_configuration}' # Output directory name for the summary VectorStore
	else:
		output_dir:str = f'contemporary_mathematics-{llm}_{temperature}-{embedding}-{splitter_configuration}' # Output directory name for the VectorStore
	
	## Optional parameter
	display_files_mode:bool = False # To check files before generating the VectorStore, True: Only display files and exit; False: Execute the pipeline normally
	pass_confirmation:bool = False # To pass the security confirmation message - MODIFY WITH CAUTION
	
	# - - - - - - - - - - - - #

	# Creation Pipeline
	# - Do not modify!
	print('---- VectorStore Creator ----')
	## Folder display
	if folder_dir and display_files_mode:
		print('==ONLY DISPLAY FILES MODE==')
		display_folder_content(sources_dir+'/' + file)
		print('---- END ----')
		exit()
	## Display
	print('This is a script to create a VectorStore from a file, group of files or a folder.')
	print()
	print('You choose ', end='')
	if not is_summary_vector_db:
		print('- SIMPLE VECTORDB -')
		print('The following parameters will be used:')
		print(f' - Source file: {file}')
		print(f' - Embedding: {embedding}')
		print(f' - Output directory name: {output_dir}')
		print(f' - Splitter configuration: {splitter_configuration}')
		print()
		if not pass_confirmation:
			if not yesorno(f'Do you want to continue (and create the {output_dir} vectorstore)?'):
				print('Exiting...')
				print('---- End ----')
				exit()
		print('Creating VectorStore...')
		try:
			file_path = sources_dir + '/' + file
			splitter_config, splitter_csize, splitter_coverlap = splitter_configurations(splitter_configuration)
			generate_vector_db(file_path=file_path,
							folder_files=folder_dir,
							splitter_config=splitter_config,
							splitter_csize=splitter_csize,
							splitter_coverlap=splitter_coverlap,
							emb=embedding,
							output_dir=output_dir)
		except:
			print('Error creating VectorStore.')
			raise
		else:
			print('VectorStore created.')
			print('- Saved in: ' + output_dir)
		finally:
			print('---- End ----')
	else:
		print('- SUMMARY VECTORDB -')
		print('The following parameters will be used:')
		print(f' - Source file: {file}')
		print(f' - Embedding: {embedding}')
		print(f' - LLM Model: {llm} (temperature: {temperature})')
		print(f' - Max in characters: {max_in_characters}')
		print(f' - Max out tokens: {max_out_tokens}')
		print()
		if not pass_confirmation:
			if not yesorno(f'Do you want to continue (and create the {output_dir} vectorstore)?'):
				print('Exiting...')
				print('---- End ----')
				exit()
		print('Creating VectorStore...')
		try:
			file_path = sources_dir + '/' + file
			generate_summaries_vector_db(file_path=file_path,
										 folder_files=folder_dir,
										 emb=embedding,
										 llm=llm,
										 temperature=temperature,
										 max_in_characters=max_in_characters,
										 max_out_tokens=max_out_tokens,
										 output_dir=output_dir)
		except:
			print('Error creating summaries VectorStore.')
			raise
		else:
			print('VectorStore created.')
			print('- Saved in: ' + output_dir)
		finally:
			print('---- End ----')
	## Vectorstore generation
	
