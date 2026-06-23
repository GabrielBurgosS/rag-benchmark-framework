import os
# Set the environment variable to use the pure Python implementation of Protocol Buffers
os.environ["PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION"] = "python"

from pydantic import BaseModel
from typing import Literal
from itertools import product

from src.benchmark_modules.benchmark_functions import read_results_folder
from src.run_prediction import (Results, 
                                SimpleRagConfiguration, 
                                RerankingRagConfiguration, 
                                HierarchicalRagConfiguration)
from src.run_prediction import main as run_prediction
from src.utils.time_and_date_module import get_cur_date
from src.utils.file_functions import create_folder, get_filename_from_path
from src.ui.ui_functions import yesorno

# --- Techniques and Configurations ---
class TechniqueConfiguration(BaseModel):
    """
    Represents the configuration for a specific technique.

    Attributes:
        technique (Literal['cot', 'rag-simple', 'rag-reranking', 'rag-hierarchical']): The technique name.
        configuration (SimpleRagConfiguration|RerankingRagConfiguration|HierarchicalRagConfiguration|None): The configuration details for the technique.

    Methods:
        display_configuration(): Prints the configuration details for the selected technique.
    """
    technique: Literal['cot', 'rag-simple', 'rag-reranking', 'rag-hierarchical']
    configuration: SimpleRagConfiguration|RerankingRagConfiguration|HierarchicalRagConfiguration|None

    def display_configuration(self):
        """
        Prints the configuration details for the selected technique.

        If the technique is 'cot', it just prints the technique name.
        If the technique is a RAG variant, it prints the technique name and the details of the configuration.
        """
        print(f' - Technique: {self.technique}')
        if self.configuration and self.configuration != 'cot':
            self.configuration.display_configuration()

# --- Auxiliary Functions ---
def get_combinations(*lists):
    """
    Generates all possible combinations of elements from the provided lists.

    Args:
        *lists: A variable number of lists, each containing elements to combine.

    Returns:
        list: A list of tuples, each containing a unique combination of elements from the given lists.
    """
    return list(product(*lists))

# --- Predict Functions ---

## Iteration Prediction
def predict_n_times(llm_model: Literal['llama-instant',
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
                                       'gemini-2.5-pro'],
                    temperature: int,
                    quiz_filename: str,
                    technique: TechniqueConfiguration|None = None,
                    display_instances:bool = False,
                    n:int = 2,
                    main_folder:str = ''
                    ) -> list[Results]:
    """
    Predicts a given quiz n times using a specified LLM model, temperature, and technique (if any).

    Args:
        llm_model (Literal['llama-instant',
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
                            'gemini-2.5-pro']]): The LLM model to use.
        temperature (int): The temperature to use for generating responses.
        quiz_filename (str): The filename of the quiz to predict.
        technique (TechniqueConfiguration|None, optional): The technique to use. Defaults to None.
        display_instances (bool, optional): Whether to display the quiz instances. Defaults to False.
        n (int, optional): The number of times to predict the quiz. Defaults to 2.
        main_folder (str, optional): The main folder to save the results. Defaults to ''.

    Returns:
        list[Results]: A list of Results objects, one for each iteration.
    """
    # Name for the folder
    name = get_filename_from_path(quiz_filename)
    name += f'_{llm_model}-{temperature}'
    if technique:
        name += f'_{technique.technique}'
    folder = main_folder + '/' + name if main_folder != '' else name
    # Create folder
    create_folder('results/'+folder)

    # Technique definition
    cot = False
    rag = False
    if technique:
        if technique.technique == 'cot':
            cot = True
        elif technique.technique in ['rag-simple', 'rag-reranking', 'rag-hierarchical']:
            rag = True

    # Run n times
    results = []
    for i in range(n):
        print(f'{i+1} Iteration:')
        result = run_prediction(llm_model=llm_model,
                                temperature=temperature,
                                quiz_filename=quiz_filename,
                                cot = cot,
                                rag = rag,
                                rag_configuration = technique.configuration if technique else None,
                                display_instances = display_instances,
                                iteration_id=i+1)
        result.save_results(output_dir=folder, output_name=f'Iteration', iteration_id=i+1)
        results.append(result)
    return results


## Main Function: runs all experiments
def main(models:list[str],
         temperatures:list[int],
         quizzes:list[str],
         techniques:list[TechniqueConfiguration],
         n_iterations:int = 5,
         display_instances:bool = False
         ) -> tuple[list[Results], str]:
    """
    Executes a series of experiments based on the provided models, temperatures, quizzes, and techniques.

    This function iterates over all possible combinations of the input parameters and performs n_iterations
    of predictions for each combination. The results are saved in a folder named after the current date.

    Args:
        models (list[str]): A list of model names to be used in the experiments.
        temperatures (list[int]): A list of temperature settings for the models.
        quizzes (list[str]): A list of quiz filenames to predict.
        techniques (list[TechniqueConfiguration]): A list of technique configurations to apply.
        n_iterations (int, optional): The number of times to repeat predictions for each combination. Defaults to 5.
        display_instances (bool, optional): Whether to display quiz instances during predictions. Defaults to False.

    Returns:
        tuple[list[Results], str]: A tuple containing a list of Results objects and the main folder name.
    """
    total_results = []
    main_dir = get_cur_date()
    main_folder = f'{main_dir}'
    for i, parameters in enumerate(get_combinations(models, temperatures, quizzes, techniques), start=1):
        # Unpacking Parameter combinations
        model, temperature, quiz, technique_configuration = parameters
        print(f'-- EXPERIMENT {i} --')
        print('Parameters:')
        print('- Model:', model)
        print('- Temperature:', temperature)
        print('- quiz:', quiz)
        technique_configuration.display_configuration() if technique_configuration else print('- Technique: None')
        # Predicting
        results = predict_n_times(llm_model = model,
                                  temperature = temperature,
                                  quiz_filename = quiz,
                                  technique=technique_configuration,
                                  display_instances=display_instances,
                                  n=n_iterations,
                                  main_folder=main_folder)
        total_results += results
    return total_results, main_folder

