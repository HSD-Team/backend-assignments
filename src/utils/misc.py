import re

def formatID(name: str) -> str:

    """validates and formats a given name into an id. returns an empty string if the given name is invalid."""

    # when this function returns an empty string, the return value usually ends up being inserted into
    # one of the methods in the SortedList class. Considering the fact that all the path operation 
    # functions already guard against empty strings, we can then rule out any of those errors as
    # this function simply returning an empty string, which means that a value entered by the user
    # was not in proper format. 

    if name == "" or not re.search(r"\w+", name) or re.search(r"[^\w ]+|_+", name): 
        return ""
    else: return name.lower()