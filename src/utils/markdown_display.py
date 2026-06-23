#NOTE: This module is currently not being used

from IPython.display import Markdown, display

def show_md(text):
    print(Markdown(text))

if __name__ == '__main__':
    show_md('Hello, **world**!')