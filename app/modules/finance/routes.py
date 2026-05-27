from flask import Blueprint, request, jsonify, g
from datetime import datetime
from app.containers import inject
from app.services.finance_service import FinanceService
from app.modules.decorators import token_required

finance_bp = Blueprint("finance", __name__, url_prefix="/api/finance")

# Categories
@finance_bp.route("/categories", methods=["POST"])
@token_required
@inject
def create_category(finance_service: FinanceService):
    """
    Create a Finance Category
    ---
    tags:
      - Finance Management
    security:
      - Bearer: []
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - name
            - type
          properties:
            name:
              type: string
              example: Housing
            type:
              type: string
              enum: [income, expense, both]
              example: expense
    responses:
      201:
        description: Category created successfully.
      400:
        description: Validation error.
      401:
        description: Unauthorized.
    """
    data = request.get_json() or {}
    name = data.get("name")
    category_type = data.get("type")

    if not name or not category_type:
        return jsonify({"message": "name and type are required."}), 400

    try:
        category = finance_service.create_category(g.user_id, name, category_type)
        return jsonify(category), 201
    except ValueError as e:
        return jsonify({"message": str(e)}), 400


@finance_bp.route("/categories", methods=["GET"])
@token_required
@inject
def get_categories(finance_service: FinanceService):
    """
    List Finance Categories
    ---
    tags:
      - Finance Management
    security:
      - Bearer: []
    parameters:
      - name: type
        in: query
        type: string
        enum: [income, expense, both]
        required: false
        description: Filter categories by type
    responses:
      200:
        description: List of categories retrieved successfully.
      401:
        description: Unauthorized.
    """
    category_type = request.args.get("type")
    categories = finance_service.get_categories(g.user_id, category_type)
    return jsonify(categories), 200


# Subcategories
@finance_bp.route("/subcategories", methods=["POST"])
@token_required
@inject
def create_subcategory(finance_service: FinanceService):
    """
    Create a Finance Subcategory
    ---
    tags:
      - Finance Management
    security:
      - Bearer: []
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - category_id
            - name
          properties:
            category_id:
              type: string
              example: 550e8400-e29b-41d4-a716-446655440000
            name:
              type: string
              example: Rent
    responses:
      201:
        description: Subcategory created successfully.
      400:
        description: Validation error.
      401:
        description: Unauthorized.
    """
    data = request.get_json() or {}
    category_id = data.get("category_id")
    name = data.get("name")

    if not category_id or not name:
        return jsonify({"message": "category_id and name are required."}), 400

    try:
        subcat = finance_service.create_subcategory(category_id, name)
        return jsonify(subcat), 201
    except ValueError as e:
        return jsonify({"message": str(e)}), 400


@finance_bp.route("/subcategories/<category_id>", methods=["GET"])
@token_required
@inject
def get_subcategories(category_id, finance_service: FinanceService):
    """
    List Subcategories for a Category
    ---
    tags:
      - Finance Management
    security:
      - Bearer: []
    parameters:
      - name: category_id
        in: path
        type: string
        required: true
        description: UUID of the parent category
    responses:
      200:
        description: List of subcategories retrieved.
      401:
        description: Unauthorized.
    """
    try:
        subcat_uuid = category_id
        subcategories = finance_service.get_subcategories(subcat_uuid)
        return jsonify(subcategories), 200
    except ValueError as e:
        return jsonify({"message": str(e)}), 400


