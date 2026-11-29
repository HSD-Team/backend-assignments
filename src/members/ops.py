from fastapi import APIRouter, HTTPException, Request, Depends
from fastapi.responses import JSONResponse

from .classes import MemberBase
from ..utils import sortedlist, defs
from ..events import classes as ev
from ..main import root

async def verify_event(event_id: str) -> int:

    """verifies whether an event with the given id exists, so that the path operations work properly."""

    try: 
        i = int(root.itemPos(event_id) or 0)
    except sortedlist.ItemNotFoundError:
        raise HTTPException(status_code=404, detail=f"an event with the id '{event_id}' was not found.")
    return i

router = APIRouter(prefix="/events/{event_id}/members", dependencies=[Depends(verify_event)])

@router.get("", name="mem_list")
async def listMembersRequest(request: Request, ei: int = Depends(verify_event)):

    """returns a list of all members added to an event. 
    if query parameters are given, the members will be filtered accordingly."""

    event = ev.Event(**root.content[ei])
    r = {"members" : event.members.content}

    # filtering
    filter = dict(request.query_params)
    try:
        if len(filter) > 0:
            l = lambda i: len({k: v for k, v in filter.items() if i[k] == v}) == len(filter)
            r["members"] = [i for i in event.members.content if l(i)]
    except KeyError:
        raise HTTPException(status_code=400, detail=f"invalid filter keys were passed as query parameters.")

    return JSONResponse(content=r, headers=defs.headers)


@router.get("/{id}", name="mem_get")
async def getMemberRequest(id : str, ei: int = Depends(verify_event),):

    """returns a specific member registered to the event with the given id."""

    if id == "": raise HTTPException(status_code=422, detail="the id parameter was empty.")

    try:
        event = ev.Event(**root.content[ei])
        i = event.members.itemPos(id)
        r = event.members.content[i if i != None else 0]
        return JSONResponse(content=r, headers=defs.headers)

    except sortedlist.ItemNotFoundError:
        raise HTTPException(status_code=404, detail=f"a member with the given id '{id}' could not be found.")


@router.post("", name="mem_add")
async def addMemberRequest(memb: MemberBase, request: Request, ei: int = Depends(verify_event)):

    """tries to register a new member into the event."""
    
    try:
        event = ev.Event(**root.content[ei])

        r = event.register(memb)

        # get the new content url to put in the Location header
        loc = str(request.url_for("mem_get", event_id=event.id_str, id=r.id_str))
        headers = defs.headers
        headers["Location"] = loc
        return JSONResponse(status_code=201, content=r.model_dump(), headers=headers)

    except ev.AlreadyRegisteredError as e:
        raise HTTPException(status_code=409, detail=e.args[0])
    except (ev.MemberValueError, ev.CapacityFullError) as e:
        raise HTTPException(status_code=422, detail=e.args[0])


@router.put("/{id}", name="mem_up")
async def modifyMemberRequest(id: str, memb: MemberBase, request: Request, ei: int = Depends(verify_event)):
    
    """tries to modify an already registered member in the event."""

    if id == "": raise HTTPException(status_code=422, detail="the id parameter was empty.")
    
    try:
        event = ev.Event(**root.content[ei])
        r = event.modify(id, memb)

        # get the modified content url to put in the Location header
        loc = str(request.url_for("mem_get", event_id=event.id_str, id=r.id_str))
        headers = defs.headers
        headers["Location"] = loc
        
        return JSONResponse(content=r.model_dump(), headers=headers)       

    except ev.MemberNotFoundError as e:
        raise HTTPException(status_code=404, detail=e.args[0])
    except ev.MemberValueError as e:
        raise HTTPException(status_code=422, detail=e.args[0])


@router.delete("/{id}", name="mem_remove")        
async def deleteMemberRequest(id: str, ei: int = Depends(verify_event)):
    
    """tries to remove an already registered member in the event."""

    if id == "": raise HTTPException(status_code=422, detail="the id parameter was empty.")
    
    try:
        event = ev.Event(**root.content[ei])
        event.remove(id)

        # no content in the response
        headers = defs.headers
        headers.pop("Content-Type")

        return JSONResponse(status_code=204, content=None, headers=headers)
    
    except ev.MemberNotFoundError as e:
        raise HTTPException(status_code=404, detail=e.args[0])