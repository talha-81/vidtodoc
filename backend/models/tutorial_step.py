# TutorialStep model

from sqlalchemy import Column, String, Text, Integer, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from models.base import BaseModel


class TutorialStep(BaseModel):
    """
    TutorialStep model for individual steps in a tutorial.

    Relationships:
    - tutorial: Many-to-one with Tutorial
    """

    __tablename__ = "tutorial_steps"

    tutorial_id = Column(
        UUID(as_uuid=True),
        ForeignKey("tutorials.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    step_number = Column(Integer, nullable=False)  # 1-indexed
    timestamp = Column(String(20), nullable=False)  # Format: "00:05:23"
    timestamp_seconds = Column(Integer, nullable=False)  # Timestamp in seconds
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=False)
    image_path = Column(String(500), nullable=True)

    # Relationships
    tutorial = relationship("Tutorial", back_populates="steps")

    # Composite index for efficient ordered retrieval
    __table_args__ = (
        Index(
            "ix_tutorial_steps_tutorial_id_step_number", "tutorial_id", "step_number"
        ),
    )

    def __repr__(self):
        return f"<TutorialStep(id={self.id}, tutorial_id={self.tutorial_id}, step_number={self.step_number}, title={self.title[:30]})>"