# Transactions
@finance_bp.route("/transactions", methods=["POST"])
@token_required
@inject
def create_transaction(finance_service: FinanceService):
    """
    Log a Transaction
    ---
    tags:
      - Finance Management
    security:
      - Bearer: []
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - amount
            - type
            - category_id
            - transaction_date
            - payment_method
          properties:
            amount:
              type: number
              example: 45.50
            type:
              type: string
              enum: [income, expense]
              example: expense
            category_id:
              type: string
              example: 550e8400-e29b-41d4-a716-446655440000
            subcategory_id:
              type: string
              example: 550e8400-e29b-41d4-a716-446655440001
            transaction_date:
              type: string
              format: date
              example: "2026-05-25"
            payment_method:
              type: string
              example: credit_card
            description:
              type: string
              example: Weekly grocery shopping at supermarket
    responses:
      201:
        description: Transaction logged successfully.
      400:
        description: Validation error.
      401:
        description: Unauthorized.
    """
    data = request.get_json() or {}
    amount = data.get("amount")
    transaction_type = data.get("type")
    category_id = data.get("category_id")
    subcategory_id = data.get("subcategory_id")
    date_str = data.get("transaction_date")
    payment_method = data.get("payment_method")
    description = data.get("description")

    if not amount or not transaction_type or not category_id or not date_str or not payment_method:
        return jsonify({"message": "amount, type, category_id, transaction_date, and payment_method are required."}), 400

    try:
        tx_date = datetime.strptime(date_str, "%Y-%m-%d").date()
    except ValueError:
        return jsonify({"message": "Invalid date format. Use YYYY-MM-DD."}), 400

    try:
        tx = finance_service.create_transaction(
            user_id=g.user_id,
            amount=float(amount),
            transaction_type=transaction_type,
            category_id=category_id,
            subcategory_id=subcategory_id,
            transaction_date=tx_date,
            payment_method=payment_method,
            description=description
        )
        return jsonify(tx), 201
    except ValueError as e:
        return jsonify({"message": str(e)}), 400


@finance_bp.route("/transactions", methods=["GET"])
@token_required
@inject
def get_transactions(finance_service: FinanceService):
    """
    List / Filter Transactions
    ---
    tags:
      - Finance Management
    security:
      - Bearer: []
    parameters:
      - name: start_date
        in: query
        type: string
        format: date
        required: false
        description: Filter transactions starting from this date (YYYY-MM-DD)
      - name: end_date
        in: query
        type: string
        format: date
        required: false
        description: Filter transactions up to this date (YYYY-MM-DD)
      - name: category_id
        in: query
        type: string
        required: false
        description: Filter by category UUID
      - name: type
        in: query
        type: string
        enum: [income, expense]
        required: false
        description: Filter by type
    responses:
      200:
        description: List of transactions.
      400:
        description: Date parsing error.
      401:
        description: Unauthorized.
    """
    start_str = request.args.get("start_date")
    end_str = request.args.get("end_date")
    category_id = request.args.get("category_id")
    tx_type = request.args.get("type")

    start_date = None
    end_date = None

    try:
        if start_str:
            start_date = datetime.strptime(start_str, "%Y-%m-%d").date()
        if end_str:
            end_date = datetime.strptime(end_str, "%Y-%m-%d").date()
    except ValueError:
        return jsonify({"message": "Invalid date format. Use YYYY-MM-DD."}), 400

    txs = finance_service.get_transactions(
        user_id=g.user_id,
        start_date=start_date,
        end_date=end_date,
        category_id=category_id,
        transaction_type=tx_type
    )
    return jsonify(txs), 200


@finance_bp.route("/transactions/<transaction_id>", methods=["DELETE"])
@token_required
@inject
def delete_transaction(transaction_id, finance_service: FinanceService):
    """
    Delete a Transaction
    ---
    tags:
      - Finance Management
    security:
      - Bearer: []
    parameters:
      - name: transaction_id
        in: path
        type: string
        required: true
        description: UUID of the transaction to delete
    responses:
      200:
        description: Transaction deleted successfully.
      404:
        description: Transaction not found or access denied.
      401:
        description: Unauthorized.
    """
    success = finance_service.delete_transaction(g.user_id, transaction_id)
    if not success:
        return jsonify({"message": "Transaction not found or access denied."}), 404
    return jsonify({"message": "Transaction deleted successfully."}), 200
