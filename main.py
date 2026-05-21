from fastapi import FastAPI
from scalar_fastapi import get_scalar_api_reference
from APP.API.auth import router

app = FastAPI()

### Scalar API Documentation
app.include_router(router)
@app.get("/scalar", include_in_schema=False)
async def scalar_html():
    return get_scalar_api_reference(
        openapi_url=app.openapi_url,
        title=app.title,
        custom_css="""
        .dark-mode {
            --scalar-background-1: #000000 !important;
            --scalar-background-2: #0f0f0f !important;
            --scalar-background-3: #1a1a1a !important;
        }
        """,
    )