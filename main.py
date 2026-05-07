from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List
from app.agent_engine import run_mylaluan_agent

app = FastAPI(title="MyLaluan AI V8")
templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

class DisruptionInput(BaseModel):
    line: str
    issue_type: str
    time_period: str
    delay_minutes: int
    affected_stations: List[str]
    weather_condition: str

@app.get("/")
def home(request: Request):
    return templates.TemplateResponse(request, "index.html")

@app.post("/run-agent")
def run_agent(data: DisruptionInput):
    return run_mylaluan_agent(
        line=data.line,
        issue_type=data.issue_type,
        time_period=data.time_period,
        delay_minutes=data.delay_minutes,
        affected_stations=data.affected_stations,
        weather_condition=data.weather_condition,
    )
