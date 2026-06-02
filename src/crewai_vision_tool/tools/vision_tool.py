from crewai.tools import BaseTool
from typing import Type
from pydantic import BaseModel, Field
import os
from .tools_local_ocr import EasyOCRTool, PaddleOCRTool, TesseractOCRTool
from .tool_ollama_vision import OllamaVisionTool

class VisionToolInput(BaseModel):
    """Input schema for VisionTool."""
    image_path: str = Field(..., description="Path to the image file to analyze")
    method: str = Field(default="auto", description="OCR method to use: 'easyocr', 'paddle', 'tesseract', 'ollama', or 'auto'")
    languages: list = Field(default=["es", "en"], description="Languages to detect")
    detail: int = Field(default=0, description="Detail level for OCR")
    paragraph: bool = Field(default=True, description="Group text into paragraphs")

class VisionTool(BaseTool):
    name: str = "Vision Tool"
    description: str = (
        "Herramienta para extraer texto de imágenes usando múltiples métodos OCR. "
        "Puede usar EasyOCR, PaddleOCR, Tesseract o Ollama Vision dependiendo del método especificado."
    )
    args_schema: Type[BaseModel] = VisionToolInput

    def __init__(self):
        super().__init__()
        self.easyocr_tool = EasyOCRTool()
        self.paddle_tool = PaddleOCRTool()
        self.tesseract_tool = TesseractOCRTool()
        self.ollama_vision_tool = OllamaVisionTool()

    def _run(self, image_path: str, method: str = "auto", languages: list = None, detail: int = 0, paragraph: bool = True) -> str:
        """
        Ejecuta la extracción de texto de la imagen usando el método especificado.
        """
        if languages is None:
            languages = ["es", "en"]
        
        # Verificar que el archivo existe
        if not os.path.exists(image_path):
            return f"Error: El archivo {image_path} no existe"
        
        primary_lang = languages[0] if languages else "es"

        try:
            if method == "easyocr":
                return self.easyocr_tool._run(image_path, languages, detail, paragraph, False)
            elif method == "paddle":
                return self.paddle_tool._run(image_path, primary_lang, True)
            elif method == "tesseract":
                tess_lang = "+".join("spa" if l == "es" else "eng" if l == "en" else l for l in languages)
                return self.tesseract_tool._run(image_path, tess_lang or "eng", None)
            elif method == "ollama":
                return self.ollama_vision_tool._run(
                    "Extrae todo el texto visible de esta imagen",
                    [image_path],
                    "llama3.2-vision"
                )
            elif method == "auto":
                # Intentar con diferentes métodos en orden de preferencia
                methods = ["easyocr", "paddle", "tesseract"]
                for m in methods:
                    try:
                        result = self._run(image_path, m, languages, detail, paragraph)
                        if result and "error" not in result.lower():
                            return f"Resultado usando {m}:\n{result}"
                    except Exception as e:
                        continue
                return "No se pudo extraer texto con ningún método disponible"
            else:
                return f"Método '{method}' no reconocido. Use: easyocr, paddle, tesseract, ollama, o auto"
                
        except Exception as e:
            return f"Error al procesar la imagen: {str(e)}" 