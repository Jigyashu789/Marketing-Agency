from pydantic import BaseModel
from typing import List, Optional

class QueryRequest(BaseModel):
    query: str

class AgentResponse(BaseModel):
    answer: str
    related_concepts: List[str]
    source_docs: List[str]

class SettingsRequest(BaseModel):
    hf_api_key: str
