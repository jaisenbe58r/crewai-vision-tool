# tool_openai_vision.py
from __future__ import annotations

import base64
import logging
import mimetypes
from typing import List, Optional, Type

from crewai.tools import BaseTool
from pydantic import BaseModel, Field, field_validator

logger = logging.getLogger(__name__)


class OpenAIVisionInput(BaseModel):
    prompt: str = Field(..., description="Instrucción para el modelo (qué extraer, describir, etc.)")
    image_paths: List[str] = Field(..., description="Una o varias rutas locales a imágenes")
    model: Optional[str] = Field("gpt-4o", description="Modelo OpenAI de visión (p. ej. 'gpt-4o-mini', 'gpt-4o')")

    @field_validator("image_paths")
    @classmethod
    def must_have_images(cls, v: List[str]) -> List[str]:
        if not v:
            raise ValueError("Debes proporcionar al menos una ruta de imagen")
        return v


class OpenAIVisionTool(BaseTool):
    name: str = "openai_vision"
    description: str = (
        "Interfaz para procesar imágenes con modelos de visión de OpenAI "
        "(GPT-4o / GPT-4o-mini). Requiere la variable de entorno OPENAI_API_KEY."
    )
    args_schema: Type[BaseModel] = OpenAIVisionInput

    @staticmethod
    def _encode_image(path: str) -> str:
        """Convierte una imagen local en una data URI base64."""
        mime, _ = mimetypes.guess_type(path)
        mime = mime or "image/png"
        with open(path, "rb") as img_f:
            encoded = base64.b64encode(img_f.read()).decode("utf-8")
        return f"data:{mime};base64,{encoded}"

    def _run(
        self,
        prompt: str,
        image_paths: List[str],
        model: str = "gpt-4o",
    ) -> str:
        """Procesa las imágenes con OpenAI Vision y devuelve la respuesta de texto."""
        try:
            from openai import OpenAI
        except ImportError:
            return "Error: el paquete 'openai' no está instalado. Instálalo con: pip install openai"

        content: list = [{"type": "text", "text": prompt}]
        for path in image_paths:
            try:
                content.append(
                    {
                        "type": "image_url",
                        "image_url": {"url": self._encode_image(path)},
                    }
                )
            except Exception as exc:  # noqa: BLE001
                logger.error("No se pudo leer la imagen %s: %s", path, exc)
                return f"Error al leer la imagen: {path}"

        try:
            client = OpenAI()
            logger.info("Llamando a OpenAI con modelo %s", model)
            resp = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": content}],
                temperature=0.2,
                timeout=60,
            )
            return resp.choices[0].message.content or ""
        except Exception as exc:  # noqa: BLE001
            logger.error("Error en OpenAI API: %s", exc)
            return f"Error al procesar con OpenAI: {exc}"

    async def _arun(
        self,
        prompt: str,
        image_paths: List[str],
        model: str = "gpt-4o",
    ) -> str:
        return self._run(prompt, image_paths, model)
