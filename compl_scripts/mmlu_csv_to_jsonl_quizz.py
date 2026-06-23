from glob import glob
import json
import pandas as pd
from pprint import pprint as pp

from modules.ui.simple_ui import yesorno
from utils.file_functions import get_filename_from_path

def get_files_paths_from_path(path:str, focus:str = '') -> list[str]:
    """Returns a list of every file in a given path"""
    return glob(path+f'\\*{focus}')

def get_quizzes_filepaths() -> list[str]:
    """"
    Returns a list of every file in the raw_data folder
    """
    return get_files_paths_from_path('data\\raw_data','.csv')

def get_quiz_group(quiz_name:str) -> str:
    """
    Cleans a quiz name to get its group by removing the '_dev', '_test' and '_val' suffixes
    """
    quiz_name = quiz_name.replace('_dev','')
    quiz_name = quiz_name.replace('_test','')
    quiz_name = quiz_name.replace('_val','')
    return quiz_name


def get_quiz_groups(file_list:list[str]) -> list[str]:
    """
    Returns a dictionary with a list of quiz filepaths for each group
    """
    quizzes_groups_list = []
    for filepath in file_list:
        filename = filepath.split('\\')[-1]
        file_group = filename.split('.')[0]
        file_group = get_quiz_group(file_group)
        quizzes_groups_list.append(file_group)
    quizzes_unique_groups = list(set(quizzes_groups_list))
    groups_dict = {group:[] for group in quizzes_unique_groups}
    for group, quiz in zip(quizzes_groups_list, file_list):
        groups_dict[group].append(quiz)
    return groups_dict

def export_quiz_groups(groups_dict:dict[str,list[str]]) -> None:
    """
    Returns a pandas dataframe with each group of quizzes
    """
    for group in groups_dict.keys():
        print('     >', group)
        dfs = [pd.read_csv(quiz, header=None) for quiz in groups_dict[group]]
        df = pd.concat(dfs)
        print('     ->', df.shape)
        df.to_csv(f'data\\raw_data\\grouped\\{group}.csv'.format(group), index=None)

def create_quiz_jsonl_from_df(df:pd.DataFrame, output_path:str) -> None:
    """
    Takes a pandas DataFrame as input and writes a jsonl file with the quiz data
    
    The DataFrame should have the following columns:
    - 0: question
    - 1: option A
    - 2: option B
    - 3: option C
    - 4: option D
    - 5: correct answer
    
    The jsonl file will have one line per question, with the following fields:
    - passage: empty string
    - question: question text
    - options: list of options, with the correct answer marked as 'A) '
    - label: correct answer
    - others: dictionary with the correct answer, empty image and question id
    """
    with open(output_path, 'w', encoding='utf-8') as f:
        for _,row in df.iterrows():
            line = {
                'passage': '',
                'question': row[0],
                'options': [f'A) {row[1]}', 
                            f'B) {row[2]}', 
                            f'C) {row[3]}', 
                            f'D) {row[4]}'],
                'label': row[5],
                'others': {
                    'solution': 'La respuesta correcta es '+row[5],
                    'image': None,
                    'id': row.name
                }
            }
            f.write(json.dumps(line) + "\n")

def create_jsonl_files_from_grouped_data():
    """
    Iterates over the csv files in the grouped folder and creates a jsonl file for each one
    
    The jsonl file will have the same name as the csv file but with a .jsonl extension
    """
    files = get_files_paths_from_path('data\\raw_data\\grouped','.csv')
    for file in files:
        print('     >', file)
        df = pd.read_csv(file)
        jsonl_filename = get_filename_from_path(file).replace('.csv','.jsonl')
        jsonl_filepath = f'data\\quizzes\\{jsonl_filename}'
        create_quiz_jsonl_from_df(df, jsonl_filepath)
        print('     -> Jsonl file created: '+jsonl_filepath)

if __name__ == "__main__":
    print(' -- Executing script --')
    print('This is a script to transform the csv files in the raw_data folder into jsonl files with a quiz format on the quizzes folder.')
    print()
    
    if not yesorno('Do you want to continue?:'):
        print('Interrupting program...')
        exit()
    
    print(' - Files found:')
    quizzes = get_quizzes_filepaths()
    pp(quizzes)

    print(' - Groups found:')
    quizzes_groups = get_quiz_groups(quizzes)
    pp(list(quizzes_groups.keys()))

    print(' - Group distribution:')
    pp(quizzes_groups)

    print('Check if the groups distribution is correct.')
    if not yesorno('Do you want to continue?:'):
        print('Interrupting program...')
        exit()
    print()

    print(' - Creating grouped csv files...')
    export_quiz_groups(quizzes_groups)
    print('     > CSV files created:')
    pp(get_files_paths_from_path('data\\raw_data\\grouped'), indent = 8)
    print('')

    print(' - Creating jsonl files...')
    create_jsonl_files_from_grouped_data()

    print(' -- Script finished --')
    