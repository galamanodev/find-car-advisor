"""מודלי שפה: כתיבת ההסברים לקונה. בשלד הדק אין מודל, והטקסט קבוע."""

from src.entities import BuyerToModelProfile, ModelProfile


def explain_model(buyer_profile: BuyerToModelProfile, model_profile: ModelProfile) -> str:
    return f"{model_profile.model_name} מתאים למה שביקשת. זה הסבר קבוע לדוגמה."
