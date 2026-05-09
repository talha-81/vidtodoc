# Tutorial model

from sqlalchemy import Column, String, Text, Integer, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from models.base import BaseModel


class Tutorial(BaseModel):
    """
    Tutorial model for storing generated tutorial content.

    Relationships:
    - job: One-to-one with Job
    - steps: One-to-many with TutorialStep
    """

    __tablename__ = "tutorials"

    job_id = Column(
        UUID(as_uuid=True),
        ForeignKey("jobs.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True,
    )
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=True)
    transcript = Column(Text, nullable=False)
    summary = Column(Text, nullable=True)
    html_path = Column(String(500), nullable=False)
    pdf_path = Column(String(500), nullable=True)
    total_steps = Column(Integer, default=0, nullable=False)

    # Relationships
    job = relationship("Job", back_populates="tutorial")
    steps = relationship(
        "TutorialStep",
        back_populates="tutorial",
        cascade="all, delete-orphan",
        order_by="TutorialStep.step_number",
    )

    # Indexes
    __table_args__ = (
        Index("ix_tutorials_created_at", "created_at"),
        Index("ix_tutorials_title", "title"),
    )

    def __repr__(self):
        return f"<Tutorial(id={self.id}, title={self.title[:50]}, total_steps={self.total_steps})>"
