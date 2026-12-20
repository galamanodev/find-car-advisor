"""ניתוח תמונות: מסווג כל תמונה של המודעה כפגועה או תקינה, ומחשב את מצב הרכב.

מסנן התמונות יגיע בפיצ'ר 8. עד אז, כל תמונה שאפשר לקרוא נחשבת רלוונטית.
"""

import hashlib
import logging
import os
from pathlib import Path

from src.entities import CarCondition, ImageAnalysis, ImageResult
from src.image_analysis.classifier import DamageClassifier, UnreadableImageError

logger = logging.getLogger(__name__)


def analyze_images(
    images: list[Path], classifier: DamageClassifier | None, heatmap_dir: Path
) -> ImageAnalysis:
    """classifier הוא None כשהמודל לא נטען. אז אף תמונה לא מסווגת, והתוצאה אומרת את זה."""
    if classifier is None:
        return ImageAnalysis(
            images=[
                ImageResult(image=image, relevant=False, skip_reason="classifier_failed")
                for image in images
            ],
            condition=CarCondition(damage=0, damaged_images=0),
            classifier_failed=True,
        )

    results = [_analyze_one(image, classifier, heatmap_dir) for image in images]
    analyzed = [result for result in results if result.label]
    return ImageAnalysis(
        images=results,
        # התמונה הכי פגועה קובעת: נזק אחד הוא נזק, גם אם יש הרבה תמונות נקיות.
        condition=CarCondition(
            damage=max((result.damage_probability for result in analyzed), default=0),
            damaged_images=sum(result.label == "damaged" for result in analyzed),
        ),
    )


def _analyze_one(image: Path, classifier: DamageClassifier, heatmap_dir: Path) -> ImageResult:
    try:
        probability = classifier.damage_probability(image)
    except UnreadableImageError:
        return ImageResult(image=image, relevant=False, skip_reason="unreadable")
    except Exception:
        # שגיאה לא צפויה בתמונה אחת לא מפילה את כל המודעה. לקונה היא נראית כמו תמונה שלא נקראה.
        logger.exception("שגיאה לא צפויה בסיווג של %s", image.name)
        return ImageResult(image=image, relevant=False, skip_reason="unreadable")

    if probability < classifier.threshold:
        return ImageResult(
            image=image, relevant=True, label="clean", damage_probability=probability
        )

    return ImageResult(
        image=image,
        relevant=True,
        label="damaged",
        damage_probability=probability,
        heatmap=_draw_heatmap(image, classifier, heatmap_dir),
    )


def _draw_heatmap(image: Path, classifier: DamageClassifier, heatmap_dir: Path) -> Path | None:
    """מפת החום של תמונה פגועה. אם הציור נכשל, התמונה נשארת פגועה, רק בלי מפת חום."""
    heatmap = _heatmap_path(image, classifier, heatmap_dir)
    if heatmap.exists():
        return heatmap
    # כותבים לקובץ זמני ורק בסוף מעבירים, כדי שקובץ חלקי לא יוצג אף פעם.
    partial = heatmap.with_name(f"{heatmap.stem}.partial.png")
    try:
        heatmap_dir.mkdir(parents=True, exist_ok=True)
        classifier.save_heatmap(image, partial)
        os.replace(partial, heatmap)
    except Exception:
        logger.exception("מפת החום של %s לא נוצרה", image.name)
        return None
    return heatmap


def _heatmap_path(image: Path, classifier: DamageClassifier, heatmap_dir: Path) -> Path:
    """שם קבוע לכל תמונה ולכל מודל: אותה תמונה לא מצוירת פעמיים, ומודל חדש מצייר מחדש."""
    key = f"{classifier.model_id}:{image.resolve()}"
    return heatmap_dir / f"{hashlib.sha256(key.encode()).hexdigest()[:16]}.png"
