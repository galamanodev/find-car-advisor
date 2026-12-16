"""ניתוח תמונות. בשלד הדק אין מודל: התמונה הראשונה פגועה, והשאר תקינות."""

from pathlib import Path

from src.entities import CarCondition, ImageAnalysis, ImageResult


def analyze_images(images: list[Path]) -> ImageAnalysis:
    if not images:
        return ImageAnalysis(images=[], condition=CarCondition(damage=0, damaged_images=0))

    results = [
        ImageResult(image=image, relevant=True, label="clean", damage_probability=0.1)
        for image in images
    ]
    results[0].label = "damaged"
    results[0].damage_probability = 0.9
    return ImageAnalysis(images=results, condition=CarCondition(damage=0.9, damaged_images=1))
