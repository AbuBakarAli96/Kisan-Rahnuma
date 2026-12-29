from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator
import re
class PredictRequest(BaseModel):
    model_config=ConfigDict(extra='forbid',str_strip_whitespace=True)
    crop:Literal['wheat','rice','cotton']
    description:str=Field(min_length=10,max_length=500)
    @field_validator('description')
    @classmethod
    def letters(cls,v):
        if not re.search(r'[a-zA-Z]',v): raise ValueError('Description must contain English letters.')
        return v

class ChatRequest(BaseModel):
    model_config=ConfigDict(extra='forbid',str_strip_whitespace=True)
    query:str=Field(min_length=2,max_length=800)
    crop_context:Literal['wheat','rice','cotton']|None=None
    previous_question:str|None=Field(default=None,max_length=800)
    greeting_period:Literal['morning','afternoon','evening','night']|None=None
