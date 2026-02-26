import asyncio
import json
import logging
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from db.sqlite_db import (
    create_conversation,
    ensure_conversation_tables,
    get_conversation,
    get_conversation_messages,
    init_mock_data,
    is_db_initialized,
    list_conversations,
    save_message,
)
from db.vector_db import is_collection_populated
from models.schemas import (
    ConversationDetail,
    ConversationSummary,
    MessageRecord,
    QueryRequest,
    UploadRequest,
    UploadResponse,
)
from services.graph import agent
from services.ingestion import ingest_documents

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MOCK_MEMO = """CONFIDENTIAL: Q3 2025 Strategic Restructuring Memo
The recent implementation of "Project Phoenix" within our legacy hardware division has yielded mixed short-term results. The initiative, aimed at streamlining supply chain operations in department D_402, led to localized workflow disruptions in late Q3.
However, leadership remains confident. While D_402 experienced temporary operational friction, our cloud infrastructure division (department D_819) continued its strong performance, anchoring the enterprise's gross margins. We project that Project Phoenix will ultimately increase the adjusted EBITDA margin for D_402 by 400 basis points by the end of fiscal year 2026."""


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Initializing databases...")
    if not is_db_initialized():
        logger.info("Loading mock SQL data")
        init_mock_data()
    else:
        logger.info("SQL database already initialized")

    ensure_conversation_tables()

    if not is_collection_populated():
        logger.info("Ingesting mock document into vector store")
        ingest_documents([MOCK_MEMO])
    else:
        logger.info("Vector store already populated")

    logger.info("Startup complete")
    yield


app = FastAPI(
    title="Enterprise Hybrid Data Agent",
    description="Routes natural language queries to SQL, vector search, or both",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _sse_event(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"


async def _stream_agent(query: str, conversation_id: str):
    """Run the LangGraph agent with .stream() and yield SSE events for each node."""
    all_steps = []
    full_answer = ""
    route = "unknown"
    groundedness_score = 0.0
    is_grounded = False

    try:
        for chunk in agent.stream(
            {"query": query, "sources": [], "steps": []},
            stream_mode="updates",
        ):
            for node_name, state_update in chunk.items():
                if "steps" in state_update:
                    for step in state_update["steps"]:
                        all_steps.append(step)
                        yield _sse_event("step", step)

                if node_name == "classify_intent" and "intent" in state_update:
                    route = state_update["intent"]

                if node_name == "synthesize" and "answer" in state_update:
                    full_answer = state_update["answer"]
                    words = full_answer.split(" ")
                    buf = ""
                    for word in words:
                        buf += word + " "
                        if len(buf) >= 15:
                            yield _sse_event("answer_chunk", {"chunk": buf})
                            buf = ""
                            await asyncio.sleep(0.02)
                    if buf:
                        yield _sse_event("answer_chunk", {"chunk": buf})

                if node_name == "evaluate":
                    groundedness_score = state_update.get("groundedness_score", 0.0)
                    is_grounded = state_update.get("is_grounded", False)

    except Exception as e:
        logger.error("Agent stream error: %s", e, exc_info=True)
        yield _sse_event("error", {"message": str(e)})
        return

    yield _sse_event("done", {
        "groundedness_score": groundedness_score,
        "is_grounded": is_grounded,
        "route": route,
        "conversation_id": conversation_id,
    })

    try:
        save_message(conversation_id, "user", query=query)
        save_message(
            conversation_id,
            "assistant",
            answer=full_answer,
            route=route,
            steps_list=all_steps,
            groundedness_score=groundedness_score,
            is_grounded=is_grounded,
        )
    except Exception as e:
        logger.error("Failed to persist conversation: %s", e)


@app.post("/upload", response_model=UploadResponse)
async def upload(request: UploadRequest):
    try:
        doc_count, chunk_count = ingest_documents(request.documents)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Document ingestion error: {e}")

    return UploadResponse(
        documents_ingested=doc_count,
        chunks_created=chunk_count,
    )


@app.post("/request")
async def request_query(request: QueryRequest):
    if not request.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty")

    conv_id = request.conversation_id or str(uuid.uuid4())

    if not request.conversation_id:
        title = request.query[:80] + ("..." if len(request.query) > 80 else "")
        create_conversation(conv_id, title)

    return StreamingResponse(
        _stream_agent(request.query, conv_id),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@app.get("/conversations", response_model=list[ConversationSummary])
async def get_conversations():
    return list_conversations()


@app.get("/conversations/{conv_id}", response_model=ConversationDetail)
async def get_conversation_detail(conv_id: str):
    conv = get_conversation(conv_id)
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")
    messages = get_conversation_messages(conv_id)
    return ConversationDetail(
        id=conv["id"],
        title=conv["title"],
        created_at=conv["created_at"],
        updated_at=conv["updated_at"],
        messages=[MessageRecord(**m) for m in messages],
    )


@app.get("/health")
async def health():
    return {"status": "ok"}
