import datetime
import time

# Timer class
import time

class Timer:
    def __init__(self, auto_start:bool = True):
        self.start_time = None
        self.end_time = None
        if auto_start:
            self.start()
    
    def start(self):
        """Start the timer."""
        self.start_time = time.time()
    
    def stop(self):
        """Stop the timer and return the elapsed time."""
        if self.start_time is None:
            raise ValueError("Timer has not been started. Use start() first.")
        self.end_time = time.time()
        return self.elapsed()
    
    def elapsed(self):
        """Returns the time elapsed since the timer was started."""
        if self.start_time is None:
            raise ValueError("Timer has not been started. Use start() first.")
        return (self.end_time or time.time()) - self.start_time
    
    def reset(self, auto_start:bool = True):
        """Reset the timer."""
        self.start_time = None
        self.end_time = None
        if auto_start:
            self.start()


# Functions
# Get current date
def get_cur_date(dateformat:str = '%d-%m-%Y_%H%M%S') -> str:
    """Returns the current date in the specified format."""
    return datetime.datetime.now().strftime(dateformat)
