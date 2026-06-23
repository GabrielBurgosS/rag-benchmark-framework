from pprint import pp

from src.utils.json_module import read_jsonl_by_lines, read_jsonl

# --- Reading functions ---

# Read a quiz from a JSON file
def read_quiz(quiz_name:str, allow_images:bool = False) -> list[dict]:
    """Reads a quiz from a structured JSON Lines file and returns its content as a dictionary.
    
    Args:
        quiz_name (str): The name of the quiz (without extension) located in the 'data/input/quizzes' folder.
        allow_images (bool, optional): Whether to allow questions with images. Defaults to False.

    Returns:
        list[dict]: The content of the JSON Lines file as a dictionary.
    """
    # Full path
    full_path = f'data/quizzes/{quiz_name}.jsonl'

    # Read
    ll = read_jsonl(full_path) # List of dictionaries from the JSON Lines file

    # Structure check
    if not isinstance(ll, list):
        raise ValueError("Quiz structure error: File does not contain a list of dictionaries")
    
    # Read
    if allow_images:
        return ll # Return the list
    else:
        # filter the questions with images
        return [question for question in ll if not check_images_in_question(question)]

# Read a quiz from a JSON Lines file, but yield it line by line
def read_quiz_by_lines(quiz_name:str):
    """Reads a quiz from a JSON Lines file and yields its content line by line."""
    yield from read_jsonl_by_lines(f'data/quizzes/{quiz_name}.jsonl')

# Read a subset of questions from a quiz
def read_quiz_subset_by_lines(quiz_name:str, start:int = 0, n:int = 1):
    """Reads a subset of questions from a quiz from a JSON Lines file and yields them line by line.
    
    Args:
        quiz_name (str): The name of the quiz (without extension) located in the 'data/input/quizzes' folder.
        start (int, optional): The index of the first question to include in the subset (inclusive). Defaults to 0.
        n (int, optional): The number of questions to include in the subset. Defaults to 1.
    """
    for i, dict in enumerate(read_quiz_by_lines(quiz_name)):
        if i >= start and i < start + n:
            yield dict
    return

# Image functions
def check_images_in_options(option_list:list) -> bool:
    """
    Checks if there are any options in the option_list that contain an image reference returning a boolean.
    """
    image_structure = '![](' # Image typical structure
    # Check
    for option in option_list:
        if image_structure in option:
            return True # Return True if the option contains an string with the image structure
    return False # Return False if no option contains the image structure

# Checks if there are any images in the question or its options
def check_images_in_question(line:dict, display:bool = False) -> bool:
    """Checks if there are any options in the question that contain an image reference returning a boolean.

    Args:
        line (dict): A single question from a quiz.
        display (bool, optional): Whether to print the options and image if an image is found. Defaults to False.

    Returns:
        bool: Whether the question or one of its options contain an image reference.
    """
    if line['others']['image'] or check_images_in_options(line['options']): # Check if the question or its options contain an image
        if display: # Print if display is True
            print(line['options'])
            print(line['others']['image'])
        return True # Return True if an image is found
    else:
        return False # Return False if no image is found


# --- Complementary functions ---

# Auxiliary function for image report from a specific subset of questions from a quiz
def get_image_report(quiz_name:str, subset:bool=False, start:int = 0, n:int = 1):
    """Returns a report of the number of questions with and without images in a subset of questions from a quiz.
    
    Args:
        quiz_name (str): The name of the quiz (without extension) located in the 'data/input/quizzes' folder.
        start (int, optional): The index of the first question to include in the subset (inclusive). Defaults to 0.
        n (int, optional): The number of questions to include in the subset. Defaults to 1.
    """
    # Count
    with_images = 0
    without_images = 0

    # Read
    if subset: # If subset is True, read the subset
        for question in read_quiz_subset_by_lines(quiz_name, start, n):
            # Check
            if check_images_in_question(question):
                with_images += 1 # Add 1 to with_images if the question contains an image
            else:
                without_images += 1 # Add 1 to without_images if the question does not contain an image
    else: # If subset is False, read the whole quiz
        for question in read_quiz_by_lines(quiz_name):
            # Check
            if check_images_in_question(question):
                with_images += 1
            else:
                without_images += 1
    
    # Display the report
    print(f'quiz: {quiz_name}')
    print(f' - Total questions: {with_images + without_images}')
    print(f' - Without images: {without_images}')
    print(f' - With images: {with_images}')
    print(f' - Percentage with images: {round(with_images / (with_images + without_images) * 100, 2)}%') # Percentages rounded to 2 decimal places
    print()

# Full question extraction
def get_full_question_from_line(line:dict, options:bool = True) -> str:
    """Returns the full text of a question, including the passage, question, and options.
    
    Args:
        line (dict): A single question from a quiz.
    
    Returns:
        str: The full text of the question.
    """
    # Full question text construction
    full_question = line['passage'] + line['question']
    # Add options
    if options:
        full_question += ''.join(line['options'])
    # Return
    return full_question


# Test
if __name__ == "__main__":
    for i in read_quiz_by_lines('PAES/PAES-2025-M1-1'):
        pp(i)
        break