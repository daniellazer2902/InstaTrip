from __future__ import annotations

from functools import lru_cache
from pathlib import Path


@lru_cache(maxsize=1)
def _engine():
    import torch
    from rapidocr import EngineType, RapidOCR

    # Le moteur torch réutilise le CUDA déjà installé pour Whisper ;
    # onnxruntime-gpu demanderait une seconde pile CUDA.
    # text_score à 0 : le seuil appliqué est celui de --ocr-confidence,
    # pas le 0.5 interne de RapidOCR.
    return RapidOCR(params={
        "Global.text_score": 0.0,
        "Global.log_level": "error",
        "Det.engine_type": EngineType.TORCH,
        "Cls.engine_type": EngineType.TORCH,
        "Rec.engine_type": EngineType.TORCH,
        "EngineConfig.torch.use_cuda": torch.cuda.is_available(),
    })


def ocr_images(paths: list[Path], min_confidence: float = 0.4) -> list[str]:
    """Extrait le texte de chaque image. Retourne une liste de chaînes
    (une par image) dédupliquée, sans entrées vides."""
    engine = _engine()
    out: list[str] = []
    seen: set[str] = set()
    for p in paths:
        result = engine(str(p))
        txts = result.txts or ()
        scores = result.scores or ()
        joined = " | ".join(t for t, s in zip(txts, scores) if s >= min_confidence).strip()
        if joined and joined not in seen:
            seen.add(joined)
            out.append(joined)
    return out
