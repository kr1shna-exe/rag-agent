from typing import Optional

from pydantic import BaseModel


class UploadRequest(BaseModel):
    documents: list[str]


class UploadResponse(BaseModel):
    documents_ingested: int
    chunks_created: int


class QueryRequest(BaseModel):
    query: str
    conversation_id: Optional[str] = None


class ConversationSummary(BaseModel):
    id: str
    title: str
    created_at: str
    updated_at: str


class MessageRecord(BaseModel):
    id: int
    conversation_id: str
    role: str
    query: Optional[str] = None
    answer: Optional[str] = None
    route: Optional[str] = None
    steps: Optional[list[dict]] = None
    groundedness_score: Optional[float] = None
    is_grounded: Optional[bool] = None
    created_at: str


class ConversationDetail(BaseModel):
    id: str
    title: str
    created_at: str
    updated_at: str
    messages: list[MessageRecord]
