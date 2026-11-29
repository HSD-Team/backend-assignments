import json
from urllib.parse import unquote
from pydantic import BaseModel, field_validator

class ItemNotFoundError(Exception): pass
class ItemExistsError(Exception): pass
class InvalidFormatError(Exception): pass
class EmptyIDError(ValueError): pass

class SortedList(BaseModel):
    
    """generalized json list with automatic alphabetical ordering, 
    designed to be used with multiple instances."""

    name: str = ""
    content: list = []

    @field_validator("name")
    @classmethod
    def name_init(cls, _name:str) -> str :
        if not _name.islower():
            return _name.lower() 
        return _name

    def loadFromFile(self, _filename : str) -> None:

        """initialize the list from a formatted json file."""

        try: 
            with open(_filename, "r", encoding="utf-8") as f:
                
                j = json.load(f)

                try: self.fromDict(j)
                except InvalidFormatError:
                    raise InvalidFormatError("the dict in the given file corresponding to this object was not a properly formatted.")
                    
        except (FileNotFoundError, json.JSONDecodeError) as e:      # if the file couldnt be found
            e.add_note("json file not found, or is invalid.")
            raise

    def fromDict(self, src: dict) -> None:
        
        """initialize from a formatted python dict."""

        try:
            n = src["name"]
            e = src["content"]
            if(type(n) == str and type(e) == list):                         # the entry associated with the item must be a list
                for o in e:
                    try: o["id_str"]                                        # entries in the list must be dictionaries with the key "id_str"
                    except (TypeError, KeyError): raise InvalidFormatError 
                self.name = n
                self.content = e
                return
            else:
                raise InvalidFormatError
        except (InvalidFormatError, TypeError, KeyError):
            raise InvalidFormatError("the given dict was not properly formatted.")

    def itemPos(self, id : str) -> int | None:

        """get the index of an item within the list. throw an exception if its not listed."""

        if id == "": raise EmptyIDError("'id_str' can't be an empty string. this error is most likely caused by an invalid value given to a model.")

        c_ind = 0
        l_ind = 0
        ids = id.strip()

        # iteratively compare each character in input and the list item, return where the input is (or should be inserted)
        while True:
            
            if l_ind < len(self.content): ts = self.content[l_ind]["id_str"].strip()

            if l_ind == len(self.content):
                break # this automatically breaks the execution if the list index is at the end of the list.
            elif c_ind >= len(ts):
                l_ind+=1
                c_ind = 0                           # reset the character index to prevent leaks after size mismatch
                continue
            else:
                c = (ids)[c_ind]
                ic = ts[c_ind]

            if c > ic:
                l_ind+=1                            # no match, check the next item in the list
            elif c == ic:
                c_ind+=1                            # the characters match. we can move on to the next character
                if c_ind == len((ids)):
                    if c_ind == len(ts):

                        # if there are no more characters left to match, and the input and item strings are the same length; the input has been found.
                        return l_ind     # return the current list index.
                    break
            elif c < ic: 
                # this item and the others after it come after the input alphabetically. if we reached here, the input is not in the list.
                break
                
        # report the failed index number for insertion operations
        raise ItemNotFoundError(f"the given item with the id '{ids}' ({(ids)}) was not found. itemPos() stopped checking at index {l_ind}.", l_ind)

            
    def addItem(self, item : dict) -> None:

        """add a new item to the list, throw ItemExistsError if an item with the same id is already listed."""

        try: 
            i = self.itemPos(item["id_str"])
            
            # item's id string is already in the list. adding fails.
            raise ItemExistsError(f"the given item with id '{item["id_str"]}' conflicts with another item in this list at index {i}.", i)
        except ItemNotFoundError as e:
            self.content.insert(e.args[1], item)          # item doesnt exist, insert in the list

    def modifyItem(self, item : dict) -> None:

        """modify an already existing item in the list. itemPos throws ItemNotFoundError if it isn't listed."""

        i = self.itemPos(item["id_str"])
        self.content[i if i != None else 0] = item

    def removeItem(self, id : str) -> None:

        """modify an already existing item in the list. itemPos throws ItemNotFoundError if it isn't listed."""

        i = self.itemPos(id)
        self.content.pop(i if i != None else 0) 

    def save(self, _filename : str) -> None:

        """save the list into a json file."""

        with open(_filename, 'w+', encoding="utf-8") as f:
            try: j = json.load(f)
            except json.decoder.JSONDecodeError as e:
                j = {}
            j[self.name] = self.content
            json.dump(j, f, ensure_ascii=False, indent=2)    # dump into the same file  