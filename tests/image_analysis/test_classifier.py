"""המסווג האמיתי, על רשת זעירה שנבנית בתוך הבדיקה. בלי הורדה ובלי אינטרנט."""

import pytest
import torch
from PIL import Image
from torch import nn

from src.image_analysis.classifier import (
    TorchDamageClassifier,
    UnreadableImageError,
    build_model,
    grad_cam,
)


class TinyNet(nn.Module):
    """רשת קטנה באותו מבנה כמו הרשתות של torchvision: features ואחריהן classifier."""

    def __init__(self):
        super().__init__()
        self.features = nn.Sequential(nn.Conv2d(3, 4, 3, padding=1), nn.ReLU())
        self.pool = nn.AdaptiveAvgPool2d(1)
        self.classifier = nn.Sequential(nn.Flatten(), nn.Linear(4, 1))

    def forward(self, x):
        return self.classifier(self.pool(self.features(x)))


CONFIG = {
    "arch": "tiny",
    "threshold": 0.4,
    "image_size": 32,
    "mean": [0.5, 0.5, 0.5],
    "std": [0.5, 0.5, 0.5],
}


@pytest.fixture
def classifier():
    torch.manual_seed(0)
    return TorchDamageClassifier(TinyNet(), CONFIG)


@pytest.fixture
def car_jpg(tmp_path):
    path = tmp_path / "car.jpg"
    image = Image.new("RGB", (60, 40), "white")
    image.paste((200, 30, 30), (10, 10, 30, 30))
    image.save(path)
    return path


def test_threshold_comes_from_the_config(classifier):
    assert classifier.threshold == 0.4


def test_probability_is_between_0_and_1(classifier, car_jpg):
    probability = classifier.damage_probability(car_jpg)

    assert 0 <= probability <= 1


def test_same_image_gets_the_same_probability(classifier, car_jpg):
    assert classifier.damage_probability(car_jpg) == classifier.damage_probability(car_jpg)


def test_svg_is_unreadable(classifier, tmp_path):
    svg = tmp_path / "car.svg"
    svg.write_text('<svg xmlns="http://www.w3.org/2000/svg"><rect width="5" height="5"/></svg>')

    with pytest.raises(UnreadableImageError):
        classifier.damage_probability(svg)


def test_missing_file_is_unreadable(classifier, tmp_path):
    with pytest.raises(UnreadableImageError):
        classifier.damage_probability(tmp_path / "missing.jpg")


def test_heatmap_is_saved_as_an_image_of_the_model_input_size(classifier, car_jpg, tmp_path):
    target = tmp_path / "heatmaps" / "car.png"

    classifier.save_heatmap(car_jpg, target)

    with Image.open(target) as heatmap:
        assert heatmap.size == (32, 32)


def test_grad_cam_gives_one_value_per_feature_cell_between_0_and_1():
    torch.manual_seed(0)
    model = TinyNet()

    cam = grad_cam(model, torch.rand(3, 16, 16))

    assert cam.shape == (16, 16)
    assert cam.min() >= 0
    assert cam.max() <= 1


@pytest.mark.parametrize("arch", ["mobilenet_v3_large", "efficientnet_b0"])
def test_build_model_gives_one_output(arch):
    model = build_model(arch).eval()

    with torch.no_grad():
        output = model(torch.rand(1, 3, 64, 64))

    assert output.shape == (1, 1)


def test_unknown_arch_stops_with_its_name():
    with pytest.raises(ValueError, match="resnet"):
        build_model("resnet")


@pytest.mark.parametrize("content", [b"not an image", "truncated"])
def test_corrupt_jpg_is_unreadable(classifier, car_jpg, tmp_path, content):
    broken = tmp_path / "broken.jpg"
    broken.write_bytes(car_jpg.read_bytes()[:50] if content == "truncated" else content)

    with pytest.raises(UnreadableImageError):
        classifier.damage_probability(broken)


@pytest.mark.parametrize("mode", ["RGBA", "L"])
def test_png_with_transparency_or_grayscale_gets_a_probability(classifier, tmp_path, mode):
    image = tmp_path / f"car_{mode}.png"
    Image.new(mode, (40, 40)).save(image)

    assert 0 <= classifier.damage_probability(image) <= 1


def test_load_classifier_builds_the_model_from_the_hub_files(monkeypatch, tmp_path, car_jpg):
    import json

    from src.image_analysis.classifier import MODEL_REPO, load_classifier

    config = {**CONFIG, "arch": "mobilenet_v3_large", "threshold": 0.3}
    (tmp_path / "config.json").write_text(json.dumps(config))
    torch.save(build_model("mobilenet_v3_large").state_dict(), tmp_path / "model.pt")
    calls = []

    def fake_download(repo, filename, token):
        calls.append((repo, filename, token))
        return str(tmp_path / filename)

    monkeypatch.setattr("huggingface_hub.hf_hub_download", fake_download)
    loaded = load_classifier("test-token")

    assert calls == [
        (MODEL_REPO, "config.json", "test-token"),
        (MODEL_REPO, "model.pt", "test-token"),
    ]
    assert loaded.threshold == 0.3
    assert loaded.model_id != TorchDamageClassifier(TinyNet(), CONFIG).model_id
    assert 0 <= loaded.damage_probability(car_jpg) <= 1


class PausingReLU(nn.ReLU):
    """עוצרת באמצע מפת החום, כדי שקונה אחר יסווג תמונה בדיוק באותו רגע."""

    def __init__(self):
        super().__init__()
        import threading

        self.paused = threading.Event()
        self.resume = threading.Event()

    def forward(self, x):
        if torch.is_grad_enabled() and not self.paused.is_set():
            self.paused.set()
            self.resume.wait(timeout=5)
        return super().forward(x)


def test_two_buyers_at_the_same_time_do_not_break_each_other(car_jpg, tmp_path):
    import threading

    torch.manual_seed(0)
    model = TinyNet()
    model.features[-1] = PausingReLU()
    classifier = TorchDamageClassifier(model, CONFIG)
    errors = []

    def run(action):
        try:
            action()
        except Exception as error:  # noqa: BLE001 - הבדיקה אוספת כל שגיאה
            errors.append(error)

    heatmap = threading.Thread(
        target=run, args=(lambda: classifier.save_heatmap(car_jpg, tmp_path / "h.png"),)
    )
    heatmap.start()
    assert model.features[-1].paused.wait(timeout=5)
    other = threading.Thread(target=run, args=(lambda: classifier.damage_probability(car_jpg),))
    other.start()
    other.join(timeout=0.3)
    model.features[-1].resume.set()
    heatmap.join(timeout=5)
    other.join(timeout=5)

    assert errors == []
    assert (tmp_path / "h.png").exists()
