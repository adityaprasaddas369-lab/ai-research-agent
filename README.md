\# AI Research Agent



!\[Python](https://img.shields.io/badge/Python-3.12-blue)

!\[LangGraph](https://img.shields.io/badge/Agent-LangGraph-green)

!\[FastAPI](https://img.shields.io/badge/API-FastAPI-teal)

!\[LLM](https://img.shields.io/badge/LLM-Qwen2.5-purple)

!\[Database](https://img.shields.io/badge/Database-SQLite-blue)

!\[Docker](https://img.shields.io/badge/Docker-Configured-blue)

!\[Tests](https://img.shields.io/badge/Local%20Tests-29%2F29-brightgreen)



\*\*Developed by Aditya Prasad Das\*\*



\## Project Overview



AI Research Agent is an independent AI engineering

project combining agentic workflows, local language

models, academic information retrieval, evidence

ranking and full-stack application development.



The system generates research plans, retrieves academic

publication metadata and abstracts through Crossref,

ranks candidate sources and conditionally generates

research drafts with source identifiers.



\## Key Features



\- LangGraph-based multi-step agent orchestration

\- Local Qwen2.5 1.5B Instruct model through Ollama

\- AI-generated research query validation

\- Original-question fallback mechanism

\- Crossref academic API integration

\- Publication abstract retrieval

\- DOI and duplicate-title filtering

\- Keyword-based evidence ranking

\- Insufficient-evidence guardrails

\- Structured report and source-ID validation

\- Interactive Streamlit dashboard

\- FastAPI REST backend

\- Optional SQLite research history

\- Downloadable research reports

\- Docker container configuration

\- GitHub Actions CI workflow

\- 29 automated tests



\## Architecture



```mermaid

flowchart TD

&#x20;   A\[User] --> B\[Streamlit frontend]

&#x20;   B --> C\[FastAPI backend]

&#x20;   C --> D\[LangGraph research planner]

&#x20;   D --> E\[Query validation and fallback]

&#x20;   E --> F\[Crossref academic search]

&#x20;   F --> G\[Deduplication and abstract retrieval]

&#x20;   G --> H\[Evidence ranking]

&#x20;   H --> I{Sufficient eligible evidence?}

&#x20;   I -->|Yes| J\[Local Qwen2.5 report generation]

&#x20;   I -->|No| K\[Insufficient evidence response]

&#x20;   J --> L\[Structured source-ID validation]

&#x20;   L --> M\[Unverified draft or withheld response]

&#x20;   K --> C

&#x20;   M --> C

&#x20;   C -->|Optional history| N\[SQLite database]

```



\## Technology Stack



| Category | Technology |

|---|---|

| Programming | Python 3.12 |

| Agent orchestration | LangGraph |

| Local language model | Qwen2.5 1.5B Instruct |

| AI runtime | Ollama |

| Academic retrieval | Crossref REST API |

| Information retrieval | Keyword-based ranking |

| Frontend | Streamlit |

| Backend | FastAPI |

| Database | SQLite |

| Validation | Pydantic |

| Testing | Pytest |

| Containerisation | Docker |

| Continuous integration | GitHub Actions |



\## Local Evaluation



Evaluation performed on Windows on 30 December 2026.



| Test category | Passed |

|---|---:|

| Agent tests | 7/7 |

| Workflow and report tests | 9/9 |

| REST API tests | 7/7 |

| Database tests | 6/6 |

| Total | 29/29 |



Final local automated test duration: 3.93 seconds.



Selected live examples:



| Research topic | Response time |

|---|---:|

| Supply chain management via API | 69.37 s |

| Recommendation systems via dashboard and API | 58.2 s |

| Network intrusion detection with history | 63.1 s |



The agent was also observed withholding generation

when only one source passed the evidence shortlist.



These are individual prototype observations, not a

production performance benchmark or an accuracy claim.



Most automated tests use mocked model and API responses.



\## Run Locally



Requirements:



\- Python 3.12

\- Ollama

\- Internet access for Crossref requests



Install dependencies in Windows PowerShell:



```powershell

py -3.12 -m venv .venv

.\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt

```



Download the model:



```bash

ollama pull qwen2.5:1.5b-instruct

```



Ensure the local Ollama server is running.



Start the backend in the first terminal:



```powershell

.\\.venv\\Scripts\\python.exe -m uvicorn api:app --host 127.0.0.1 --port 8000

```



Start the frontend in a second terminal:



```powershell

.\\.venv\\Scripts\\python.exe -m streamlit run app.py --server.address=127.0.0.1 --theme.base=dark

```



Dashboard: http://127.0.0.1:8501



API documentation: http://127.0.0.1:8000/docs



\## API Endpoints



| Method | Endpoint | Purpose |

|---|---|---|

| GET | / | Application information |

| GET | /health | API health check |

| POST | /research | Execute research workflow |

| GET | /history | List stored reports |

| GET | /history/{run\_id} | Retrieve a stored report |



Example research request:



```json

{

&#x20; "question": "How can AI improve cybersecurity?",

&#x20; "save\_history": false

}

```



\## Research History and Privacy



Research history is optional and saved locally in SQLite.



The database contains saved questions, report findings,

source links, timestamps and response times.



Saved history and local environment files are excluded

from version control.



The application sends search queries to Crossref.

LLM generation is performed by the configured Ollama

service.



\## Automated Testing



```bash

python -m pytest -v

```



The tests cover:



\- Research query relevance and fallback handling

\- API request validation and error handling

\- Source-ID validation

\- Rejection of known placeholder responses

\- Insufficient-evidence routing

\- Database storage and retrieval

\- Optional history saving



\## Docker and CI



```bash

docker build -t ai-research-agent .

docker run --rm ai-research-agent python -m pytest -v

docker run --rm -p 127.0.0.1:8000:8000 ai-research-agent

```



The container packages the API, frontend source and test

suite. Its default command starts the API server.



Full live research inside the container requires a

reachable Ollama service configured using OLLAMA\_BASE\_URL.



The GitHub Actions workflow builds the Docker image,

runs automated tests and performs API smoke tests.



The first cloud workflow must be verified in GitHub Actions.



No cloud hosting or production deployment is claimed.



\## Limitations



\- Keyword ranking does not establish semantic relevance.

\- Abstracts may omit important qualifications.

\- Source-ID validation does not establish factual accuracy.

\- Local LLM responses may contain unsupported claims.

\- The model can generate incomplete research answers.

\- Publication metadata does not guarantee peer review.

\- The API does not include production authentication.

\- Local inference can take approximately one minute per request.



Do not publicly expose this prototype as-is.



\## Future Improvements



\- Semantic retrieval using embeddings

\- Claim-level evidence verification

\- Larger manually evaluated research benchmark

\- PostgreSQL database support

\- Inference performance optimisation

\- Authentication and production rate limiting

\- Cost-controlled cloud deployment



\## Author



\*\*Aditya Prasad Das\*\*



Independent AI Engineering Portfolio Project.



\- GitHub: https://github.com/adityaprasaddas369-lab

\- Portfolio: https://adityaprasaddas369-lab.github.io/

