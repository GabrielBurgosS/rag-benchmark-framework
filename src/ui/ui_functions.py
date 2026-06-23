def display_enumerated_list(list:list) -> None:
    """Displays a list of items with an enumerated index starting from 1."""
    for i, item in enumerate(list):
        print(f'{i+1}. {item}')

def yesorno(message:str):
    """Asks the user a yes or no question. The question is given as a string by the 'message' parameter.
    The function will keep asking until the user inputs a valid answer (y/n)."""
    while True:
        try:
            answer = input(message+' [y/n]: ').lower()
            if answer.lower() not in ['y', 'n']:
                raise ValueError
            if answer.lower() == 'y':
                return True
            else:
                return False
        except ValueError:
            print('Invalid answer. Please try again.')

def select_option(options:list):
    """Displays an enumerated list of options and asks the user to select one. The function will keep asking until the user inputs a valid option (1-indexed)."""
    display_enumerated_list(options)
    while True:
        try:
            option = int(input('Select an option: '))
            if option > len(options) or option < 1:
                raise ValueError
            return option
        except ValueError:
            print('Invali1d option. Please try again.')