"""ניתוח התמונות של מודעה, עם מסווג מדומה. המודל האמיתי לא נטען בבדיקות."""

from pathlib import Path

import pytest

from src.image_analysis.analysis import analyze_images
from src.image_analysis.classifier import UnreadableImageError


class FakeClassifier:
    """מחזיר הסתברות קבועה לכל קובץ, לפי השם שלו. קובץ שלא ברשימה נחשב לא קריא."""

    threshold = 0.5

    def __init__(self, probabilities: dict[str, float], model_id: str = "model-a"):
        self.probabilities = probabilities
        self.model_id = model_id

    def damage_probability(self, image: Path) -> float:
        if image.name not in self.probabilities:
            raise UnreadableImageError(image)
        return self.probabilities[image.name]

    def save_heatmap(self, image: Path, target: Path) -> None:
        target.write_bytes(b"heatmap of " + image.name.encode())


@pytest.fixture
def heatmap_dir(tmp_path):
    return tmp_path / "heatmaps"


def test_every_readable_image_gets_a_label_and_a_probability(heatmap_dir):
    classifier = FakeClassifier({"dent.jpg": 0.9, "clean.jpg": 0.1})
    images = [Path("dent.jpg"), Path("clean.jpg")]

    analysis = analyze_images(images, classifier, heatmap_dir)

    assert [result.image for result in analysis.images] == images
    assert [result.label for result in analysis.images] == ["damaged", "clean"]
    assert [result.damage_probability for result in analysis.images] == [0.9, 0.1]
    assert all(result.relevant for result in analysis.images)


def test_probability_equal_to_the_threshold_is_damaged(heatmap_dir):
    classifier = FakeClassifier({"edge.jpg": 0.5})

    analysis = analyze_images([Path("edge.jpg")], classifier, heatmap_dir)

    assert analysis.images[0].label == "damaged"


def test_only_damaged_images_get_a_heatmap(heatmap_dir):
    classifier = FakeClassifier({"dent.jpg": 0.9, "clean.jpg": 0.1})

    analysis = analyze_images([Path("dent.jpg"), Path("clean.jpg")], classifier, heatmap_dir)

    damaged, clean = analysis.images
    assert damaged.heatmap is not None
    assert damaged.heatmap.read_bytes() == b"heatmap of dent.jpg"
    assert clean.heatmap is None


def test_unreadable_image_is_skipped_and_the_rest_are_analyzed(heatmap_dir):
    classifier = FakeClassifier({"dent.jpg": 0.9})

    analysis = analyze_images([Path("broken.svg"), Path("dent.jpg")], classifier, heatmap_dir)

    broken, dent = analysis.images
    assert (broken.relevant, broken.label, broken.damage_probability) == (False, None, None)
    assert broken.skip_reason == "unreadable"
    assert dent.label == "damaged"
    assert dent.skip_reason is None
    assert analysis.unreadable_images == 1
    assert not analysis.nothing_analyzed


def test_without_a_classifier_no_image_is_analyzed(heatmap_dir):
    analysis = analyze_images([Path("dent.jpg"), Path("clean.jpg")], None, heatmap_dir)

    assert all(result.label is None for result in analysis.images)
    assert all(result.skip_reason == "classifier_failed" for result in analysis.images)
    # התמונות לא נבדקו בכלל, אז אי אפשר לומר שהן לא נקראו.
    assert analysis.unreadable_images == 0
    assert analysis.classifier_failed
    assert analysis.nothing_analyzed
    assert analysis.condition.damaged_images == 0


def test_when_no_image_can_be_read_nothing_is_analyzed(heatmap_dir):
    analysis = analyze_images([Path("a.svg"), Path("b.svg")], FakeClassifier({}), heatmap_dir)

    assert not analysis.classifier_failed
    assert analysis.unreadable_images == 2
    assert analysis.nothing_analyzed


