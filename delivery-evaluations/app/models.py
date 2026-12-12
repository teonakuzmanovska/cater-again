from app.database import Base
from sqlalchemy import CheckConstraint, Column, Integer, String, Text


class Evaluation(Base):
    __tablename__ = "evaluations"
    __table_args__ = (
        CheckConstraint("rating BETWEEN 1 AND 5", name="evaluation_rating_range"),
        {"schema": "evaluations"},
    )

    id = Column(Integer, primary_key=True)
    company_id = Column(String(64), nullable=False, index=True)
    supplier_id = Column(Integer, nullable=False)
    rating = Column(Integer, nullable=False)
    comment = Column(Text, nullable=True)