"""
=============================================================================
FABRIC IDENTIFICATION SYSTEM - ML INFERENCE SERVICE (SVM V1 - 100% FABRICS)
=============================================================================
Loads models/fabric_svm_pipeline_v1.pkl and models/model_metadata_v1.json
once at startup. Applies SNV preprocessing before calling the saved
StandardScaler + RBF SVM pipeline across all 6 pure fabric classes:
  Cotton, Linen, Polyester, Silk, rayon, wool
=============================================================================
"""

import os
import json
import joblib
import numpy as np
from typing import Dict, Any, List, Optional


def snv(X: np.ndarray) -> np.ndarray:
    """
    Standard Normal Variate (SNV) preprocessing.
    Matches the exact transformation applied during model training.
    """
    X = np.asarray(X, dtype=np.float64)
    mean = np.mean(X, axis=1, keepdims=True)
    std = np.std(X, axis=1, keepdims=True)
    std[std == 0] = 1.0
    return (X - mean) / std


class MLService:
    _instance = None

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super(MLService, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return

        self.project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        self.models_dir = os.path.join(self.project_root, "models")

        self.models: Dict[str, Any] = {}
        self.metadatas: Dict[str, Dict[str, Any]] = {}
        self.active_version: str = "v1"
        self.is_ready: bool = False
        self.init_error: Optional[str] = None

        self.load_model()
        self._initialized = True

    def load_model(self) -> bool:
        """Load V1 (100% pure fabrics) and any other available SVM pipelines."""
        self.models = {}
        self.metadatas = {}
        errors = []

        for ver in ["v1", "v2", "v3"]:
            model_path = os.path.join(self.models_dir, f"fabric_svm_pipeline_{ver}.pkl")
            meta_path = os.path.join(self.models_dir, f"model_metadata_{ver}.json")

            if os.path.exists(model_path):
                try:
                    loaded_model = joblib.load(model_path)
                    self.models[ver] = loaded_model

                    if os.path.exists(meta_path):
                        with open(meta_path, "r") as f:
                            self.metadatas[ver] = json.load(f)
                    else:
                        self.metadatas[ver] = {
                            "model": "SVM",
                            "version": ver,
                            "classes": list(loaded_model.classes_),
                            "wavelengths": [
                                "410", "435", "460", "485", "510", "535",
                                "560", "585", "610", "645", "680", "705",
                                "730", "760", "810", "860", "900", "940"
                            ],
                            "preprocessing": ["SNV", "StandardScaler"],
                            "test_accuracy": 0.0,
                            "cv_accuracy": 0.0,
                            "cv_std": 0.0
                        }
                    print(f"[MLService] Loaded SVM {ver.upper()} pipeline from {model_path}")
                except Exception as e:
                    errors.append(f"{ver}: {e}")
                    print(f"[MLService ERROR] Failed to load SVM {ver.upper()}: {e}")
            else:
                errors.append(f"{ver}: file not found")

        if self.models:
            # Prefer v1 (100% fabrics: Cotton, Linen, Polyester, Silk, rayon, wool)
            self.active_version = "v1" if "v1" in self.models else sorted(self.models.keys())[0]
            self.is_ready = True
            self.init_error = None
            return True

        self.is_ready = False
        self.init_error = "; ".join(errors) if errors else "No model files found"
        return False

    def predict_fabric(
        self,
        scan_id: str,
        wavelengths: List[float],
        intensities: List[float],
        timestamp: Optional[int] = None,
        version: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Validate 18-channel spectrum, apply SNV, and run V1 SVM prediction
        across all 6 pure fabric classes.
        """
        ver = (version or self.active_version).lower().strip()
        if not self.is_ready or ver not in self.models:
            raise RuntimeError(f"ML model unavailable: {self.init_error or f'Version {ver} not loaded'}")

        if len(intensities) != 18:
            raise ValueError(f"Expected exactly 18 intensity values, got {len(intensities)}")

        if len(wavelengths) != 18:
            raise ValueError(f"Expected exactly 18 wavelength values, got {len(wavelengths)}")

        arr = np.array(intensities, dtype=np.float64)
        if not np.all(np.isfinite(arr)):
            raise ValueError("Invalid spectrum: contains NaN or infinite values")

        model = self.models[ver]

        # Exact live preprocessing flow: Raw 18-channel -> SNV -> saved SVM pipeline
        spectrum = arr.reshape(1, -1)
        spectrum_snv = snv(spectrum)

        prediction = str(model.predict(spectrum_snv)[0])
        probs_raw = model.predict_proba(spectrum_snv)[0]

        probabilities = {
            str(cls_name): round(float(prob), 4)
            for cls_name, prob in zip(model.classes_, probs_raw)
        }
        confidence = round(float(np.max(probs_raw)), 4)

        return {
            "scan_id": scan_id,
            "timestamp": timestamp,
            "wavelength": wavelengths,
            "intensity": intensities,
            "fabric": prediction,
            "confidence": confidence,
            "probabilities": probabilities,
            "model": f"fabric_svm_pipeline_{ver}",
            "version": ver,
            "status": "predicted"
        }

    def get_model_info(self) -> Dict[str, Any]:
        """Return V1 model metadata and load status."""
        ver = self.active_version
        info = dict(self.metadatas.get(ver, {}))
        info["active_version"] = ver
        info["available_versions"] = sorted(list(self.models.keys()))
        info["model_loaded"] = self.is_ready
        if self.init_error:
            info["error"] = self.init_error
        return info


# Global singleton loaded once on startup
ml_service = MLService()
