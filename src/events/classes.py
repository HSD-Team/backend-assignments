from pydantic import BaseModel, Field, field_validator
from datetime import datetime
import re

from ..utils import sortedlist, misc
from ..members import classes as mem
from ..main import root

class CapacityFullError(Exception): pass
class AlreadyRegisteredError(Exception): pass
class MemberNotFoundError(Exception): pass
class MemberValueError(ValueError): pass

class EventBase(BaseModel):

    """base class for events with a title, date and quota."""

    title: str = Field(default="", min_length=3, title="Title")
    date: str
    quota: int = -1                # negative value means infinite quota

    @field_validator("quota")
    @classmethod
    def quota_val(cls, v: int) -> int:
        if cls != EventBase or v < 0: return v
        elif v >= 1: return v
        else: raise ValueError("quota for an event must be at least 1.")

    @field_validator("date")
    @classmethod
    def date_val(cls, _date: str) -> str:
        if _date == "" : return datetime.now().isoformat()
        try: return datetime.strptime(_date, "%d/%m/%Y, %H:%M").isoformat()
        except ValueError: return datetime.fromisoformat(_date).isoformat()

    def dumpWithID(self) -> dict:

        """dumps this model into a dict with a generated id."""

        r = self.model_dump()
        r["id_str"] = re.sub(r"\W+", "_", self.date) + "_" + misc.formatID(self.title)
        return r

class Event(EventBase):

    """complete event class with the attributes inaccessible to the user."""

    id_str: str = ""
    members: sortedlist.SortedList

    def register(self, member : mem.MemberBase) -> mem.Member:
    
            """try to add a member into the member list."""

            # quota check
            if self.quota == 0:
                raise CapacityFullError(f"the event '{self.title}' doesn't accept any more members.") 

            try: 
                mem_d = member.dumpWithID()
                
                self.members.addItem(mem_d)
                if self.quota > 0: self.quota -= 1
                root.modifyItem(self.model_dump())
    
                return mem.Member(**mem_d)

            except sortedlist.ItemExistsError:
                raise AlreadyRegisteredError(f"the member with the id '{mem_d["id_str"]}' has been registered to this event already.")

            # this exception is thrown almost always due to the formatID function 
            # in utils/misc.py returning an empty string upon
            # receiving a badly formatted string parameter. in this case, member.name
            except sortedlist.EmptyIDError:
                raise MemberValueError(f"invalid value for member.name: '{member.name}'. member names can only contain letters, numbers and spaces.")
    
    def modify(self, id: str, member : mem.MemberBase) -> mem.Member:
    
            """try to modify a registered member. throw MemberNotFoundError if the member doesn't exist."""
            
            try:
                mem_d = member.dumpWithID()

                # this function is meant to modify a member at a specific url. 
                # if the user wants to change the name of the member (which directly
                # changes the id string), the entry with the old id is removed first,
                # and then a new entry is added with the correct id.
                if mem_d["id_str"] != "" and mem_d["id_str"] != id:
                    self.members.removeItem(id)
                    self.members.addItem(mem_d)

                # if the id doesnt change, just modifyItem is called.
                else:
                    self.members.modifyItem(mem_d)
                
                root.modifyItem(self.model_dump())
                return mem.Member(**mem_d)
            
            except sortedlist.ItemNotFoundError:
                raise MemberNotFoundError(f"a member with id '{id}' could not be found and thus can't be modified.")
            except sortedlist.ItemExistsError:
                raise AlreadyRegisteredError(f"a member with id '{mem_d["id_str"]}' already exists. renaming the member with id '{id}' failed.")
            except sortedlist.EmptyIDError:
                raise MemberValueError(f"invalid value for member.name: '{member.name}'. member names can only contain letters, numbers and spaces.")
        
    def remove(self, id: str) -> None:
    
            """try to remove a registered member from the list. throw MemberNotFoundError if the member doesn't exist."""
    
            try:            
                self.members.removeItem(id)
                if self.quota >= 0: self.quota += 1
                root.modifyItem(self.model_dump())
            
            except (sortedlist.ItemNotFoundError, sortedlist.EmptyIDError):
                raise MemberNotFoundError(f"a member with id '{id}' could not be found and thus can't be removed.")
            
    def save(self) -> None:
    
            """save the guestlist of this event into a json."""
    
            self.members.save(f"{self.title}.json")

