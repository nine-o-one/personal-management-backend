from flask import Blueprint, request, jsonify, g
from datetime import datetime
from app.containers import inject
from app.services.diary_service import DiaryService
from app.modules.decorators import token_required

diary_bp = Blueprint("diary", __name__, url_prefix="/api/diary")

@diary_bp.route("/entries", methods=["POST"])
@token_required
@inject
def save_entry(diary_service: DiaryService):
    """
    Save / Update Diary Entry
    ---
    tags:
      - Diary Management
    security:
      - Bearer: []
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - date
            - content
          properties:
            date:
              type: string
              format: date
              example: "2026-05-25"
            title:
              type: string
              example: "A productive day coding"
            content:
              type: string
              example: "I successfully designed the backend architecture using Flask, dependency injection, and PostgreSQL. I also set up Gemini API integration for diary entry analysis."
    responses:
      200:
        description: Diary entry saved and analyzed successfully.
        schema:
          type: object
          properties:
            id:
              type: string
            user_id:
              type: string
            entry_date:
              type: string
            title:
              type: string
            content:
              type: string
            analysis:
              type: object
              properties:
                sentiment:
                  type: string
                  example: positive
                sentiment_score:
                  type: number
                  example: 0.8
                classification_category:
                  type: string
                  example: Work
                keywords:
                  type: array
                  items:
                    type: string
                  example: ["Flask", "Gemini API", "architecture"]
      400:
        description: Validation error.
      401:
        description: Unauthorized.
    """
    data = request.get_json() or {}
    date_str = data.get("date")
    title = data.get("title")
    content = data.get("content")

    if not date_str or not content:
        return jsonify({"message": "date and content are required."}), 400

    try:
        entry_date = datetime.strptime(date_str, "%Y-%m-%d").date()
    except ValueError:
        return jsonify({"message": "Invalid date format. Use YYYY-MM-DD."}), 400

    try:
        entry = diary_service.save_entry(g.user_id, entry_date, title, content)
        return jsonify(entry), 200
    except ValueError as e:
        return jsonify({"message": str(e)}), 400


@diary_bp.route("/entries", methods=["GET"])
@token_required
@inject
def get_entries(diary_service: DiaryService):
    """
    List / Search Diary Entries
    ---
    tags:
      - Diary Management
    security:
      - Bearer: []
    parameters:
      - name: category
        in: query
        type: string
        required: false
        description: Filter entries by classification category (e.g. Work, Family)
      - name: sentiment
        in: query
        type: string
        enum: [positive, neutral, negative]
        required: false
        description: Filter entries by sentiment
      - name: keyword
        in: query
        type: string
        required: false
        description: Filter entries by extracted keyword/tag
    responses:
      200:
        description: List of diary entries matching filters.
      401:
        description: Unauthorized.
    """
    category = request.args.get("category")
    sentiment = request.args.get("sentiment")
    keyword = request.args.get("keyword")

    entries = diary_service.get_entries(
        user_id=g.user_id,
        category=category,
        sentiment=sentiment,
        search_keyword=keyword
    )
    return jsonify(entries), 200


@diary_bp.route("/entries/<entry_id>", methods=["GET"])
@token_required
@inject
def get_entry(entry_id, diary_service: DiaryService):
    """
    Get Single Diary Entry Details
    ---
    tags:
      - Diary Management
    security:
      - Bearer: []
    parameters:
      - name: entry_id
        in: path
        type: string
        required: true
        description: UUID of the diary entry
    responses:
      200:
        description: Diary entry and its NLP analysis metrics.
      404:
        description: Diary entry not found or access denied.
      401:
        description: Unauthorized.
    """
    entry = diary_service.get_entry(g.user_id, entry_id)
    if not entry:
        return jsonify({"message": "Diary entry not found."}), 404
    return jsonify(entry), 200


@diary_bp.route("/entries/<entry_id>", methods=["DELETE"])
@token_required
@inject
def delete_entry(entry_id, diary_service: DiaryService):
    """
    Delete a Diary Entry
    ---
    tags:
      - Diary Management
    security:
      - Bearer: []
    parameters:
      - name: entry_id
        in: path
        type: string
        required: true
        description: UUID of the diary entry to delete
    responses:
      200:
        description: Diary entry deleted successfully.
      404:
        description: Diary entry not found or access denied.
      401:
        description: Unauthorized.
    """
    success = diary_service.delete_entry(g.user_id, entry_id)
    if not success:
        return jsonify({"message": "Diary entry not found or access denied."}), 404
    return jsonify({"message": "Diary entry deleted successfully."}), 200
