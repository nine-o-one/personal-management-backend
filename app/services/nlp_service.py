import json
import logging
import google.generativeai as genai
from typing import Dict, Any

logger = logging.getLogger(__name__)

class NLPService:
    def __init__(self, api_key: str):
        self.api_key = api_key
        if api_key:
            try:
                genai.configure(api_key=api_key)
                # Using the standard gemini-1.5-flash model
                self.model = genai.GenerativeModel('gemini-3.1-flash')
                logger.info("Gemini API service initialized successfully.")
            except Exception as e:
                logger.error(f"Error configuring Google Generative AI: {e}")
                self.model = None
        else:
            logger.warning("GEMINI_API_KEY is not set. NLPService will use mock fallbacks.")
            self.model = None

    def analyze_diary_content(self, content: str) -> Dict[str, Any]:
        """
        Uses Gemini to extract sentiment (positive/neutral/negative),
        sentiment score (-1.0 to 1.0), category, and list of keywords from a text entry.
        """
        if not content:
            return {
                "sentiment": "neutral",
                "sentiment_score": 0.0,
                "classification_category": "General",
                "keywords": []
            }

        if not self.model:
            logger.info("NLP Service in Mock Mode due to missing config. Mocking analysis.")
            return self._mock_analysis(content)

        prompt = (
            "Analyze the following diary entry. Classify it into a general category, "
            "determine its sentiment, assign a sentiment score between -1.0 (extremely negative) "
            "and 1.0 (extremely positive), and extract key search words. "
            "You MUST respond ONLY with a JSON object containing the following keys:\n"
            "- sentiment: string, must be one of: 'positive', 'neutral', 'negative'\n"
            "- sentiment_score: float, must be between -1.00 and 1.00\n"
            "- classification_category: string, a general category (e.g. Work, Health, Personal, Family, Travel)\n"
            "- keywords: array of strings representing key concepts or tags\n\n"
            f"Diary entry content:\n\"\"\"\n{content}\n\"\"\""
        )

        try:
            response = self.model.generate_content(
                prompt,
                generation_config={"response_mime_type": "application/json"}
            )
            analysis_data = json.loads(response.text.strip())
            
            # Basic validation of returned payload structure
            required_keys = ["sentiment", "sentiment_score", "classification_category", "keywords"]
            for key in required_keys:
                if key not in analysis_data:
                    raise KeyError(f"Missing key '{key}' in Gemini JSON response.")

            # Bound sentiment score
            score = float(analysis_data["sentiment_score"])
            analysis_data["sentiment_score"] = max(-1.0, min(1.0, score))
            
            return analysis_data

        except Exception as e:
            logger.error(f"Failed to perform Gemini API analysis: {e}. Falling back to default data.")
            return self._mock_analysis(content)

    def _mock_analysis(self, content: str) -> Dict[str, Any]:
        """Provides a simple static fallback if Gemini fails or is disabled."""
        lower_content = content.lower()
        
        # Simple heuristics for fallback sentiment
        sentiment = "neutral"
        score = 0.0
        
        positives = ["happy", "great", "excellent", "love", "good", "nice", "fun", "healthy", "excited"]
        negatives = ["sad", "bad", "angry", "sick", "tired", "hurt", "broke", "expensive", "fail"]
        
        pos_count = sum(1 for word in positives if word in lower_content)
        neg_count = sum(1 for word in negatives if word in lower_content)
        
        if pos_count > neg_count:
            sentiment = "positive"
            score = 0.5
        elif neg_count > pos_count:
            sentiment = "negative"
            score = -0.5

        # Heuristic category
        category = "Personal"
        if any(w in lower_content for w in ["gym", "run", "workout", "trail", "exercise"]):
            category = "Health"
        elif any(w in lower_content for w in ["job", "office", "boss", "code", "work"]):
            category = "Work"
        elif any(w in lower_content for w in ["money", "expense", "buy", "income", "price"]):
            category = "Finance"

        # Basic keyword extraction
        words = [w.strip(".,!?\"'") for w in lower_content.split()]
        unique_words = list(set([w for w in words if len(w) > 4]))[:5]

        return {
            "sentiment": sentiment,
            "sentiment_score": score,
            "classification_category": category,
            "keywords": unique_words
        }
