from PyPDF2 import PdfReader, PdfWriter

from src.utils.file_functions import get_filename_from_path

def extract_pdf_pages(file_path:str, 
                      start_page:int, 
                      end_page:int
                      ) -> None:
    """
    Extracts a range of pages from a PDF file and saves them as a new PDF file.

    Parameters
    ----------
    file_path : str
        The path to the PDF file to be processed.
    start_page : int
        The first page to be extracted (1-indexed).
    end_page : int
        The last page to be extracted (1-indexed).

    Returns
    -------
    None

    Notes
    -----
    The new PDF file will be saved in the same directory as the input file and will have the same name but with the suffix "-extract_pages-<start_page>-<end_page>".
    """
    # Preparations
    filename = get_filename_from_path(file_path)
    # Open the PDF file
    reader = PdfReader(file_path)
    writer = PdfWriter()
    # Add pages to the document
    for num_pagina in range(start_page, end_page + 1):
        writer.add_page(reader.pages[num_pagina])
    # Write the document
    with open(f"{filename}-extract_pages-{start_page}-{end_page}.pdf", "wb") as f:
        writer.write(f)

if __name__ == "__main__":
    # User Parameters
    file_path:str = "data/input/Temarios Paes/pdf/temario_paes.pdf"
    start_page:int = 1
    end_page:int = 3

    # Pipeline
    print('Extracting PDF pages...')
    print(f'File path: {file_path}')
    print(f'Start page: {start_page}')
    print(f'End page: {end_page}')
    print()

    print('Running...')
    print()
    try:
        extract_pdf_pages(file_path, start_page, end_page)
    except:
        print('Error extracting PDF pages...')
        raise
    else:
        print('PDF pages extracted successfully!')
    finally:
        print('---- End ----')


    