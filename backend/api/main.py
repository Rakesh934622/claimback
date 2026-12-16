from fastapi import FastAPI
from api import routes_cases, routes_pack

app = FastAPI(title="ClaimBack")
app.include_router(routes_cases.router)
app.include_router(routes_pack.router)
