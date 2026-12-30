<br/><br/>
<img src="frontend/src/your-subs.svg" alt="YourSubs" width="210" height="40"/>
<br/><br/><br/>

**Pre-selected list of YouTube channels in one feed, without the Shorts.**

Shows recent videos and livestreams, newest first, with upcoming streams placed by their scheduled start. The backend pulls from the YouTube Data API once an hour and serves the last saved feed with its timestamp.

## Built with

**Backend:** FastAPI, Uvicorn, HTTPX, Pydantic, Python 3.12, uv  
**Frontend:** React 19, TypeScript, Vite  
**Infra:** Docker, nginx, YouTube Data API v3
