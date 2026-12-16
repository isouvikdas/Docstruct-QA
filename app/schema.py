from pydantic import BaseModel, Field

class EchoRequest(BaseModel):
    query: str = Field(min_length=1)