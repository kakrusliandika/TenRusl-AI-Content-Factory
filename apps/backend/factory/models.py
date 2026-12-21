from typing import Literal
from pydantic import BaseModel, Field, StringConstraints, field_validator
from typing_extensions import Annotated

Text = Annotated[str, StringConstraints(strip_whitespace=True,min_length=1,max_length=500)]
class Source(BaseModel):
    title: Text
    url: Annotated[str, StringConstraints(max_length=1000,pattern=r"^https?://[^\s]+$")]

class JobInput(BaseModel):
    title: Annotated[str,StringConstraints(strip_whitespace=True,min_length=3,max_length=100)]
    brief: Annotated[str,StringConstraints(strip_whitespace=True,min_length=3,max_length=4000)]
    language: Literal["id","en"]="id"
    prompts: dict[Literal["brief","script","visual","production","publishing"],str] = Field(default_factory=dict,max_length=5)
    script: list[Text] = Field(default_factory=list,max_length=12)
    sources: list[Source] = Field(default_factory=list,max_length=10)
    mode: Literal["template","local_ai"]="template"
    @field_validator("prompts")
    @classmethod
    def validate_prompts(cls,v):
        if any(len(x)>6000 for x in v.values()):
            raise ValueError("Prompt maximum 6000 characters")
        return v

class ScriptInput(BaseModel):
    script: list[Text] = Field(min_length=1,max_length=12)
class Login(BaseModel):
    username: str = Field(max_length=100)
    password: str = Field(max_length=512)
class Approval(BaseModel):
    confirm: Literal[True]
    scheduled: int | None = Field(default=None,ge=0,le=4102444800)
class PublishRecord(BaseModel):
    platform: Literal["youtube","tiktok","facebook","instagram","threads","snackvideo"]
    reference: Annotated[str,StringConstraints(strip_whitespace=True,min_length=1,max_length=500)]
    confirm: Literal[True]
