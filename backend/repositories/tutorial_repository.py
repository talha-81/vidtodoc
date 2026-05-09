# Repository for Tutorial database operations

from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session, joinedload
from sqlalchemy.exc import SQLAlchemyError
import uuid

from models import Tutorial, TutorialStep
from utils.logger import logger


class TutorialRepository:
    """Handles all database operations for tutorials"""

    @staticmethod
    def create_tutorial(
        db: Session,
        job_id: uuid.UUID,
        title: str,
        transcript: str,
        html_path: str,
        description: Optional[str] = None,
        summary: Optional[str] = None,
        pdf_path: Optional[str] = None,
    ) -> Tutorial:
        """Create a new tutorial"""
        try:
            tutorial = Tutorial(
                job_id=job_id,
                title=title,
                description=description,
                transcript=transcript,
                summary=summary,
                html_path=html_path,
                pdf_path=pdf_path,
                total_steps=0,
            )

            db.add(tutorial)
            db.commit()
            db.refresh(tutorial)

            logger.info(f"Created tutorial: {tutorial.id} for job {job_id}")
            return tutorial

        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"Error creating tutorial: {e}")
            raise

    @staticmethod
    def get_tutorial(db: Session, tutorial_id: uuid.UUID) -> Optional[Tutorial]:
        """Get tutorial by ID with all related data"""
        try:
            tutorial = (
                db.query(Tutorial)
                .options(joinedload(Tutorial.steps), joinedload(Tutorial.job))
                .filter(Tutorial.id == tutorial_id)
                .first()
            )

            if tutorial:
                logger.info(f"Retrieved tutorial: {tutorial_id}")
            else:
                logger.warning(f"Tutorial not found: {tutorial_id}")

            return tutorial

        except SQLAlchemyError as e:
            logger.error(f"Error retrieving tutorial {tutorial_id}: {e}")
            raise

    @staticmethod
    def get_tutorial_by_job(db: Session, job_id: uuid.UUID) -> Optional[Tutorial]:
        """Get tutorial by job ID"""
        try:
            tutorial = (
                db.query(Tutorial)
                .options(joinedload(Tutorial.steps))
                .filter(Tutorial.job_id == job_id)
                .first()
            )

            if tutorial:
                logger.info(f"Retrieved tutorial for job: {job_id}")
            else:
                logger.warning(f"Tutorial not found for job: {job_id}")

            return tutorial

        except SQLAlchemyError as e:
            logger.error(f"Error retrieving tutorial for job {job_id}: {e}")
            raise

    @staticmethod
    def _apply_tutorial_ordering(query, order_by: str):
        """Apply ordering to tutorial query"""
        if order_by == "created_at":
            return query.order_by(Tutorial.created_at.desc())
        elif order_by == "title":
            return query.order_by(Tutorial.title)
        return query

    @staticmethod
    def get_all_tutorials(
        db: Session, skip: int = 0, limit: int = 100, order_by: str = "created_at"
    ) -> List[Tutorial]:
        """Get all tutorials with pagination"""
        try:
            query = db.query(Tutorial).options(joinedload(Tutorial.steps))
            query = TutorialRepository._apply_tutorial_ordering(query, order_by)
            tutorials = query.offset(skip).limit(limit).all()

            logger.info(f"Retrieved {len(tutorials)} tutorials")
            return tutorials

        except SQLAlchemyError as e:
            logger.error(f"Error retrieving tutorials: {e}")
            raise

    @staticmethod
    def _update_tutorial_fields(tutorial: Tutorial, **kwargs):
        """Update tutorial fields from kwargs"""
        if kwargs.get("title") is not None:
            tutorial.title = kwargs["title"]
        if kwargs.get("description") is not None:
            tutorial.description = kwargs["description"]
        if kwargs.get("summary") is not None:
            tutorial.summary = kwargs["summary"]
        if kwargs.get("pdf_path") is not None:
            tutorial.pdf_path = kwargs["pdf_path"]

    @staticmethod
    def update_tutorial(
        db: Session,
        tutorial_id: uuid.UUID,
        title: Optional[str] = None,
        description: Optional[str] = None,
        summary: Optional[str] = None,
        pdf_path: Optional[str] = None,
    ) -> Optional[Tutorial]:
        """Update tutorial fields"""
        try:
            tutorial = TutorialRepository.get_tutorial(db, tutorial_id)
            if not tutorial:
                logger.warning(f"Tutorial {tutorial_id} not found for update")
                return None

            TutorialRepository._update_tutorial_fields(
                tutorial,
                title=title,
                description=description,
                summary=summary,
                pdf_path=pdf_path,
            )

            db.commit()
            db.refresh(tutorial)

            logger.info(f"Updated tutorial: {tutorial_id}")
            return tutorial

        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"Error updating tutorial: {e}")
            raise

    @staticmethod
    def delete_tutorial(db: Session, tutorial_id: uuid.UUID) -> bool:
        """Delete a tutorial (cascades to steps)"""
        try:
            tutorial = db.query(Tutorial).filter(Tutorial.id == tutorial_id).first()

            if not tutorial:
                logger.warning(f"Tutorial {tutorial_id} not found for deletion")
                return False

            db.delete(tutorial)
            db.commit()

            logger.info(f"Deleted tutorial: {tutorial_id}")
            return True

        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"Error deleting tutorial: {e}")
            raise

    @staticmethod
    def _format_timestamp(timestamp: float) -> str:
        """Format timestamp as HH:MM:SS"""
        hours = int(timestamp // 3600)
        minutes = int((timestamp % 3600) // 60)
        seconds = int(timestamp % 60)
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"

    @staticmethod
    def _update_tutorial_step_count(db: Session, tutorial_id: uuid.UUID):
        """Update tutorial's total_steps count"""
        tutorial = db.query(Tutorial).filter(Tutorial.id == tutorial_id).first()
        if tutorial:
            tutorial.total_steps = (
                db.query(TutorialStep)
                .filter(TutorialStep.tutorial_id == tutorial_id)
                .count()
            )
            db.commit()

    @staticmethod
    def add_tutorial_step(
        db: Session,
        tutorial_id: uuid.UUID,
        step_number: int,
        timestamp: float,
        title: str,
        description: str = "",
        timestamp_seconds: Optional[int] = None,
        image_path: Optional[str] = None,
    ) -> TutorialStep:
        """Add a step to a tutorial"""
        try:
            timestamp_str = TutorialRepository._format_timestamp(timestamp)

            step = TutorialStep(
                tutorial_id=tutorial_id,
                step_number=step_number,
                timestamp=timestamp_str,
                timestamp_seconds=timestamp_seconds or int(timestamp),
                title=title,
                description=description,
                image_path=image_path,
            )

            db.add(step)
            db.commit()
            db.refresh(step)

            TutorialRepository._update_tutorial_step_count(db, tutorial_id)

            logger.info(f"Added step {step_number} to tutorial {tutorial_id}")
            return step

        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"Error adding tutorial step: {e}")
            raise

    @staticmethod
    def _create_step_from_data(tutorial_id: uuid.UUID, step_data: Dict) -> TutorialStep:
        """Create TutorialStep object from data dict"""
        timestamp = step_data.get("timestamp", 0.0)
        timestamp_str = TutorialRepository._format_timestamp(timestamp)

        return TutorialStep(
            tutorial_id=tutorial_id,
            step_number=step_data["step_number"],
            timestamp=timestamp_str,
            timestamp_seconds=step_data.get("timestamp_seconds", int(timestamp)),
            title=step_data["title"],
            description=step_data["description"],
            image_path=step_data.get("image_path"),
        )

    @staticmethod
    def create_tutorial_steps(
        db: Session, tutorial_id: uuid.UUID, steps_data: List[Dict[str, Any]]
    ) -> List[TutorialStep]:
        """Create multiple tutorial steps at once"""
        try:
            steps = [
                TutorialRepository._create_step_from_data(tutorial_id, data)
                for data in steps_data
            ]

            db.add_all(steps)
            db.commit()

            # Update tutorial's total_steps count
            tutorial = db.query(Tutorial).filter(Tutorial.id == tutorial_id).first()
            if tutorial:
                tutorial.total_steps = len(steps)
                db.commit()

            logger.info(f"Created {len(steps)} steps for tutorial {tutorial_id}")
            return steps

        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"Error creating tutorial steps: {e}")
            raise

    @staticmethod
    def get_tutorial_steps(db: Session, tutorial_id: uuid.UUID) -> List[TutorialStep]:
        """Get all steps for a tutorial, ordered by step_number"""
        try:
            steps = (
                db.query(TutorialStep)
                .filter(TutorialStep.tutorial_id == tutorial_id)
                .order_by(TutorialStep.step_number)
                .all()
            )

            logger.info(f"Retrieved {len(steps)} steps for tutorial {tutorial_id}")
            return steps

        except SQLAlchemyError as e:
            logger.error(f"Error retrieving tutorial steps: {e}")
            raise

    @staticmethod
    def get_step_by_number(
        db: Session, tutorial_id: uuid.UUID, step_number: int
    ) -> Optional[TutorialStep]:
        """Get a specific step by its number"""
        try:
            step = (
                db.query(TutorialStep)
                .filter(
                    TutorialStep.tutorial_id == tutorial_id,
                    TutorialStep.step_number == step_number,
                )
                .first()
            )

            return step

        except SQLAlchemyError as e:
            logger.error(f"Error retrieving step: {e}")
            raise

    @staticmethod
    def _update_step_fields(step: TutorialStep, **kwargs):
        """Update step fields from kwargs"""
        if kwargs.get("title") is not None:
            step.title = kwargs["title"]
        if kwargs.get("description") is not None:
            step.description = kwargs["description"]
        if kwargs.get("image_path") is not None:
            step.image_path = kwargs["image_path"]

    @staticmethod
    def update_tutorial_step(
        db: Session,
        step_id: uuid.UUID,
        title: Optional[str] = None,
        description: Optional[str] = None,
        image_path: Optional[str] = None,
    ) -> Optional[TutorialStep]:
        """Update a tutorial step"""
        try:
            step = db.query(TutorialStep).filter(TutorialStep.id == step_id).first()

            if not step:
                logger.warning(f"Step {step_id} not found for update")
                return None

            TutorialRepository._update_step_fields(
                step, title=title, description=description, image_path=image_path
            )

            db.commit()
            db.refresh(step)

            logger.info(f"Updated step: {step_id}")
            return step

        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"Error updating step: {e}")
            raise

    @staticmethod
    def delete_tutorial_step(db: Session, step_id: uuid.UUID) -> bool:
        """Delete a tutorial step"""
        try:
            step = db.query(TutorialStep).filter(TutorialStep.id == step_id).first()

            if not step:
                logger.warning(f"Step {step_id} not found for deletion")
                return False

            tutorial_id = step.tutorial_id
            db.delete(step)
            db.commit()

            TutorialRepository._update_tutorial_step_count(db, tutorial_id)

            logger.info(f"Deleted step: {step_id}")
            return True

        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"Error deleting step: {e}")
            raise

    @staticmethod
    def search_tutorials(
        db: Session, search_query: str, limit: int = 50
    ) -> List[Tutorial]:
        """Search tutorials by title or description"""
        try:
            tutorials = (
                db.query(Tutorial)
                .filter(
                    (Tutorial.title.ilike(f"%{search_query}%"))
                    | (Tutorial.description.ilike(f"%{search_query}%"))
                )
                .limit(limit)
                .all()
            )

            logger.info(f"Found {len(tutorials)} tutorials matching '{search_query}'")
            return tutorials

        except SQLAlchemyError as e:
            logger.error(f"Error searching tutorials: {e}")
            raise
