import json
from typing import Generator

def read_json(file_path) -> dict|list[dict]:
    """Reads a JSON file and returns its content as a dictionary or list of dictionaries."""
    with open(file_path, 'r', encoding='utf-8') as file:
            return json.load(file)

def read_jsonl(file_path) -> dict|list[dict]:
    """Reads a JSON Lines file and returns its content as a dictionary or list of dictionaries."""
    with open(file_path, 'r', encoding='utf-8') as file:
        return [json.loads(line) for line in file.readlines()]
    
def read_json_file(file_path) -> dict|list[dict]:
    """Reads a JSON or JSONL file and returns its content as a dictionary or list of dictionaries."""
    if file_path.endswith('.json'):
        return read_json(file_path)
    elif file_path.endswith('.jsonl'):
        return read_jsonl(file_path)
    else:
         raise ValueError("Format file unsupported. File_path must end with .json or .jsonl")
    
def read_jsonl_by_lines(file_path:str) -> Generator[dict, None, None]:
    """Reads a JSON Lines file line by line and returns its content as a generator of dictionaries.
    
    Args:
        file_path (str): The path to the JSON Lines file to read from.
    
    Yields:
        dict: A dictionary representing the loaded JSON object from the current line.
    """
    with open(file_path, 'r', encoding='utf-8') as file:
        for line in file.readlines():
            yield json.loads(line)

def write_jsonl(data:list[dict], output_path:str) -> None:
    """Writes a list of dictionaries to a JSON Lines file."""
    with open(output_path+'.jsonl', 'w', encoding='utf-8') as file:
        for item in data:
            file.write(json.dumps(item) + '\n')

def write_json(data:dict, output_path:str, indent:int=4) -> None:
    """Writes a dictionary to a JSON file."""
    with open(output_path+'.json', 'w', encoding='utf-8') as f:
	    json.dump(data, f, indent=indent, ensure_ascii=False)

if __name__ == "__main__":
    from pprint import pp
    for (i, dict) in enumerate(read_jsonl_by_lines('data/Pruebas/PAES-2025-M1-1.jsonl')):
        if dict['passage']:
            print(f' -- {i} --')
            print('PASSAGE:', end=' ')
            pp(dict['passage'])
            print('QUESTION:', end=' ')
            pp(dict['question'])