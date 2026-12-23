# Grants API

A 4-endpoint FastAPI service for equity grants. Data is held in memory and resets on restart.

## Run

    pip install -r requirements.txt -r requirements-dev.txt
    uvicorn main:app --reload

Swagger docs: http://127.0.0.1:8000/docs

## Test

    pytest -v
