import uuid
from datetime import date
from typing import List, Optional
from sqlalchemy import select, and_, delete
from app.models.diary import DiaryEntry, DiaryAnalysis
from app.services.nlp_service import NLPService

class DiaryService:
    def __init__(self, db_session_factory, nlp_service: NLPService):
        self.db_session_factory = db_session_factory
        self.nlp_service = nlp_service

    def save_entry(
        self,
        user_id: uuid.UUID,
        entry_date: date,
        title: Optional[str],
        content: str
    ) -> dict:
        """
        Creates or updates a diary entry for a specific date, and triggers
        Gemini NLP analysis to classify sentiment and extract keywords.
        """
        if not content.strip():
            raise ValueError("Diary entry content cannot be empty.")

        with self.db_session_factory() as session:
            # Check if entry already exists for this date
            entry = session.execute(
                select(DiaryEntry).where(
                    and_(DiaryEntry.user_id == user_id, DiaryEntry.entry_date == entry_date)
                )
            ).scalar_one_or_none()

            # Trigger NLP analysis
            analysis_result = self.nlp_service.analyze_diary_content(content)

            if entry:
                # Update existing entry
                entry.title = title
                entry.content = content
                
                # Update or create corresponding analysis
                if entry.analysis:
                    entry.analysis.sentiment = analysis_result["sentiment"]
                    entry.analysis.sentiment_score = analysis_result["sentiment_score"]
                    entry.analysis.classification_category = analysis_result["classification_category"]
                    entry.analysis.keywords = analysis_result["keywords"]
                else:
                    new_analysis = DiaryAnalysis(
                        entry_id=entry.id,
                        sentiment=analysis_result["sentiment"],
                        sentiment_score=analysis_result["sentiment_score"],
                        classification_category=analysis_result["classification_category"],
                        keywords=analysis_result["keywords"]
                    )
                    session.add(new_analysis)
            else:
                # Create a new diary entry
                entry = DiaryEntry(
                    user_id=user_id,
                    entry_date=entry_date,
                    title=title,
                    content=content
                )
                session.add(entry)
                session.flush() # Populate entry.id

                # Create analysis record
                analysis = DiaryAnalysis(
                    entry_id=entry.id,
                    sentiment=analysis_result["sentiment"],
                    sentiment_score=analysis_result["sentiment_score"],
                    classification_category=analysis_result["classification_category"],
                    keywords=analysis_result["keywords"]
                )
                session.add(analysis)

            session.commit()
            session.refresh(entry)
            return entry.to_dict()

    def get_entries(
        self,
        user_id: uuid.UUID,
        category: Optional[str] = None,
        sentiment: Optional[str] = None,
        search_keyword: Optional[str] = None
    ) -> List[dict]:
        """
        Retrieves diary entries with their analysis. Supports filtering by NLP results.
        """
        with self.db_session_factory() as session:
            query = select(DiaryEntry).join(DiaryAnalysis)
            query = query.where(DiaryEntry.user_id == user_id)

            if category:
                query = query.where(DiaryAnalysis.classification_category.ilike(category))
            if sentiment:
                query = query.where(DiaryAnalysis.sentiment == sentiment)
            if search_keyword:
                # GIN index / JSONB contains check for PostgreSQL.
                # In SQLAlchemy, .contains([val]) generates the @> operator for Postgres JSON/JSONB.
                query = query.where(DiaryAnalysis.keywords.contains([search_keyword]))

            query = query.order_by(DiaryEntry.entry_date.desc())
            entries = session.execute(query).scalars().all()
            return [e.to_dict() for e in entries]

    def get_entry(self, user_id: uuid.UUID, entry_id: uuid.UUID) -> Optional[dict]:
        with self.db_session_factory() as session:
            entry = session.get(DiaryEntry, entry_id)
            if not entry or entry.user_id != user_id:
                return None
            return entry.to_dict()

    def delete_entry(self, user_id: uuid.UUID, entry_id: uuid.UUID) -> bool:
        with self.db_session_factory() as session:
            entry = session.get(DiaryEntry, entry_id)
            if not entry or entry.user_id != user_id:
                return False
            session.delete(entry)
            session.commit()
            return True
