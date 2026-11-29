from pydantic import BaseModel, field_validator
from enum import StrEnum
import re

from ..utils import misc

class MemRank(StrEnum):
    MEMBER = "member"
    ADMIN = "admin"

class MemberBase(BaseModel):

    """base class for members; with a name, major, and rank (member or admin)."""

    name: str = ""
    major: str = ""
    rank: MemRank = MemRank.MEMBER

    def dumpWithID(self) -> dict:

        """dumps this model into a dict with a generated id."""

        r = self.model_dump()
        r["id_str"] = misc.formatID(self.name)
        return r

    @field_validator("major")
    @classmethod
    def major_val(cls, s: str) -> str:
        ss = re.sub(r"^[\W|_]*([\S ]*\w)[\W|_]*$", r"\g<1>", s)
        return re.sub(r"\W+", "_", ss).lower()

class Member(MemberBase):

    """complete class for members, with an id parameter."""

    id_str: str = ""