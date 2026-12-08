from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
MODEL_DIR = ROOT / "model"
CONFIG_PATH = MODEL_DIR / "config.json"


@dataclass
class ModelConfig:
    weights: str = "best_model.pth"
    architecture: str = "custom_resnet50"  # "custom_resnet50" | "torchvision_resnet50"
    stride_on: str = "conv2"  # letak stride di blok Bottleneck custom: "conv2" | "conv1"
    input_mode: str = "rgb"
    img_size: int = 224
    resize_mode: str = "direct"  # "direct" | "pad" | "center_crop"
    classes: list[str] = field(default_factory=lambda: ["angry", "happy", "relaxed", "sad"])
    mean: list[float] | None = None  
    std: list[float] | None = None
    weights_url: str | None = None  
    metrics: dict = field(default_factory=dict)  

    @property
    def in_channels(self) -> int:
        return 1 if self.input_mode == "grayscale" else 3


def load_config(path: Path = CONFIG_PATH) -> ModelConfig:
    if not path.exists():
        return ModelConfig()
    data = json.loads(path.read_text(encoding="utf-8"))
    return ModelConfig(**data)

def preprocess(img: Image.Image, cfg: ModelConfig) -> np.ndarray:
    """PIL image -> array float32 (C, H, W) siap masuk model."""
    img = ImageOps.exif_transpose(img)  # foto HP sering punya rotasi EXIF
    img = img.convert("L" if cfg.input_mode == "grayscale" else "RGB")
    size = cfg.img_size

    if cfg.resize_mode == "pad":
        img = ImageOps.pad(img, (size, size), method=Image.BILINEAR, color=0)
    elif cfg.resize_mode == "center_crop":
        img = ImageOps.fit(img, (size, size), method=Image.BILINEAR)
    else:
        img = img.resize((size, size), Image.BILINEAR)

    arr = np.asarray(img, dtype=np.float32) / 255.0  # normalisasi 0-1
    if arr.ndim == 2:
        arr = arr[None, :, :]
    else:
        arr = arr.transpose(2, 0, 1)

    if cfg.mean is not None and cfg.std is not None:
        mean = np.asarray(cfg.mean, dtype=np.float32)[:, None, None]
        std = np.asarray(cfg.std, dtype=np.float32)[:, None, None]
        arr = (arr - mean) / std
    return arr


def preview_image(img: Image.Image, cfg: ModelConfig) -> Image.Image:
    """Citra setelah preprocessing (untuk ditampilkan ke pengguna)."""
    arr = preprocess(img, ModelConfig(**{**cfg.__dict__, "mean": None, "std": None}))
    arr = (arr * 255).clip(0, 255).astype(np.uint8)
    if arr.shape[0] == 1:
        return Image.fromarray(arr[0], mode="L")
    return Image.fromarray(arr.transpose(1, 2, 0), mode="RGB")


def _is_torchscript(path: Path) -> bool:
    """File TorchScript menyimpan folder `code/` di dalam arsip zip-nya; state_dict tidak."""
    import zipfile

    try:
        with zipfile.ZipFile(path) as zf:
            return any(n.split("/")[1:2] == ["code"] for n in zf.namelist())
    except (zipfile.BadZipFile, OSError):
        return False


class Classifier:

    def __init__(self, cfg: ModelConfig):
        self.cfg = cfg
        self.model = None
        self.missing_reason: str | None = None
        self._load()

    @property
    def ready(self) -> bool:
        return self.model is not None

    def _load(self) -> None:
        try:
            import torch
        except ImportError:
            self.missing_reason = "PyTorch belum terpasang"
            return

        path = MODEL_DIR / self.cfg.weights
        if not path.exists() and self.cfg.weights_url:
            try:
                MODEL_DIR.mkdir(parents=True, exist_ok=True)
                torch.hub.download_url_to_file(self.cfg.weights_url, str(path))
            except Exception as exc:  # noqa: BLE001
                self.missing_reason = f"Gagal mengunduh bobot: {exc}"
                return
        if not path.exists():
            self.missing_reason = f"File bobot '{self.cfg.weights}' belum ada di folder model/"
            return

        try:
            if _is_torchscript(path):
                model = torch.jit.load(str(path), map_location="cpu")
            else:
                model = self._load_state_dict(path)
        except Exception as exc:  # noqa: BLE001
            self.missing_reason = f"Gagal memuat bobot '{self.cfg.weights}': {exc}"
            return

        model.eval()
        self.model = model

    def _load_state_dict(self, path: Path):
        import torch

        ckpt = torch.load(str(path), map_location="cpu", weights_only=True)
        state = ckpt
        if isinstance(ckpt, dict):
            for key in ("model_state", "state_dict", "model_state_dict"):
                if key in ckpt:
                    state = ckpt[key]
                    break
            # checkpoint tim model menyimpan urutan kelas saat training: itu yang dipakai
            names = ckpt.get("class_names")
            if names:
                self.cfg.classes = list(names)
        state = {k.removeprefix("module."): v for k, v in state.items()}

        if self.cfg.architecture == "torchvision_resnet50":
            model = self._build_torchvision_resnet50(dropout_head="fc.1.weight" in state)
        else:
            from core.model_def import CustomResNet50

            model = CustomResNet50(len(self.cfg.classes), self.cfg.in_channels, self.cfg.stride_on)
        model.load_state_dict(state)  # strict: key/ukuran harus cocok persis
        return model

    def _build_torchvision_resnet50(self, dropout_head: bool = False):
        import torch.nn as nn
        from torchvision.models import resnet50

        model = resnet50(weights=None, num_classes=len(self.cfg.classes))
        if self.cfg.in_channels == 1:
            model.conv1 = nn.Conv2d(1, 64, kernel_size=7, stride=2, padding=3, bias=False)
        if dropout_head:
            # checkpoint v2 menyimpan head sebagai fc = Sequential(Dropout, Linear) -> key `fc.1.*`.
            # Nilai p Dropout tidak berpengaruh saat eval().
            model.fc = nn.Sequential(nn.Dropout(), nn.Linear(model.fc.in_features, len(self.cfg.classes)))
        return model

    def predict(self, img: Image.Image) -> dict[str, float]:
        """Return {kelas: probabilitas} terurut dari tertinggi."""
        if not self.ready:
            raise RuntimeError(f"Model belum terpasang: {self.missing_reason}")
        import torch

        x = torch.from_numpy(preprocess(img, self.cfg)).unsqueeze(0)
        with torch.inference_mode():
            logits = self.model(x)
            probs = torch.softmax(logits, dim=1)[0].tolist()
        result = dict(zip(self.cfg.classes, probs))
        return dict(sorted(result.items(), key=lambda kv: kv[1], reverse=True))