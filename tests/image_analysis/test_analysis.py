from pathlib import Path

from src.image_analysis.analysis import analyze_images

IMAGES = [Path("first.svg"), Path("second.svg"), Path("third.svg")]


def test_first_image_is_damaged_and_the_rest_are_clean():
    analysis = analyze_images(IMAGES)

    assert [result.image for result in analysis.images] == IMAGES
    assert [result.label for result in analysis.images] == ["damaged", "clean", "clean"]


def test_listing_without_images_has_no_damage():
    analysis = analyze_images([])

    assert analysis.images == []
    assert analysis.condition.damaged_images == 0
    assert analysis.condition.damage == 0


def test_condition_counts_the_damaged_images():
    analysis = analyze_images(IMAGES)

    assert analysis.condition.damaged_images == 1
