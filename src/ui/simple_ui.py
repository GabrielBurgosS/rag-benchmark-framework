import src.ui.ui_functions as ui
from src.utils.file_functions import get_files_from_glob_path, isdir

# --Not integrated in the framework--
class SimpleUI:
    def __init__(self, title:str):
        """
        Initializes the SimpleUI class with a title for the UI.

        Args:
        title (str): The title to be displayed in the UI header.
        """
        self.title = title
        title_message = f' Welcome to {title} '.upper()
        print()
        print('='*len(title_message))
        print(title_message)
        print('='*len(title_message))

    def display_menu_title(self, menu_title:str, main_tier:bool=True) -> None:
        """Displays the title of a menu."""
        print('')
        print(f' -- {menu_title} --') if main_tier else print(f'  > {menu_title}')
    
    def options_menu(self, menu_title:str, options:list[str], descr:str='', main_tier:bool=True, back_option:bool=True) -> int:
        """
        Displays a menu with options to the user and returns the option selected by the user.

        Args:
        menu_title (str): The title of the menu.
        options (list[str]): A list of options to display in the menu.
        descr (str): An optional description to display above the options.

        Returns:
        int: The option selected by the user.
        """
        # Add back option
        if back_option:
            options = ['Back'] + options
        # Display menu
        self.display_menu_title(menu_title, main_tier) if menu_title else None
        print(descr) if descr else None
        print('Select an option:')
        # Return selection
        select = ui.select_option(options)
        if select == 1 and back_option:
            self.back()
        else:
            return select
    
    def functions_option_menu(self, menu_title:str, options:list[str], functions:list, descr:str='', main_tier:bool=True, back_option:bool=True) -> None:
        """
        Displays a menu with options to the user and calls the corresponding function.
        (!) The functions must be in the same order as the options!

        Args:
        menu_title (str): The title of the menu.
        options (list[str]): A list of options to display in the menu.
        functions (list[function]): A list of functions to call when the corresponding option is selected.
        descr (str): An optional description to display above the options.

        Returns:
        None
        """
        # Add back option
        if back_option:
            options = ['Back'] + options
            functions = [self.back] + functions
        # Ensure that the number of options and functions is the same
        if len(options) != len(functions):
            raise ValueError('The number of options and functions must be the same.')
        # Display menu
        self.display_menu_title(menu_title, main_tier) if menu_title else None
        print(descr) if descr else None
        print('Select an option:')
        # Call function
        select = ui.select_option(options)
        functions[select-1]()
        return
    
    def files_menu(self, menu_title:str, folder_glob_path:str, descr:str='', main_tier:bool=True, back_option:bool=True, only_files:bool=False, only_folders:bool=False) -> str:
        """
        Displays a menu with the files found in the given folder and returns the index and filename of the selected file.

        Args:
        menu_title (str): The title of the menu.
        folder_glob_path (str): The path to the folder containing the files.
        descr (str): An optional description to display above the options.

        Returns:
        tuple[int, str]: A tuple containing the index of the selected file (1-indexed) and the filename.
        """
        # Display menu
        self.display_menu_title(menu_title, main_tier) if menu_title else None
        print(descr) if descr else None
        print('Select a file:') if not only_folders else print('Select a folder:')
        # File selection
        file_list = get_files_from_glob_path(folder_glob_path)
        # Filter files
        if only_files and only_folders:
            raise ValueError('You can only filter by files or folders, not both.')
        if only_files:
            file_list = [file for file in file_list if not isdir(file)] # filter folders
        if only_folders:
            file_list = [file for file in file_list if isdir(file)] # filter files
        options = [file.split('/')[-1] for file in file_list]
        # Add back option
        if back_option:
            options = ['Back'] + options
        select = ui.select_option(options)
        # Return selection
        if select == 1 and back_option:
            self.back()
        else:
            if back_option:
                return (file_list[select-2])
            else:
                return (file_list[select-1])
    
    def confirmation_message(self, message:str) -> bool:
        """
        Displays a confirmation message to the user and returns their response.
        Returns:
        bool: True if the user confirms, False otherwise.
        """
        return ui.yesorno(message)
    
    def back(self):
        """
        Returns to the previous menu.
        """
        print('Returning...')
        self.previous_menu()

    def exit(self):
        """
        Finalizes the SimpleUI and exits the program.

        Prints a message indicating that the program is finalizing and waits for the user to press Enter before exiting.
        """
        print('')
        print(f'Finalizing {self.title}...')
        input('Press Enter to exit...')
        exit()

if __name__ == '__main__':
    SimpleUI()