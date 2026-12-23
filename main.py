from datetime import date
from enum import Enum
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Path, Query, Response, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="Grants API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["*"],
)


class GrantType(str, Enum):
    rsu = "RSU"
    option = "OPTION"


class GrantCreate(BaseModel):          # request body
    employee_id: str = Field(min_length=1)
    grant_type: GrantType
    units: int = Field(gt=0)
    grant_date: date


class Grant(GrantCreate):              # response
    id: int


class GrantStore:
    def __init__(self) -> None:
        self.grants: dict[int, Grant] = {}
        self.next_id = 1

    def add(self, data: GrantCreate) -> Grant:
        grant = Grant(id=self.next_id, **data.model_dump())
        self.grants[grant.id] = grant
        self.next_id += 1
        return grant


store = GrantStore()


def get_store() -> GrantStore:
    return store


Store = Annotated[GrantStore, Depends(get_store)]
GrantId = Annotated[int, Path(gt=0)]


def get_grant_or_404(grant_id: GrantId, store: Store) -> Grant:
    grant = store.grants.get(grant_id)
    if grant is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Grant not found")
    return grant


@app.get("/grants", response_model=list[Grant])
def list_grants(
    store: Store,
    employee_id: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
):
    grants = list(store.grants.values())
    if employee_id:
        grants = [g for g in grants if g.employee_id == employee_id]
    return grants[:limit]


@app.get("/grants/{grant_id}", response_model=Grant)
def get_grant(grant: Annotated[Grant, Depends(get_grant_or_404)]):
    return grant


@app.post("/grants", response_model=Grant, status_code=status.HTTP_201_CREATED)
def create_grant(data: GrantCreate, store: Store):
    return store.add(data)


@app.delete("/grants/{grant_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_grant(grant: Annotated[Grant, Depends(get_grant_or_404)], store: Store):
    del store.grants[grant.id]
    return Response(status_code=status.HTTP_204_NO_CONTENT)
