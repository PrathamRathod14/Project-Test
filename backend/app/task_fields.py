from typing import Annotated, Literal

from pydantic import Field, StringConstraints

Priority = Literal["low", "medium", "high"]
Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=160)]
Description = Annotated[str, StringConstraints(max_length=4000)]
NextStep = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=240)]
NextSteps = Annotated[list[NextStep], Field(max_length=6)]
