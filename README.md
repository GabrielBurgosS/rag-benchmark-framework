# 📚 RAG Evaluations

**RAG Evaluations** is a framework designed for generating experiments with LLMs using **RAG** and derived techniques in a comprehensive way, based on templates with architectures built on **LangChain** and vector stores built with ChromaDB.

> This framework was developed as part of an academic research project on LLM evaluation for mathematical reasoning tasks.

## Table of Contents

1. [Project Overview](#-i-project-overview)
2. [Results](#-ii-results)
3. [Installation and Setup](#-iii-installation-and-setup)
4. [Usage Manual](#-iv-usage-manual)
5. [Repository Structure](#-v-repository-structure)
6. [Contact Information](#-vi-contact-information)

---

# 👓 I. Project Overview

This project aims to evaluate the capabilities of Retrieval-Augmented Generation (RAG) using Large Language Models (LLMs) in Multiple-Choice Question Answering (MCQA) tasks. It focuses on measuring key metrics such as accuracy, processing time, and token usage, among others, to explore future approaches for generating reliable AI-driven feedback in academic and pedagogical contexts.

The framework enables the generation of LLM responses using both RAG and non-RAG techniques through a user-friendly codebase. It is designed to support fully automated evaluations and offers a setup that is straightforward and fully compatible with the LangChain ecosystem.

By using this framework, you can:

* Create vector databases from source documents.
* Generate responses using specific LLMs and retrieval strategies.
* Automatically evaluate test responses with benchmark datasets.

---

# 📊 II. Results

## Evaluation Setup

| Parameter    | Details                                                                                                    |
| ------------ | ---------------------------------------------------------------------------------------------------------- |
| Study Period | August 2025                                                                                                |
| Models       | GPT-4o-mini, Gemini 2.0-Flash                                                                              |
| Benchmarks   | MMLU High School Math, MMLU College Math (70 questions each)                                               |
| Techniques   | Baseline, Chain-of-Thought (CoT), Simple RAG, Reranking RAG, Hierarchical RAG                              |
| Corpus       | Contemporary Mathematics – OpenStax (open access, 1,575 pages)                                            |
| Iterations   | Multiple iterations per configuration for statistical robustness (10 per combination Test-Model-Technique) |

## Key Findings

### Accuracy by Technique

![Average Accuracy by Technique](results/base_results/plots/1.Avg-Accuracy.png "Figure 1")

RAG techniques consistently underperformed conventional approaches across both benchmarks. CoT achieved the highest accuracy (~91% on High School Math, ~76% on College Math), while all RAG variants fell significantly behind — with gaps of up to 23.15% on MMLU compared to CoT.

### Accuracy by Model-Technique Combination

![Model-Technique Accuracy](results/base_results/plots/3.Avg-Accuracy-Model-Techn.png "Figure 2")

Gemini 2.0-Flash outperformed GPT-4o-mini across all non-RAG configurations (90.50% vs 77.14% with CoT). However, GPT-4o-mini proved more robust under RAG conditions, suggesting better resilience to irrelevant retrieved context.

## Additional Results

Full figures for response times, token usage, undefined response rates, and accuracy distributions are available in [`results/base_results/plots`](results/base_results/plots). Raw evaluation data is available in [`results/base_results/data`](results/base_results/data).

## Interpretation

The results suggest that current LLMs (GPT-4o-mini, Gemini 2.0-Flash) do not benefit systematically from RAG when solving general mathematical multiple-choice tests. The parametric knowledge already embedded in these models appears sufficient — and external context retrieval from a large corpus often introduces noise rather than useful information.

**Key limitation:** Results are specific to this corpus and model pairing. RAG may still be effective with smaller, knowledge-limited models or with more targeted retrieval strategies.

---

# 💻 III. Installation and Setup

To set up this project on your local machine, follow these steps:

## 🌐 1. Clone The Repository

```bash
git clone https://github.com/GabrielBurgosS/rag-benchmark-framework.git
cd rag-benchmark-framework
```

## 🧾 2. Install Dependencies

Ensure that Python 3.8 or higher is installed on your system. Then, install the required dependencies by running:

```bash
pip install -r requirements.txt
```

> **Note:** This project sets `PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION=python` automatically at runtime to resolve a known compatibility issue between  `chromadb` and `protobuf`.
> No additional configuration is required.

## 🔐 3. Create the `.env` File

To access the capabilities of the framework, you will need to provide API keys for the following services:

- `OPENAI_API_KEY`: Enables access to OpenAI LLMs and embeddings.
- `GROQ_API_KEY`: Required for using Groq-hosted LLMs (e.g., LLaMa models)
- `GOOGLE_API_KEY`: Enables access to Google LLMs.

Create a .env file in the root directory of the project and add your keys in the following format:

```bash
OPENAI_API_KEY=your-api-key-here
GROQ_API_KEY=your-api-key-here
GOOGLE_API_KEY=your-api-key-here
```

## 📂 4. Prepare the Data

You will need to provide data files for the next use cases:

### a. Data sources for Generating a VectorDB for RAG

To generate a VectorDB from one or more files, place the data sources files in the `data/sources` directory. Supported file formats include `.pdf`, `.md`, `.txt`, `.json` and `.jsonl`.

### b. Test Datasets

To provide a benchmark dataset, first ensure that the test file is formatted using the JSON Lines standard (`.jsonl`). Then, place the correctly structured quiz file in the `data/quizzes` directory so it can be recognized by the framework as a test dataset.

#### JSON Line Format for quizzes

- Each benchmark question must be represented as a dictionary with the following fields:
  1. `passage`: The description of the situation or problem (*string; can be an empty string if not required*).
  2. `question`: Actual question (*string*).
  3. `options`: List of alternative answers as strings — e.g., `["A) -option A-","B) -option B-",...]` (*list of strings, one string per alternative*).
  4. `label`: The letter corresponding to the correct answer (*single-character string)*.
  5. `others`: A nested dictionary containing:
     1. `solution`: A brief explanation of the correct answer (*string or null; optional*).
     2. `id`: The question ID from the original exam (*integer*).
     3. `image`: A URL to an image or null if no image is associated (*string or null*).

 **Example:**

From MMLU College Mathematics benchmark:

```json
{"passage": "", "question": "Let K be a nonempty subset of R^n, where n > 1. Which of the following statements must be true?\nI. If K is compact, then every continuous real-valued function defined on K is bounded.\nII. If every continuous real-valued function defined on K is bounded, then K is compact.\nIII. If K is compact, then K is connected.", "options": ["A) I only", "B) II only", "C) III only", "D) I and II only"], "label": "D", "others": {"solution": "The correct answer is D", "image": null, "id": 20}}
```

- The full quiz dataset must be written in a `.jsonl` file with each question represented using the dictionary structure described above.

> 💡 ***Note**: If your benchmark is initially formatted as a `.csv` file, or you're working with MMLU `.csv` benchmarks, you can automatically convert it using the `compl_scripts/mmlu_csv_to_jsonl_quiz.py` script. For details and compatibility notes, refer to the script file.*

---

# 📝 IV. Usage Manual

The **RAG Evaluations** framework is mainly focused on 2 features:

1. The VectorStore Creator (vectordb_creator) - For easy management of vectorstores from documents.
2. The Benchmarking (main) - Automatic and easy generation of experiments, getting automatically generated reports to evaluate the performance of the combinations of models, parameters and techniques given a certain quiz.

## I. 🛠️ VectorStore Creator for RAG Pipelines - *vectordb_creator.py*

To generate the vector databases starting from documents, there's the "***vectordb_creator.py***" module, which simplifies and automates the process of reading, splitting, indexing and saving documents as a vector database using *embeddings*.

This project provides a flexible and extensible tool to **create, manage, and expand vector databases (VectorStores)** from documents. It is especially useful for **Retrieval-Augmented Generation (RAG)** pipelines, including hierarchical variants that use per-page summaries.

### ⭐ Key Features

* Document loading and splitting using multiple chunking strategies.
* Indexing with **OpenAI** or **HuggingFace** embeddings.
* VectorStore creation from:
  * A single file
  * A list of files
  * An entire folder
* Optional per-page summarization using LLMs for hierarchical RAG.
* Support for multiple language models including GPT-4o, Gemini, Llama, and more.
* Interactive console with execution confirmation.

### ⚒️ Modes of Operation

#### **i. 🧷 Simple VectorStore**

Creates a vector database from raw documents using configurable chunking.

#### Parameters:

* `file`: Path to the file or folder (the file or folder must be in the "data/sources" directory).
* `splitter_config`: Type of splitter (`simple`, `mdsimple`, `mdexp`, `json`, `semantic`).
* `splitter_csize`: Chunk size.
* `splitter_coverlap`: Overlap between chunks.
* `emb`: Embedding model (`OpenAI-large`, `OpenAI-small`, `HuggingFace`).
* `output_dir`: Output folder for the VectorStore (the vector store will be created at the .vstore directory).

#### ii. 📚 Summary VectorStore (Hierarchical RAG)

Creates a vector database from per-page summaries generated with LLMs and automatically stores it as a vectorstore.

#### Additional Parameters:

* `llm`: LLM used for summarization (e.g., `gpt-4o-mini`, `llama4-scout`, `gemini-2.0-flash`).
* `temperature`: LLM temperature.
* `max_in_characters`: Max input characters per page.
* `max_out_tokens`: Max output tokens per summary.
* In case of use, ignore the *splitter* settings.

### 💡 Example Usage

#### Run from terminal:

```
python vectordb_creator.py
```

The script will display a summary of parameters and request confirmation before execution. Use `display_files_mode = True` to only preview files without running the pipeline.

- Make sure you have selected the parameters correctly before confirming execution. If you want to change them, you can do so within the same module

## 🛠 Core Functions

```
generate_vectordb_from_file(...)               # Create VectorStore from a single file
add_file_to_vectordb(...)                      # Add file to an existing VectorStore
generate_vectordb_from_multiple_files(...)     # Use multiple files as input
generate_summaries_vector_db(...)              # Create summary-based VectorStore
delete_vectorstore(...)                        # Delete a VectorStore
```

- These functions could be imported from the module to manage the vectorstores.

## II. 📊 RAG Techniques Benchmarking Framework - *main.py*

This project provides a robust framework for evaluating the performance of **Large Language Models (LLMs)** with and without **Retrieval-Augmented Generation (RAG)** techniques, including **Chain-of-Thought (CoT)** and three RAG variants.

### 🔍 What It Does

- Runs quizzes multiple times using LLMs and different reasoning techniques.
- Supports **zero-shot**, **CoT**, and **three RAG-based** strategies:
  - Simple RAG
  - Reranking RAG
  - Hierarchical RAG
- Combines multiple models, temperatures, quizzes, and techniques for full experimentation.
- Saves results in timestamped folders with automatic Excel export.

### 🧠 Supported Techniques

| Technique            | Description                                             |
| -------------------- | ------------------------------------------------------- |
| `cot`              | Chain of Thought prompting                              |
| `rag-simple`       | Basic retrieval-augmented approach                      |
| `rag-reranking`    | RAG with LLM-based reranking step                       |
| `rag-hierarchical` | Uses a two-level RAG system based on summarized content |

Each RAG technique requires its own configuration structure and is passed via a `TechniqueConfiguration` dataclass.

### ▶️ How to Run

```
python main.py
```

This script will:

* Print selected parameters
* Ask for confirmation (unless bypassed)
* Run predictions and save the results
* Export an Excel file with organized data

### 📤 Output

* Results stored under `results/[date]/`
* Each prediction saved in its corresponding subfolder (with detailed metadata for each prediction)
* Final results exported as Excel: `results_[date].xlsx`

### ⚙️ Parameters

**Example Setup:**

```python
models_to_use = ['gpt-4o-mini']
temperatures = [0]
quizzes = ['MMLU/college_mathematics_70-rand-subsample.jsonl']
techniques = [
    None,  # No technique (baseline)
    TechniqueConfiguration(technique='cot', configuration=None),
    TechniqueConfiguration(technique='rag-simple', configuration=SimpleRagConfiguration(...)),
    TechniqueConfiguration(technique='rag-reranking', configuration=RerankingRagConfiguration(...)),
    TechniqueConfiguration(technique='rag-hierarchical', configuration=HierarchicalRagConfiguration(...))
]
```

- `models_to_use`: List of LLMs that will be used to generate the predictions.
- `temperatures`: List of temperatures that will be varied during the experiments.
- `quizzes`: List of quizzes to be answered by the LLM (must be allocated at the "data/quizzes" directory)
- `techniques`: List of `TechniqueConfiguration` classes that must have the name of the technique and the *respective configuration*. In case of no technique, this must be set as `None`.
  - About the *specific configurations*: Each technique has its own class to set the specific parameters to execute the technique (for example, rag-simple has the `SimpleRagConfiguration` which provides the `source`, `embedding`, and `k` parameter).
  - Every technique must be joined with its respective configuration dataclass to avoid unexpected behaviour.
  - The sources must be allocated at the "*.vstore*" directory to be used.

---

# 📁 V. Repository Structure

This section describes the main components and directory layout of the project. It helps users to navigate the repository and understand where to find key resources and features.

## 🗂️ Main Directory Overview

After cloning the repository and executing the framework tools, the root directory of the project resembles the following structure:

```plaintext
rag-benchmark-framework/
├── .vstore/              # Stores vector databases generated by vectordb_creator.py (created after running the utility)
├── cache/                # Stores cache files generated during framework execution.
├── compl_scripts/        # Utility scripts for data transformation and setup
├── data/                 # Directory to place source documents and quiz datasets
│   ├── sources/              # To place files used to generate the vector store
│   └── quizzes/              # To place Benchmark datasets in .jsonl format
├── rag_modules.egg-info/ # Metadata generated by setup.py; used for environment compatibility (can be ignored for framework usage)
├── results/              # Stores the evaluations generated during framework execution (created after running the utility)
├── src/                  # Core framework logic and modules
├── .gitignore            # Files excluded from version control in git
├── main.py               # Main framework to generate automatic evaluations for specific LLMs, techniques and quizzes
├── README.md             # Project documentation
├── requirements.txt      # Python dependencies
├── setup.py              # Auxiliary setup file to improve module compatibility in Python environments
└── vectordb_creator.py   # Main framework to generate vector databases from files
```

**Notes:**

- The `data` directory serves as the main container for input files, and its existence - along with its subfolders - is required to execute the framework capabilities properly. If it does not exist in your repository - or if it was accidentally deleted - you can manually create this directory along with its subfolders.
- The `.vstore`, `cache` and `results` folders store outputs from the utilities. Their existence is not required beforehand - they are automatically created during execution if they do not already exist.
- If you encounter issues when executing cached functions, you can manually access the `cache` folder to inspect and modify the stored cache files. You can modify the dictionaries, delete the specific function cache or remove the entire folder if necessary. Any deleted cache file or folder will be automatically regenerated during the next execution of the corresponding function.
- The `.env` file must be created.
- The `setup.py` file and `rag_modules.egg-info` folder exist solely to improve environment compatibility and module resolution in Python. Their existence can be safely ignored by end users.
- The `src` and `compl_scripts` folders contain extensive files and subfolders. They will be described in detail in their respective sections below.

### 🗃️ `/src/` Directory Overview

The `src/` directory contains all the core logic and modules of the framework. Use this directory to analyze or extend the core framework logic of the project.

The directory is organized as follows:

#### 1. `src/benchmark_modules/`

This folder contains Python modules designed to process quiz datasets and structure evaluation results. It includes two sub-modules:

1. `benchmark_functions.py`: Provides core functions for reading and structuring the output generated by the framework (`main.py`). Key functionalities include:

   - `results_list_to_df` and `get_results_df`: Convert Results objects into structured pandas DataFrames.
   - `export_results`: Exports evaluation results to Excel files.
   - `read_results_file`: Loads automatically generated reports from disk.
2. `quiz_functions.py`: Handles reading and preprocessing of quiz datasets
   in JSON Lines format. Key functionalities include:

   - Reading quiz files and extracting question data.
   - Detecting image references in questions.
   - Generating question subsets from existing quiz files.
   - Extracting full question strings from dictionary-based entries.

#### 2.  `src/chat_modules/`

This folder contains Python modules focused on LLM interaction and invocation. It includes four sub-modules:

1. `chat_api_module.py`: Creates LangChain chat objects for each supported model and configuration.
2. `chat_utilities.py`: Provides utility functions to invoke LLM requests using predefined RAG and non-RAG templates.
3. `parser.py`: Extracts the final answer choice from the full LLM response text using regular expression-based parsing.
4. `prompt_chains.py`: Predefined chain templates to invoke simple, CoT or RAG requests for LLMs.

#### 3.  `src/ui/`

This folder provides user interaction utilities for the framework, organized into two sub-modules:

1. `simple_ui.py`: Contains the `SimpleUI` class, providing user interaction elements such as menus, options, messages, and confirmation prompts.
2. `ui_functions.py`: Auxiliary module providing low-level interaction and display functions used by the `SimpleUI` class.

#### 4. `src/utils/`

This folder contains utility modules for various complementary purposes within the framework:

1. `cache_module.py`: Manages the framework's cache system. For more information, see the [About the Cache](#about-the-cache) section.
2. `file_functions.py`: Handles file and directory operations, including path resolution and directory creation.
3. `json_module.py`: Provides reading and writing utilities for `json` and `jsonl` files.
4. `markdown_display.py`: Provides the `show_md` function for rendering markdown output in the console.
5. `pbar_module.py`: Provides the `SimplePbar` class for creating and managing progress bars throughout the framework.
6. `time_and_date_module.py`: Provides date and timing utilities, including the `Timer` class for tracking response times.

#### 5. `src/vectordb_module/`

This folder provides all utilities for creating, reading, modifying, and deleting vector stores using `ChromaDB` and `LangChain` for RAG purposes:

1. `load_and_split.py`: Reads and splits context documents for RAG in multiple formats (`pdf`, `txt`, `md`, `json`, `jsonl`), supporting all available splitter configurations.
2. `vectordb_functions.py`: Handles vector store creation, loading, modification, and deletion, including embedding management, similarity search, and data comparison functions used in the Hierarchical Indices indexing process.

#### 6. Individual Modules

1. `src/hierarchy_summaries_module.py`: Implements the Hierarchical Indices RAG algorithm, including LLM-generated page summarization and indexing of each summary into the required vector store.
2. `src/rag_module.py`: Core module for generating RAG-based LLM responses. Provides the main RAG functions for each supported technique, managing prompts, retrieval chains, retrieved context, and response metadata registration via dataclasses.
3. `src/run_prediction.py`: Core invocation module for running LLM predictions. Handles model selection, template assignment, parameter configuration, response generation, and metadata registration for every response type via dataclasses.

## 🧰 Complementary Scripts

The `compl_scripts/` folder contains the following utility scripts:

1. `create_quiz_subset.py`: Creates question subsets from quizzes formatted in the required `jsonl` format. Generates a new `jsonl` file including questions requested by the user, either all `n` questions starting from a specific number, or a random set of `n` questions.
2. `create_sample_text.py`: Generates plain text or markdown content using the `lorem` library. Useful for vector store generation tests.
3. `mmlu_csv_to_jsonl_quiz.py`: Transforms the `.csv` format used by MMLU benchmark files into the `.jsonl` format required by this framework.
4. `pdf_splitter.py`: Extracts specific pages from a `.pdf` document, useful for obtaining targeted context from large documents.

## ⌚ About the Cache Folder

The `cache/` folder stores `.json` files generated during framework execution. These files cache the results of long-running functions to avoid redundant executions, saving both time and token usage. The following functions use the cache system:

- `load_document`: Loads a document into the format required for vector store generation. The result is cached and returned directly on subsequent calls with the same file.
- `split_documents`: Reads and splits a corpus document using a specified technique and parameters. The resulting splits are cached per document, technique, and parameter combination.
- `page_doc_summary`: Generates an LLM-based summary for a specific document page. The summary is cached per page, model, and parameter configuration.
- `load_and_generate_page_summaries`: Generates the full set of LLM-based page summaries for a document. Results are cached per document, model, and parameter configuration.

Cache files can be deleted to force re-execution of their corresponding functions on the next run.

# 📬 VI. Contact Information

For questions, feedback, or collaboration inquiries, feel free to reach out:

- **Author**: Gabriel Burgos Sobarzo | Civil Industrial Engineer - Universidad de Concepción. Concepción, Chile.
- **Email**: gburgos.eliseo@gmail.com
- **LinkedIn**: [www.linkedin.com/in/gabriel-bsobarzo](www.linkedin.com/in/gabriel-bsobarzo)
- **GitHub**: [https://github.com/GabrielBurgosS](https://github.com/GabrielBurgosS)

> 📣 I'm open to feedback, contributions, and interdisciplinary collaborations related to AI, education, and engineering.

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.