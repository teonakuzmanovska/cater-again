from app.database import get_db
from app.keycloak import bearer_scheme, get_company_id
from app.schemas import EvaluationCreate, EvaluationRead
from app.services import add_evaluation, get_evaluations
from fastapi import APIRouter, Depends, Query, status
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

router = APIRouter(prefix="/evaluations", tags=["Evaluations"])

@router.post("/create", response_model=EvaluationRead, status_code=status.HTTP_201_CREATED)
def create_evaluation(
    data: EvaluationCreate,
    company_id: str = Depends(get_company_id),
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db)
):
    return add_evaluation(db, data, company_id, credentials.credentials)


@router.get("/list", response_model=list[EvaluationRead])
def list_evaluations(
    after_id: int = Query(default=0, ge=0),
    company_id: str = Depends(get_company_id),
    db: Session = Depends(get_db)
):
    return get_evaluations(db, company_id, after_id=after_id)