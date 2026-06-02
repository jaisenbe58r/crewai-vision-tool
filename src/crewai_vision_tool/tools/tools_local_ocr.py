# tools_local_ocr.py
from __future__ import annotations
from typing import List, Optional, Type
from pydantic import BaseModel, Field, field_validator
from crewai.tools import BaseTool

# ---------- EasyOCR ----------
class EasyOCRInput(BaseModel):
    image_path: str = Field(..., description="Ruta a la imagen local")
    languages: List[str] = Field(default_factory=lambda: ["en"], description="Idiomas, p.ej. ['en','es']")
    detail: int = Field(0, description="Nivel de detalle (0 sin cajas, 1 con cajas)")
    paragraph: bool = Field(False, description="Unir líneas por párrafo")
    gpu: bool = Field(False, description="Usar GPU si está disponible")

class EasyOCRTool(BaseTool):
    name: str = "easyocr_local_ocr"
    description: str = "OCR local con EasyOCR sobre imágenes (sin internet)."
    args_schema: Type[BaseModel] = EasyOCRInput

    # cache simple del reader para no re-cargar cada llamada
    _reader = None

    def _run(self, image_path: str, languages: List[str], detail: int, paragraph: bool, gpu: bool) -> str:
        import easyocr  # descarga pesos la primera vez
        if self._reader is None:
            self._reader = easyocr.Reader(languages, gpu=gpu)
        results = self._reader.readtext(image_path, detail=detail, paragraph=paragraph)
        # results puede ser lista de (bbox, text, conf) si detail>0, o lista de textos si detail=0
        if detail == 0:
            return "\n".join(results)
        else:
            # concatenar solo el texto en orden
            texts = [r[1] for r in results]
            return "\n".join(texts)

# ---------- PaddleOCR ----------
class PaddleOCRInput(BaseModel):
    image_path: str = Field(..., description="Ruta a la imagen local")
    lang: str = Field("es", description="Código de idioma (en, es, ch, etc.)")
    use_angle_cls: bool = Field(True, description="Clasificador de ángulo")

class PaddleOCRTool(BaseTool):
    name: str = "paddleocr_local_ocr"
    description: str = "OCR local con PaddleOCR (ligero y rápido)."
    args_schema: Type[BaseModel] = PaddleOCRInput
    _ocr = None
    _cfg = None

    def _run(self, image_path: str, lang: str, use_angle_cls: bool) -> str:
        from paddleocr import PaddleOCR
        cfg = (lang, use_angle_cls)
        if self._ocr is None or self._cfg != cfg:
            self._ocr = PaddleOCR(lang=lang, 
                                    use_angle_cls=use_angle_cls
                                    )
            self._cfg = cfg
        
        # Usar el método correcto según la versión de PaddleOCR
        try:
            # Intentar con el método ocr() primero
            result = self._ocr.ocr(image_path)
        except Exception:
            try:
                # Si falla, intentar con predict()
                result = self._ocr.predict(image_path)
            except Exception as e:
                return f"Error en PaddleOCR: {e}"
        
        # Procesar resultado
        lines = []
        if result:
            for page in result:
                if page:
                    for line in page:
                        if line and len(line) >= 2:
                            # El formato puede variar según la versión de PaddleOCR
                            if isinstance(line[1], (list, tuple)):
                                text = line[1][0]  # (text, confidence)
                            else:
                                text = str(line[1])
                            lines.append(text)
        return "\n".join(lines)

# ---------- Tesseract (pytesseract) ----------
class TesseractOCRInput(BaseModel):
    image_path: str = Field(..., description="Ruta a la imagen local")
    lang: str = Field("eng", description="Idioma Tesseract, p.ej. 'eng' o 'eng+spa'")
    psm: Optional[int] = Field(None, description="Page segmentation mode (opcional)")

    @field_validator("psm")
    @classmethod
    def check_psm(cls, v):
        if v is not None and (v < 0 or v > 13):
            raise ValueError("psm debe estar entre 0 y 13")
        return v

class TesseractOCRTool(BaseTool):
    name: str = "tesseract_local_ocr"
    description: str = "OCR local con Tesseract (requiere binario del SO instalado)."
    args_schema: Type[BaseModel] = TesseractOCRInput

    def _run(self, image_path: str, lang: str, psm: Optional[int]) -> str:
        import pytesseract
        from PIL import Image
        img = Image.open(image_path)
        config = f"--psm {psm}" if psm is not None else ""
        text = pytesseract.image_to_string(img, lang=lang, config=config)
        return text.strip()
