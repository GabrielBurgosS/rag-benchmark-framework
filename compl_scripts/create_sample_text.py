from typing import Literal
import lorem

def sample_text(paragraphs:int):
    text = '\n\n'.join([lorem.paragraph() for _ in range(paragraphs)])
    return text

def sample_markdown_text(paragraphs:int):
    text = '# Title\n## Title 2\n'
    text += f'\n## {lorem.sentence()}\n'.join([lorem.paragraph() for _ in range(paragraphs)])
    return text

def write_file(path:str, text:str):
    with open(path, 'w') as f:
        f.write(text)

def write_sample_text(paragraphs:int, path:str, mode:Literal['txt','md']='txt'):
    if mode == 'md':
        text = sample_markdown_text(paragraphs)
    elif mode == 'txt':
        text = sample_text(paragraphs)
    else:
        raise ValueError(f'Invalid type: {mode}')
    write_file(path, text)

if __name__ == '__main__':
    write_sample_text(10, 'sample_text.md','md')
    write_sample_text(8, 'sample_text2.md','md')