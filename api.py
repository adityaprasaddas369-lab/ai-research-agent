import time
import logging
import sqlite3

from threading import Lock
from typing import Annotated

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, StringConstraints

from agent import agent
from database import save_run, list_runs, get_run


app = FastAPI(
    title="AI Research Agent API",
    description="Academic research assistant developed by Aditya Prasad Das.",
    version="1.0.0"
)

research_lock = Lock()


class ResearchRequest(BaseModel):

    question: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True,
            min_length=1,
            max_length=1000
        )
    ]

    save_history: bool = False


@app.get("/")
def home():

    return {
        "application": "AI Research Agent",
        "developer": "Aditya Prasad Das",
        "version": "1.0.0"
    }


@app.get("/health")
def health():

    return {"status": "ok"}


@app.post("/research")
def research(request: ResearchRequest):

    if not research_lock.acquire(blocking=False):

        raise HTTPException(
            status_code=429,
            detail="Another research request is running."
        )

    try:

        start = time.perf_counter()

        result = agent.invoke({
            "question": request.question
        })

        elapsed = time.perf_counter() - start

        history_id = None
        history_error = ""

        if request.save_history:

            try:
                history_id = save_run(result, elapsed)

            except sqlite3.Error:
                logging.exception("Database save failed")
                history_error = "Research completed but history was not saved."

        return {
            "status": result["report_status"],
            "response_time_seconds": round(elapsed, 2),
            "history_id": history_id,
            "history_error": history_error,
            "result": result
        }

    except Exception:

        logging.exception("Research workflow failed")

        raise HTTPException(
            status_code=502,
            detail="Research workflow failed. Check local services."
        )

    finally:

        research_lock.release()


@app.get("/history")
def history():

    return list_runs()


@app.get("/history/{run_id}")
def history_details(run_id: int):

    result = get_run(run_id)

    if result is None:

        raise HTTPException(
            status_code=404,
            detail="Research record not found."
        )

    return result