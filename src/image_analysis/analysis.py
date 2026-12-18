"""ניתוח תמונות: מסווג כל תמונה של המודעה כפגועה או תקינה, ומחשב את מצב הרכב.

מסנן התמונות יגיע בפיצ'ר 8. עד אז, כל תמונה שאפשר לקרוא נחשבת רלוונטית.
"""

import hashlib
from pathlib import Path

from src.entities import CarCondition, ImageAnalysis, ImageResult
from src.image_analysis.classifier import DamageClassifier, UnreadableImageError


def analyze_images(
    images: list[Path], classifier: DamageClassifier | None, heatmap_dir: Path
) -> ImageAnalysis:
    """classifier הוא None כשהמודל לא נטען. אז אף תמונה לא מסווגת, והתוצאה אומרת את זה."""
    if classifier is None:
        return ImageAnalysis(
            images=[ImageResult(image=image, relevant=False) for image in images],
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
        unreadable_images=len(results) - len(analyzed),
    )


def _analyze_one(image: Path, classifier: DamageClassifier, heatmap_dir: Path) -> ImageResult:
    try:
        probability = classifier.damage_probability(image)
    except UnreadableImageError:
        return ImageResult(image=image, relevant=False)

    if probability < classifier.threshold:
        return ImageResult(
            image=image, relevant=True, label="clean", damage_probability=probability
        )

    heatmap = heatmap_dir / f"{hashlib.sha256(str(image.resolve()).encode()).hexdigest()[:16]}.png"
    if not heatmap.exists():
        heatmap_dir.mkdir(parents=True, exist_ok=True)
        classifier.save_heatmap(image, heatmap)
    return ImageResult(
        image=image, relevant=True, label="damaged", damage_probability=probability, heatmap=heatmap
    )
