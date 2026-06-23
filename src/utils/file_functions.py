from glob import glob
from pprint import pp
import os
import shutil

# Path functions
def get_clean_path(path:str) -> str:
    """Returns a clean path (removes trailing slashes)"""
    return os.path.relpath(path, os.path.dirname('main.py'))

def get_readable_path(path:str) -> str:
    """Returns a readable path (replaces backslashes with forward slashes)"""
    return get_clean_path(path).replace('\\' , '/')

def get_filename_from_path(path:str) -> str:
    """Returns the filename from a given path"""
    return os.path.split(path)[-1]

def get_every_file_from_path(path:str) -> list[str]:
    """Returns a list of every file in a given path"""
    return glob(path+'/*')

def get_files_from_glob_path(path:str) -> list[str]:
    """Returns a list of every file in a given path"""
    return glob(path)

# Directory checking
def check_and_delete_folder(dir_path:str) -> None:
    """Checks if a directory exists and deletes it if it does."""
    if os.path.exists(dir_path):
        print(f' - directory {dir_path} exists, removing...')
        shutil.rmtree(dir_path)
    #TODO: This function has a bug that do not let me delete the folder because 'its being used'.
    #NOTE: It's currently not being used.

def check_foder_exists(dir_path:str) -> bool:
    """Checks if a directory exists."""
    return check_file_exists(dir_path)

def check_file_exists(filepath:str) -> bool:
    """Checks if a file exists."""
    return os.path.exists(filepath)

def isdir(path:str) -> bool:
    """Returns True if path is an existing directory."""
    return os.path.isdir(path)

# Display features
def display_folder_content(folder_path:str) -> None:
    """Displays the content of a folder including its path and files."""
    print('- Folder:', folder_path)
    print('- Files:')
    pp(get_files_from_glob_path(folder_path+'/*'))
    print('-- END --')

# Directory management
def create_folder(folder_path:str) -> None:
    """Creates a folder if it doesn't exist."""
    if not os.path.exists(folder_path):
        os.makedirs(folder_path)

if __name__ == "__main__":
    print(get_clean_path('data/sources/openstax-en\\Algebra-and-Trigonometry-2e-WEB.pdf'))