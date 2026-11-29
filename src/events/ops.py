from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse

from .classes import EventBase, Event
from ..utils import sortedlist, defs, misc
from ..members import classes as mem
from ..main import root

router = APIRouter(prefix="/events")

@router.get("", name="events_list")
async def listEventsRequest():

    """returns an ordered list of all the events in the database. the member lists are omitted in the response body."""

    # replace the 'members' entries with placeholder strings showing the member count  
    l = lambda d: d | {"members" : f"[...] ({len(d["members"]["content"])} members)"}
    r = [l(i) for i in root.content]

    return JSONResponse(content=r, headers=defs.headers)

@router.get("/{id}", name="event_get")
async def getEventRequest(id: str):

    """returns the details and the member list of a specific event in the database."""

    if id == "": raise HTTPException(status_code=422, detail="the id parameter was empty.")

    # 'i' can technically be None when exceptions occur in itemPos even though the execution 
    # wouldn't reach the part where it could cause a TypeError. still, the editor will
    # display an error because it looks like None is being passed as a list index below.
    # the int(i or 0) expression fixes that.
    try:
        i = root.itemPos(id)
        r = root.content[int(i or 0)]
        return JSONResponse(content=r, headers=defs.headers)

    except sortedlist.ItemNotFoundError:
        raise HTTPException(status_code=404, detail=f"an event with the id '{id}' could not be found.")

@router.post("", name="event_create")
async def createEventRequest(event: EventBase, request: Request):

    """tries to create a new event."""

    try:
        event_d = event.dumpWithID()
        event_d["members"] = {"name" : misc.formatID(event.title), "content" : []}
        root.addItem(event_d)

        # get the new content url to put in the Location header
        loc = str(request.url_for("event_get", id=event_d["id_str"]))
        headers = defs.headers
        headers["Location"] = loc
        return JSONResponse(status_code=201, content=event_d, headers=headers)

    except sortedlist.ItemExistsError:
        raise HTTPException(status_code=409, detail=f"an event with the id '{event_d["id_str"]}' already exists.")

    # this exception is thrown almost always due to the formatID function 
    # in utils/misc.py returning an empty string upon receiving a badly 
    # formatted string parameter. in this case, event.title
    except sortedlist.EmptyIDError:
        raise HTTPException(status_code=422, detail=f"invalid value for event.title: '{event.title}'. event titles can only contain letters, numbers and spaces.")

@router.put("/{id}", name="event_up")
async def modifyEventRequest(event: EventBase, id: str, request: Request):

    """tries to modify an existing event. if the title of an existing event is changed, the id is changed as well."""

    if id == "": raise HTTPException(status_code=422, detail="the id parameter was empty.")

    try:
        event_d = event.dumpWithID()
        event_d["members"] = root.content[int(root.itemPos(id) or 0)]["members"]

        event_d["quota"] -= len(event_d["members"]["content"])
        if event_d["quota"] < 0: raise ValueError
        
        stat_code = 200 

        # if the title of an existing event is changed, the old id is removed
        # and the new id gets added with the contents of the deleted entry.
        # at this point, the response status code is changed to 201. 
        if event_d["id_str"] != "" and event_d["id_str"] != id:
            root.removeItem(id)
            root.addItem(event_d)
            stat_code = 201
        else:
            root.modifyItem(event_d)

        # get the modified content url to put in the Location header
        loc = str(request.url_for("event_get", id=event_d["id_str"]))
        headers = defs.headers
        headers["Location"] = loc
        return JSONResponse(status_code=stat_code, content=event_d, headers=headers)

    except sortedlist.ItemNotFoundError:
        raise HTTPException(status_code=404, detail=f"an event with id '{id}' could not be found and thus can't be modified.")    
    except sortedlist.ItemExistsError:
        raise HTTPException(status_code=409, detail=f"an event with id '{event_d["id_str"]}' already exists. renaming the event with id '{id}' failed.")
    except sortedlist.EmptyIDError:
        raise HTTPException(status_code=422, detail=f"invalid value for event.title: '{event.title}'. event titles can only contain letters, numbers and spaces.")
    except ValueError:
        raise HTTPException(status_code=422, detail=f"invalid value for event.quota: '{event.quota}'. the given quota was smaller than the number of registered members.")

@router.delete("/{id}", name="event_remove")
async def deleteEventRequest(id: str):

    """tries to remove an existing event."""

    if id == "": raise HTTPException(status_code=422, detail="the id parameter was empty.")

    try:
        root.removeItem(id)

        # response should have no content
        headers = defs.headers
        headers.pop("Content-Type")
        return JSONResponse(status_code=204, content=None, headers=headers)

    except sortedlist.ItemNotFoundError:
        raise HTTPException(status_code=404, detail=f"an event with id '{id}' could not be found and thus can't be removed.")

