import uuid
from datetime import date
from decimal import Decimal
from typing import List, Optional
from sqlalchemy import select, and_, delete
from app.models.finance import FinanceCategory, FinanceSubcategory, FinanceTransaction

class FinanceService:
    def __init__(self, db_session_factory):
        self.db_session_factory = db_session_factory

    # Categories
    def create_category(self, user_id: uuid.UUID, name: str, category_type: str) -> dict:
        if category_type not in ["income", "expense", "both"]:
            raise ValueError("Type must be 'income', 'expense', or 'both'.")

        with self.db_session_factory() as session:
            # Check if name exists for this user
            existing = session.execute(
                select(FinanceCategory).where(
                    and_(FinanceCategory.user_id == user_id, FinanceCategory.name.ilike(name))
                )
            ).scalar_one_or_none()

            if existing:
                raise ValueError(f"Category '{name}' already exists.")

            category = FinanceCategory(
                user_id=user_id,
                name=name,
                type=category_type
            )
            session.add(category)
            session.commit()
            return category.to_dict()

    def get_categories(self, user_id: uuid.UUID, category_type: Optional[str] = None) -> List[dict]:
        with self.db_session_factory() as session:
            query = select(FinanceCategory).where(FinanceCategory.user_id == user_id)
            if category_type:
                query = query.where(FinanceCategory.type == category_type)
            categories = session.execute(query).scalars().all()
            return [c.to_dict() for c in categories]

    # Subcategories
    def create_subcategory(self, category_id: uuid.UUID, name: str) -> dict:
        with self.db_session_factory() as session:
            # Check if category exists
            category = session.get(FinanceCategory, category_id)
            if not category:
                raise ValueError("Category does not exist.")

            # Check if subcategory already exists under this category
            existing = session.execute(
                select(FinanceSubcategory).where(
                    and_(FinanceSubcategory.category_id == category_id, FinanceSubcategory.name.ilike(name))
                )
            ).scalar_one_or_none()

            if existing:
                raise ValueError(f"Subcategory '{name}' already exists in this category.")

            subcategory = FinanceSubcategory(
                category_id=category_id,
                name=name
            )
            session.add(subcategory)
            session.commit()
            return subcategory.to_dict()

    def get_subcategories(self, category_id: uuid.UUID) -> List[dict]:
        with self.db_session_factory() as session:
            subcategories = session.execute(
                select(FinanceSubcategory).where(FinanceSubcategory.category_id == category_id)
            ).scalars().all()
            return [sc.to_dict() for sc in subcategories]

    # Transactions
    def create_transaction(
        self,
        user_id: uuid.UUID,
        amount: float,
        transaction_type: str,
        category_id: uuid.UUID,
        subcategory_id: Optional[uuid.UUID],
        transaction_date: date,
        payment_method: str,
        description: Optional[str]
    ) -> dict:
        if transaction_type not in ["income", "expense"]:
            raise ValueError("Transaction type must be 'income' or 'expense'.")
        if amount <= 0:
            raise ValueError("Amount must be greater than zero.")

        with self.db_session_factory() as session:
            # Verify category
            category = session.get(FinanceCategory, category_id)
            if not category or category.user_id != user_id:
                raise ValueError("Invalid category selected.")

            # Verify subcategory if provided
            if subcategory_id:
                subcategory = session.get(FinanceSubcategory, subcategory_id)
                if not subcategory or str(subcategory.category_id) != category_id:
                    raise ValueError("Invalid subcategory selected.")

            transaction = FinanceTransaction(
                user_id=user_id,
                amount=Decimal(str(amount)),
                type=transaction_type,
                category_id=category_id,
                subcategory_id=subcategory_id,
                transaction_date=transaction_date,
                payment_method=payment_method,
                description=description
            )
            session.add(transaction)
            session.commit()
            # Eager load category/subcategory to prevent serialization issues outside session
            session.refresh(transaction)
            return transaction.to_dict()

    def get_transactions(
        self,
        user_id: uuid.UUID,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        category_id: Optional[uuid.UUID] = None,
        transaction_type: Optional[str] = None
    ) -> List[dict]:
        with self.db_session_factory() as session:
            query = select(FinanceTransaction).where(FinanceTransaction.user_id == user_id)

            if start_date:
                query = query.where(FinanceTransaction.transaction_date >= start_date)
            if end_date:
                query = query.where(FinanceTransaction.transaction_date <= end_date)
            if category_id:
                query = query.where(FinanceTransaction.category_id == category_id)
            if transaction_type:
                query = query.where(FinanceTransaction.type == transaction_type)

            query = query.order_by(FinanceTransaction.transaction_date.desc(), FinanceTransaction.created_at.desc())
            transactions = session.execute(query).scalars().all()
            return [t.to_dict() for t in transactions]

    def delete_transaction(self, user_id: uuid.UUID, transaction_id: uuid.UUID) -> bool:
        with self.db_session_factory() as session:
            tx = session.get(FinanceTransaction, transaction_id)
            if not tx or tx.user_id != user_id:
                return False
            session.delete(tx)
            session.commit()
            return True
