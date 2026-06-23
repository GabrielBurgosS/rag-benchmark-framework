from tqdm import tqdm

class SimplePbar:
    """
    Simple progress bar class for progress tracking based on tqdm.
    
    Simplifies the process of creating and updating a progress bar by just passing the total number of steps and a description.
    """
    def __init__(self, total:int, descr:str = ''):
        """
        Initialize a SimplePbar object.

        Parameters
        ----------
        total : int
            The total number of steps in the progress bar.
        descr : str
            A description of the progress bar to be printed to the left of the bar
        """
        self.pbar = tqdm(total=total, desc=descr)

    def update(self, n=1, desc=None):
        """
        Update the progress bar.

        Parameters
        ----------
        n : int, optional
            The number of steps to increment the progress bar by. Defaults to 1.
        desc : str, optional
            A description to be printed to the left of the progress bar. If not
            provided, the current description is kept.
        """
        self.pbar.update(n)
        if desc:
            self.pbar.set_description(desc)

    def set_description(self, desc):
        """
        Set the description of the progress bar.

        Parameters
        ----------
        desc : str
            The new description to be printed to the left of the progress bar.
        """
        self.pbar.set_description(desc)

    def increase(self, n=1):
        """
        Increase the progress bar by a given number of steps.

        Parameters
        ----------
        n : int, optional
            The number of steps to increment the progress bar by. Defaults to 1.
        """
        self.pbar.update(n)

    def close(self):
        """
        Close the progress bar. This should be called when the progress bar is
        finished (i.e. after all steps have been completed).
        """
        self.pbar.close()