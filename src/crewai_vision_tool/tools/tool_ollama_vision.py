# tool_ollama_vision.py
from __future__ import annotations
from typing import List, Type
from pydantic import BaseModel, Field, field_validator
from crewai.tools import BaseTool

class OllamaVisionInput(BaseModel):
    prompt: str = Field(..., description="Instrucción para el modelo (qué extraer, describir, etc.)")
    image_paths: List[str] = Field(..., description="Una o varias rutas locales a imágenes")
    model: str = Field("llama3.2-vision", description="Modelo de visión en Ollama (p.ej. 'llama3.2-vision' o 'llava:13b')")

    @field_validator("image_paths")
    @classmethod
    def non_empty(cls, v):
        if not v:
            raise ValueError("Debes proporcionar al menos una imagen")
        return v

class OllamaVisionTool(BaseTool):
    name: str = "ollama_local_vision"
    description: str = "Interfaz local para modelos de visión de Ollama (OCR/contexto visual)."
    args_schema: Type[BaseModel] = OllamaVisionInput

    def _run(self, prompt: str, image_paths: List[str], model: str = "llama3.2-vision") -> str:
        try:
            import ollama
            
            # Verificar si el modelo está disponible
            try:
                # Intentar usar el modelo especificado
                response = ollama.chat(
                    model=model,
                    messages=[{
                        "role": "user",
                        "content": prompt,
                        "images": image_paths
                    }]
                )
                return response["message"]["content"]
            except Exception as e:
                if "not found" in str(e).lower():
                    # Si el modelo no existe, intentar con modelos alternativos
                    alternative_models = ["llama3.2-vision", "llava:7b", "llava:13b"]
                    
                    for alt_model in alternative_models:
                        if alt_model != model:
                            try:
                                print(f"Intentando con modelo alternativo: {alt_model}")
                                response = ollama.chat(
                                    model=alt_model,
                                    messages=[{
                                        "role": "user",
                                        "content": prompt,
                                        "images": image_paths
                                    }]
                                )
                                return f"Resultado usando {alt_model}:\n{response['message']['content']}"
                            except Exception:
                                continue
                    
                    return f"Error: No se pudo encontrar ningún modelo de visión disponible. Modelos intentados: {alternative_models}. Instala un modelo con: ollama pull llama3.2-vision"
                else:
                    return f"Error al procesar imagen: {str(e)}"
                    
        except ImportError:
            return "Error: Ollama no está instalado. Instala con: pip install ollama"
        except Exception as e:
            return f"Error inesperado: {str(e)}"