# Running Main
if __name__ == "__main__":
    # -- User Parameters --
    n:int = 1 # Number of times to predict a single experiment

    models_to_use:list [str] = [#'llama-instant',
                                # 'llama-versatile', 
                                # 'llama4-maverick', 
                                # 'llama4-scout',
                                # 'gemma',
                                # 'gpt-4o-mini', 
                                # 'gpt-4-turbo',
                                # 'o4-mini', 
                                # 'gemini-1.5-flash', 
                                # 'gemini-2.0-flash', 
                                'gemini-2.5-flash',
                                # 'gemini-2.5-flash-lite',
                                # 'gemini-2.5-pro'
                                ]
    
    temperatures:list [float] = [0,
                                # 1,
                                ]
    
    quizzes:list [str] = [#'MMLU/college_mathematics',
                        #   'MMLU/high_school_mathematics',
                        'MMLU/college_mathematics_5-rand-subsample',
                        # 'MMLU/high_school_mathematics_70-rand-subsample',
                          ]
    
    techniques:list[TechniqueConfiguration] = [# None, # No Technique
                                            #    TechniqueConfiguration(technique='cot', configuration=None), # Solo CoT
                                            #    TechniqueConfiguration(technique='rag-simple',    # Rag Simple
                                            #                           configuration=SimpleRagConfiguration(k=10, 
                                            #                                                                source='ContMaths_bigchunks_OpenAI-large', 
                                            #                                                                embedding='OpenAI-large')),
                                            #    TechniqueConfiguration(technique='rag-simple',    # Rag Simple
                                            #                           configuration=SimpleRagConfiguration(k=10, 
                                            #                                                                source='ContMaths_biggerchunks_OpenAI-large', 
                                            #                                                                embedding='OpenAI-large')),
                                               TechniqueConfiguration(technique='rag-simple',    # Rag Simple
                                                                      configuration=SimpleRagConfiguration(k=10, 
                                                                                                           source='contemporary_mathematics-bigchunks-HuggingFace', 
                                                                                                           embedding='HuggingFace')),
                                            #    TechniqueConfiguration(technique='rag-reranking', # Re-reranking
                                            #                           configuration=RerankingRagConfiguration(k=25, 
                                            #                                                                  source='ContMaths_bigchunks_OpenAI-large', 
                                            #                                                                  embedding='OpenAI-large',
                                            #                                                                  top_k=10,
                                            #                                                                  llm='gpt-4o-mini',
                                            #                                                                  temperature=0.3)),
                                            #    TechniqueConfiguration(technique='rag-hierarchical', # Hierarchical
                                            #                           configuration=HierarchicalRagConfiguration(k=10, 
                                            #                                                                      source='ContMaths_bigchunks_OpenAI-large', 
                                            #                                                                      embedding='OpenAI-large',
                                            #                                                                      k_summaries=10,
                                            #                                                                      summaries_source='contemporary_mathematics-summ-gpt-4o-mini_0.3-OpenAI-large-max_in6000-out600'))
                                               ] 


    # -- Optional Parameters --
    display_instances:bool = True
    pass_confirmation:bool = False

    # Prediction Pipeline
    # Do not change!
    # Display
    print('---- RAG Evaluation ----')
    print('This is a framework to evaluate the performance of LLMs in RAG and non-RAG in math assessments.')
    print()
    print('Parameters:')
    print(f' - Models to use: {models_to_use}')
    print(f' - Temperatures to use: {temperatures}')
    print(f' - quizzes to use: {quizzes}')
    print(f' - Number of times to predict: {n}')
    print(f' - Techniques to use:')
    for i in range(len(techniques)):
        if techniques[i]:
            print(f'> Technique {i+1}:')
            techniques[i].display_configuration()
        else:
            print(f' - Technique {i}: None')
    print()
    # Confirmation
    if not pass_confirmation:
        if not yesorno(f'Do you want to proceed with these parameters?'):
            print('Exiting...')
            print('---- End ----')
            exit()
    # Execution pipeline
    print('Running the predictions...')
    try:
        experiment_results = main(models=models_to_use, 
                                  temperatures=temperatures, 
                                  quizzes=quizzes, 
                                  techniques=techniques, 
                                  n_iterations=n,
                                  display_instances=display_instances)
    except Exception as e:
        print('Error running the predictions...')
        raise
    else:
        print('Predictions completed successfully!')
        print()
        print('Exporting results table...')
        df = read_results_folder(experiment_results[1])
        df.to_excel(f'results/{experiment_results[1]}/results_{get_cur_date()}.xlsx', index=False)

    finally:
        print('---- End ----')