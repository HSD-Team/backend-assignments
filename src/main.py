from fastapi import FastAPI
from fastapi.responses import JSONResponse
from pydantic_settings import BaseSettings, SettingsConfigDict
 
from .utils import sortedlist, defs

class Settings(BaseSettings):

    app_name: str = "Member API"
    debug: bool = False

    model_config = SettingsConfigDict(
      env_file="../.env",
      env_file_encoding="utf-8",
      case_sensitive=False,
    )

settings = Settings()

root = sortedlist.SortedList(name="root")  # this will be replaced with an actual database later

from .members import ops as mem 
from .events import ops as ev

app = FastAPI()
app.include_router(mem.router)
app.include_router(ev.router)

@app.get("/health", name="status")          # return a static response with the app info, to confirm that the server is alive
async def status():
    r = {"status": "ok",
         "app-name": settings.app_name,
         "debug": settings.debug}
    return JSONResponse(content=r, headers=defs.headers)