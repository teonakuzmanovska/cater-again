import httpx
from app.models import Evaluation
from app.schemas import EvaluationCreate
from app.settings import CATALOG_URL
from fastapi import HTTPException
from sqlalchemy.orm import Session


def add_evaluation(
    db: Session,
    evaluation: EvaluationCreate,
    company_id: str,
    token: str
):
    try:
        response = httpx.get(
            f"{CATALOG_URL}/suppliers/{evaluation.supplier_id}",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
    except httpx.RequestError as exc:
        raise HTTPException(503, "Supplier Catalog is unavailable") from exc

    if response.status_code == 404:
        raise HTTPException(404, "Supplier not found")

    if response.status_code != 200:
        raise HTTPException(503, "Could not verify supplier")

    db_evaluation = Evaluation(company_id=company_id, **evaluation.model_dump())
    db.add(db_evaluation)
    db.commit()
    db.refresh(db_evaluation)
    return db_evaluation


def get_evaluations(
    db: Session,
    company_id: str,
    after_id: int = 0
):
    return (
        db.query(Evaluation)
        .filter(
            Evaluation.company_id == company_id,
            Evaluation.id > after_id,
        )
        .order_by(Evaluation.id)
        .limit(100)
        .all()
    )