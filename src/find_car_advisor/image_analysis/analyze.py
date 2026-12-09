"""ניתוח תמונות: מסנן, מסווג, ומחשב את מצב הרכב.

תחליף: כל תמונה "תקין", ומצב הרכב "תקין" עם אפס תמונות פגועות.
פיצ'ר 8 (ניתוח תמונות) מחליף את התוכן.
"""

from find_car_advisor.entities import (
    ImageAnalysis,
    ImageResult,
    Listing,
    VehicleCondition,
)


def analyze_listing(listing: Listing) -> ImageAnalysis:
    results = [
        ImageResult(image=image, relevant=True, label="תקין", probability=0.0)
        for image in listing.images
    ]
    return ImageAnalysis(
        results=results, condition=VehicleCondition(label="תקין", damaged_count=0)
    )