def test_listing_without_images_has_nothing_analyzed(heatmap_dir):
    analysis = analyze_images([], FakeClassifier({}), heatmap_dir)

    assert analysis.images == []
    assert analysis.nothing_analyzed
    assert analysis.condition.damage == 0
    assert analysis.condition.damaged_images == 0


def test_condition_counts_damaged_images_and_takes_the_most_damaged(heatmap_dir):
    classifier = FakeClassifier({"a.jpg": 0.7, "b.jpg": 0.95, "c.jpg": 0.2})

    analysis = analyze_images(
        [Path(n) for n in ["a.jpg", "b.jpg", "c.jpg"]], classifier, heatmap_dir
    )

    assert analysis.condition.damaged_images == 2
    assert analysis.condition.damage == 0.95


def test_clean_listing_has_no_damaged_images(heatmap_dir):
    classifier = FakeClassifier({"a.jpg": 0.1, "b.jpg": 0.3})

    analysis = analyze_images([Path("a.jpg"), Path("b.jpg")], classifier, heatmap_dir)

    assert analysis.condition.damaged_images == 0
    assert analysis.condition.damage == 0.3


def test_existing_heatmap_is_reused(heatmap_dir):
    class CountingClassifier(FakeClassifier):
        heatmaps_drawn = 0

        def save_heatmap(self, image, target):
            self.heatmaps_drawn += 1
            super().save_heatmap(image, target)

    classifier = CountingClassifier({"dent.jpg": 0.9})
    heatmap_dir.mkdir()

    first = analyze_images([Path("dent.jpg")], classifier, heatmap_dir)
    second = analyze_images([Path("dent.jpg")], classifier, heatmap_dir)

    assert classifier.heatmaps_drawn == 1
    assert second.images[0].heatmap == first.images[0].heatmap


def test_a_new_model_draws_new_heatmaps(heatmap_dir):
    old = analyze_images([Path("dent.jpg")], FakeClassifier({"dent.jpg": 0.9}, "old"), heatmap_dir)
    new = analyze_images([Path("dent.jpg")], FakeClassifier({"dent.jpg": 0.9}, "new"), heatmap_dir)

    assert new.images[0].heatmap != old.images[0].heatmap
    assert new.images[0].heatmap.exists()


def test_heatmap_that_failed_halfway_is_drawn_again(heatmap_dir):
    class CrashingClassifier(FakeClassifier):
        attempts = 0

        def save_heatmap(self, image, target):
            self.attempts += 1
            target.write_bytes(b"half")
            if self.attempts == 1:
                raise OSError("הדיסק מלא")
            super().save_heatmap(image, target)

    classifier = CrashingClassifier({"dent.jpg": 0.9})
    try:
        analyze_images([Path("dent.jpg")], classifier, heatmap_dir)
    except OSError:
        pass
    analysis = analyze_images([Path("dent.jpg")], classifier, heatmap_dir)

    assert classifier.attempts == 2
    assert analysis.images[0].heatmap.read_bytes() == b"heatmap of dent.jpg"


def test_unexpected_error_in_one_image_does_not_stop_the_listing(heatmap_dir):
    class BrokenOnOneImage(FakeClassifier):
        def damage_probability(self, image):
            if image.name == "boom.jpg":
                raise RuntimeError("שגיאה לא צפויה ברשת")
            return super().damage_probability(image)

    classifier = BrokenOnOneImage({"dent.jpg": 0.9})

    analysis = analyze_images([Path("boom.jpg"), Path("dent.jpg")], classifier, heatmap_dir)

    boom, dent = analysis.images
    assert boom.skip_reason == "unreadable"
    assert dent.label == "damaged"
    assert analysis.unreadable_images == 1


def test_failed_heatmap_keeps_the_label(heatmap_dir):
    class NoHeatmaps(FakeClassifier):
        def save_heatmap(self, image, target):
            raise OSError("הדיסק מלא")

    analysis = analyze_images([Path("dent.jpg")], NoHeatmaps({"dent.jpg": 0.9}), heatmap_dir)

    assert analysis.images[0].label == "damaged"
    assert analysis.images[0].heatmap is None
