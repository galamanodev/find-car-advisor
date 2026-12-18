"""מסווג הנזק: המודל שאומן ב-experiments/damage-classifier/, ומפת חום בשיטת Grad-CAM.

המודל, שם הרשת והסף שמורים יחד ב-Hugging Face Hub, ולכן הסף כאן זהה לסף שנבחר באימון.
"""

import hashlib
import json
import threading
from pathlib import Path
from typing import Protocol

import numpy as np
import torch
from PIL import Image, UnidentifiedImageError
from torch import nn
from torchvision import models, transforms

MODEL_REPO = "galamano/find-car-advisor-damage"


class UnreadableImageError(Exception):
    """אי אפשר לקרוא את התמונה: קובץ חסר, פגום, או פורמט שהמודל לא מקבל, כמו SVG."""


class DamageClassifier(Protocol):
    """מה שניתוח התמונות צריך ממסווג. בבדיקות יש תחליף קטן עם אותן פעולות."""

    threshold: float
    model_id: str  # משתנה כשהמודל מתחלף, כדי שלא יוצגו מפות חום של מודל ישן

    def damage_probability(self, image: Path) -> float: ...

    def save_heatmap(self, image: Path, target: Path) -> None: ...


def build_model(arch: str) -> nn.Module:
    """הרשת בלי משקלות, עם פלט אחד: עד כמה התמונה פגועה. אותו מבנה כמו במחברת האימון."""
    if arch == "mobilenet_v3_large":
        model = models.mobilenet_v3_large(weights=None)
    elif arch == "efficientnet_b0":
        model = models.efficientnet_b0(weights=None)
    else:
        raise ValueError(f"רשת לא מוכרת: {arch}")
    model.classifier[-1] = nn.Linear(model.classifier[-1].in_features, 1)
    return model


def grad_cam(model: nn.Module, image: torch.Tensor) -> np.ndarray:
    """מפת חום: כמה כל אזור בשכבה האחרונה של הרשת דחף אותה לומר "פגוע". ערכים בין 0 ל-1."""
    saved = {}

    def keep(module, inputs, output):
        saved["activations"] = output
        output.register_hook(lambda grad: saved.__setitem__("gradients", grad))

    hook = model.features[-1].register_forward_hook(keep)
    try:
        model.zero_grad()
        model(image.unsqueeze(0)).squeeze().backward()
    finally:
        hook.remove()
    weights = saved["gradients"].mean(dim=(2, 3), keepdim=True)
    cam = torch.relu((weights * saved["activations"]).sum(dim=1)).squeeze(0).detach()
    return (cam / (cam.max() + 1e-8)).numpy()


class TorchDamageClassifier:
    """כל הקונים משתמשים באותו מודל, כל אחד בתהליכון משלו.

    המנעול מבטיח שרק ניתוח אחד משתמש במודל בכל רגע: מפת החום מחברת למודל "וו",
    וסיווג של קונה אחר באותו רגע היה נתקל בו וקורס.
    """

    def __init__(self, model: nn.Module, config: dict, model_id: str | None = None):
        self.model = model.eval()
        self.model_id = model_id or _fingerprint(json.dumps(config, sort_keys=True).encode())
        self._lock = threading.Lock()
        self.threshold = float(config["threshold"])
        size = config["image_size"]
        # כמו במחברת: מגדילים ל-256 עבור 224, וחותכים את המרכז.
        self._crop = transforms.Compose(
            [transforms.Resize(round(size * 256 / 224)), transforms.CenterCrop(size)]
        )
        self._to_tensor = transforms.Compose(
            [transforms.ToTensor(), transforms.Normalize(config["mean"], config["std"])]
        )

    def damage_probability(self, image: Path) -> float:
        tensor = self._to_tensor(self._crop(_read(image)))
        with self._lock, torch.no_grad():
            return torch.sigmoid(self.model(tensor.unsqueeze(0))).item()

    def save_heatmap(self, image: Path, target: Path) -> None:
        """שומר את התמונה, כמו שהמודל ראה אותה, עם מפת החום באדום מעליה."""
        cropped = self._crop(_read(image))
        with self._lock:
            cam = grad_cam(self.model, self._to_tensor(cropped))
        heat = Image.fromarray(np.uint8(cam * 255)).resize(cropped.size, Image.Resampling.BILINEAR)
        alpha = np.asarray(heat, dtype=np.float32)[..., None] / 255 * 0.6
        red = np.array([255, 0, 0], dtype=np.float32)
        blended = np.asarray(cropped, dtype=np.float32) * (1 - alpha) + red * alpha
        target.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(np.uint8(blended)).save(target)


def load_classifier(token: str | None, repo: str = MODEL_REPO) -> TorchDamageClassifier:
    """מוריד את המודל מהמאגר הפרטי ב-Hugging Face Hub. נכשל עם שגיאה אם אין אינטרנט או מפתח."""
    from huggingface_hub import hf_hub_download

    config = json.loads(Path(hf_hub_download(repo, "config.json", token=token)).read_text())
    weights = hf_hub_download(repo, "model.pt", token=token)
    model = build_model(config["arch"])
    model.load_state_dict(torch.load(weights, map_location="cpu", weights_only=True))
    model_id = _fingerprint(Path(weights).read_bytes() + json.dumps(config).encode())
    return TorchDamageClassifier(model, config, model_id)


def _fingerprint(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()[:12]


def _read(image: Path) -> Image.Image:
    try:
        with Image.open(image) as opened:
            return opened.convert("RGB")
    except (OSError, UnidentifiedImageError, ValueError) as error:
        raise UnreadableImageError(image) from error
