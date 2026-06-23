import random
import json

from src.benchmark_modules.quiz_functions import read_quiz
from src.ui.ui_functions import yesorno

quiz_dir = 'data//quizzes//'
def get_quiz_subset(quiz_name:str, start:int = 0, n:int = 1) -> list[dict]:
    """Creates a subset of questions from a quiz and saves it to a JSON Lines file.
    
    Args:
        quiz_name (str): The name of the quiz (without extension) located in the 'data/input/quizzes' folder.
        start (int, optional): The index of the first question to include in the subset (inclusive). Defaults to 0.
        n (int, optional): The number of questions to include in the subset. Defaults to 1.
    """
    return read_quiz(quiz_name)[start:start+n]

def get_quiz_random_subset(quiz_name:str, n:int = 1) -> list[dict]:
    """Creates a random subset of questions from a quiz and saves it to a JSON Lines file.
    
    Args:
        quiz_name (str): The name of the quiz (without extension) located in the 'data/input/quizzes' folder.
        n (int, optional): The number of questions to include in the subset. Defaults to 1.
    """
    return random.sample(read_quiz(quiz_name), n)

def create_quiz_subsample(quiz_name:str, output_path:str, n:int, random_set:bool = True, start:int|None = None) -> None:
    if random_set:
        quiz_subset = get_quiz_random_subset(quiz_name, n)
    else:
        if start == None:
            raise ValueError('Start cannot be None if random is False')
        quiz_subset = get_quiz_subset(quiz_name, start, n)
    # Save the subset to a JSON Lines file
    with open(output_path, "w", encoding="utf-8") as f:
        for element in quiz_subset:
            json.dump(element, f)
            f.write("\n")  # Nueva línea para separar los objetos

if __name__ == '__main__':
    # User Parameters
    quiz_path:str = 'MMLU//college_mathematics' # Path to the quiz file (without extension) located in the 'data/input/quizzes' folder
    random_set:bool = True
    start:int|None = None
    n:int = 5

    # Creation Pipeline
    quiz_name = quiz_path.split('\\')[-1].split('.')[0]
    ouptut_path = f'{quiz_dir}{quiz_name}_{n}-{"rand" if random_set else f"from-{start}"}-subsample.jsonl'

    # Display
    print('---- Create quiz Subsample ----')
    print('This is a script to create a random subset of a quiz. It will save the subset to a JSON Lines file.')
    print()
    print('The following parameters will be used:')
    print(f'- quiz: {quiz_path}')
    print(f'- Random: {random_set}')
    print(f'- Start: {start}')
    print(f'- n: {n}')
    print()
    if not yesorno(f'Do you want to continue (and create the {ouptut_path} file)?'):
        print('Exiting...')
        print('---- End ----')
        exit()
    try:
        print('Creating subset...')
        create_quiz_subsample(quiz_path, ouptut_path, n, random_set, start)
    except:
        print('Error creating the subset')
        raise
    else:
        print('Subset created successfully')
        print(f'File created: {ouptut_path}')
    finally:
        print('---- End ----')