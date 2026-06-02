"""Tests de las tools OCR con los motores mockeados (spec 004 FR-004).

Las tools heredan de ``crewai.tools.BaseTool``: si ``crewai`` no está instalado, el
módulo entero se salta (FR-007). Los motores pesados (easyocr/paddle/pytesseract/
ollama) se inyectan como módulos falsos en ``sys.modules`` para no instalarlos ni
tocar red ni disco.
"""

from __future__ import annotations

import sys
import types

import pytest

pytest.importorskip("crewai", reason="crewai no instalado; tools no importables")

from crewai_vision_tool.tools.tool_ollama_vision import (  # noqa: E402
    OllamaVisionInput,
    OllamaVisionTool,
)
from crewai_vision_tool.tools.tools_local_ocr import (  # noqa: E402
    EasyOCRTool,
    PaddleOCRTool,
    TesseractOCRInput,
    TesseractOCRTool,
)


def _module(name: str, **attrs) -> types.ModuleType:
    mod = types.ModuleType(name)
    for key, value in attrs.items():
        setattr(mod, key, value)
    return mod


@pytest.fixture
def fake_easyocr(monkeypatch):
    class _Reader:
        def __init__(self, languages, gpu=False):
            self.languages = languages

        def readtext(self, image_path, detail=0, paragraph=False):
            if detail == 0:
                return ["Linea 1", "Linea 2"]
            return [("bbox", "Linea 1", 0.9), ("bbox", "Linea 2", 0.8)]

    monkeypatch.setitem(sys.modules, "easyocr", _module("easyocr", Reader=_Reader))


@pytest.fixture
def fake_pil(monkeypatch):
    class _Image:
        @staticmethod
        def open(path):
            return object()

    monkeypatch.setitem(sys.modules, "PIL", _module("PIL", Image=_Image))


# --- EasyOCR (FR-004): wrapping detail 0/1 ---

def test_easyocr_detail_0_une_lineas(fake_easyocr):
    out = EasyOCRTool()._run(
        image_path="x.png", languages=["es"], detail=0, paragraph=False, gpu=False
    )
    assert out == "Linea 1\nLinea 2"


def test_easyocr_detail_1_extrae_solo_texto(fake_easyocr):
    out = EasyOCRTool()._run(
        image_path="x.png", languages=["es"], detail=1, paragraph=False, gpu=False
    )
    assert out == "Linea 1\nLinea 2"


# --- Tesseract (FR-004) ---

def test_tesseract_devuelve_texto_strip(monkeypatch, fake_pil):
    fake = _module(
        "pytesseract",
        image_to_string=lambda img, lang=None, config="": "  Texto OCR  \n",
    )
    monkeypatch.setitem(sys.modules, "pytesseract", fake)
    out = TesseractOCRTool()._run(image_path="x.png", lang="spa", psm=6)
    assert out == "Texto OCR"


def test_tesseract_input_psm_fuera_de_rango_falla():
    with pytest.raises(ValueError):
        TesseractOCRInput(image_path="x.png", psm=20)


def test_tesseract_no_captura_error_del_motor(monkeypatch, fake_pil):
    """Hallazgo (spec 004 §5): la tool NO envuelve errores del motor; los propaga.

    Documenta un posible gap de robustez (FR-011 de spec 001). No se corrige aquí.
    """
    def _boom(img, lang=None, config=""):
        raise RuntimeError("tesseract is not installed")

    monkeypatch.setitem(sys.modules, "pytesseract", _module("pytesseract", image_to_string=_boom))
    with pytest.raises(RuntimeError):
        TesseractOCRTool()._run(image_path="x.png", lang="spa", psm=None)


# --- PaddleOCR (FR-004) ---

def test_paddleocr_extrae_texto(monkeypatch):
    class _Paddle:
        def __init__(self, lang=None, use_angle_cls=True):
            pass

        def ocr(self, image_path):
            return [[["bbox", ("Texto Paddle", 0.95)]]]

    monkeypatch.setitem(sys.modules, "paddleocr", _module("paddleocr", PaddleOCR=_Paddle))
    out = PaddleOCRTool()._run(image_path="x.png", lang="es", use_angle_cls=True)
    assert "Texto Paddle" in out


# --- Ollama (FR-004): éxito y manejo de error ---

def test_ollama_devuelve_contenido(monkeypatch):
    fake = _module(
        "ollama",
        chat=lambda model, messages: {"message": {"content": "Texto Ollama"}},
    )
    monkeypatch.setitem(sys.modules, "ollama", fake)
    out = OllamaVisionTool()._run(prompt="extrae", image_paths=["x.png"], model="llava")
    assert out == "Texto Ollama"


def test_ollama_sin_libreria_devuelve_mensaje_controlado(monkeypatch):
    monkeypatch.setitem(sys.modules, "ollama", None)  # fuerza ImportError
    out = OllamaVisionTool()._run(prompt="extrae", image_paths=["x.png"], model="llava")
    assert "Ollama no está instalado" in out


def test_ollama_input_sin_imagenes_falla():
    with pytest.raises(ValueError):
        OllamaVisionInput(prompt="extrae", image_paths=[])
