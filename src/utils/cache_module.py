from langchain_core.documents import Document

from src.utils.json_module import read_json, write_json
from src.utils.file_functions import check_file_exists, create_folder, get_readable_path

# -- Cache management functions --

# Cache folder checking
def check_cache_folder() -> None:
	"""
	Check if the cache folder exists and create it if it doesn't.
	"""
	if not check_file_exists('cache'):
		create_folder('cache')

# Cache creation
def create_cache_file(name:str, data=None) -> None:
	"""
	Create a cache file in the cache folder with the given name and data.

	If no data is given, an empty dictionary will be used.

	Args:
		name (str): The name of the cache file to create.
		data (dict): The data to store in the cache file. Defaults to an empty dict.
	"""
	if not data:
		data = {}
	write_json(data, 'cache/' + name)
	
# Cache reading
def read_cache_file(name:str) -> dict:
	"""
	Read the cache file with the given name and return its contents as a dictionary.

	If the cache file does not exist, a KeyError will be raised.

	Args:
		name (str): The name of the cache file to read.

	Returns:
		dict: The data stored in the cache file.

	Raises:
		KeyError: If the cache file does not exist.
	"""
	return read_json('cache/' + name + '.json')
	
# Getting cache data (or create it)
def get_cache(name:str) -> dict:
	"""
	Retrieve the cache data for a given cache file name.

	If the cache file does not exist, a new cache file is created.

	Args:
		name (str): The name of the cache file to retrieve.

	Returns:
		dict: The data stored in the cache file.
	"""
	check_cache_folder()
	if not check_cache_exists(name):
		create_cache_file(name)
	return read_cache_file(name)

# Uptading cache data
def update_cache_file(name:str, new_data) -> None:
	"""
	Update the cache file with the given name by overwriting it with new data.

	If the cache file does not exist, it will be created with the new data.

	Args:
		name (str): The name of the cache file to update.
		new_data: The new data to store in the cache file.
	"""
	create_cache_file(name, new_data)
	
# Checking cache existance
def check_cache_exists(name:str) -> bool:
	"""
	Check if a cache file with the given name exists in the cache directory.

	Args:
		name (str): The name of the cache file to check for existence.

	Returns:
		bool: True if the cache file exists, False otherwise.
	"""
	return check_file_exists('cache/' + name + '.json')

# -- Main Wrapper functions --

# Simple
def json_cache_function(function):
	# Dynamic Variables
	cache_name = locals()['function'].__name__ + '_cache'
	# Checking variable existance
	cache = get_cache(cache_name)
	# Wrapper
	def wrapper(*args, **kwargs):
		key = str(args) + str(kwargs)
		if key not in cache:
			cache[key] = function(*args, **kwargs)
			update_cache_file(cache_name, cache)
		return cache[key]
	return wrapper

# Document management
def document_cache_function(function):
	# Dynamic Variables
	function_name = locals()['function'].__name__
	cache_name = function_name + '_cache'
	# Checking variable existance
	cache = get_cache(cache_name)
	# Wrapper
	def wrapper(*args, **kwargs):
		if 'file_path' in kwargs:
			path = kwargs['file_path']
			kwargs['file_path'] = get_readable_path(path)
		if 'verbose' in kwargs:
			kwargs_output = {k: v for k, v in kwargs.items() if k != 'verbose'}
		else:
			kwargs_output = kwargs
		key = str(args) + str(kwargs_output)
		if key not in cache:
			try:
				docs = function(*args, **kwargs)
				cache[key] = [doc.model_dump() for doc in docs]
			except:
				raise
			else:
				update_cache_file(cache_name, cache)
			return docs
		else:
			print(function_name, ': Results found in cache. Retrieving from cache...')
			return [Document(**doc_dict) for doc_dict in cache[key]]
	return wrapper

def single_document_cache_function(function):
	# Dynamic Variables
	function_name = locals()['function'].__name__
	cache_name = function_name + '_cache'
	# Checking variable existance
	cache = get_cache(cache_name)
	# Wrapper
	def wrapper(*args, **kwargs):
		if 'file_path' in kwargs:
			path = kwargs['file_path']
			kwargs['file_path'] = get_readable_path(path)
		if 'verbose' in kwargs:
			kwargs_output = {k: v for k, v in kwargs.items() if k != 'verbose'}
		else:
			kwargs_output = kwargs
		key = str(args) + str(kwargs_output)
		if key not in cache:
			try:
				doc = function(*args, **kwargs)
				cache[key] = doc.model_dump()
			except:
				raise
			else:
				update_cache_file(cache_name, cache)
			return doc
		else:
			print(function_name, ': Results found in cache. Retrieving from cache...')
			return Document(**cache[key])
	return wrapper