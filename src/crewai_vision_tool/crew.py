# crew_app.py
from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from .tools.tools_local_ocr import EasyOCRTool, PaddleOCRTool, TesseractOCRTool
from .tools.tool_ollama_vision import OllamaVisionTool
from .tools.tool_openai_vision import OpenAIVisionTool

from pydantic import BaseModel, Field
from typing import List, Optional

# --- MODELOS PYDANTIC PARA ALBARÁN ---

class DocumentInfo(BaseModel):
    type: str = Field("albarán", description="Tipo de documento, siempre 'albarán'.")
    number: str = Field(..., description="Número de albarán.")
    date: str = Field(..., description="Fecha del albarán en formato YYYY-MM-DD o cualquiera de fecha.")
    company: str = Field(..., description="Nombre de la empresa emisora del albarán.")
    nif: str = Field(..., description="NIF/CIF de la empresa emisora.")

class Client(BaseModel):
    name: str = Field(..., description="Nombre del cliente.")
    nif: str = Field(..., description="NIF/CIF del cliente.")
    address: str = Field(..., description="Dirección del cliente.")
    contact: str = Field(..., description="Datos de contacto del cliente.")

class Item(BaseModel):
    sku: Optional[str] = Field(None, description="Código SKU del producto, si está disponible.")
    description: str = Field(..., description="Descripción del producto.")
    quantity: float = Field(..., description="Cantidad del producto, muy importante!!!")
    #discount: Optional[float] = Field(None, description="Descuento aplicado al ítem.")
    unit_price: Optional[float] = Field(None, description="Precio unitario del producto.")
    base: Optional[float] = Field(None, description="Base imponible del ítem.")
    total_price: float = Field(..., description="Precio total del ítem segun la cantidad.")
    confidence: str = Field(..., description="Nivel de confianza en la precisión de este ítem: alto, medio o bajo.")

class Totals(BaseModel):
    subtotal: float = Field(..., description="Suma de los precios antes de descuento e impuestos.")
    #discount_total: Optional[float] = Field(None, description="Descuento total aplicado en el albarán.")
    base_total: Optional[float] = Field(None, description="Base imponible total del albarán.")
    tax: Optional[float] = Field(None, description="IVA total aplicado.")
    total: float = Field(..., description="Importe total final del albarán.")

class Delivery(BaseModel):
    date: Optional[str] = Field(None, description="Fecha de entrega en formato YYYY-MM-DD o cualquiera de fecha.")
    location: Optional[str] = Field(None, description="Ubicación de entrega.")
    conditions: Optional[str] = Field(None, description="Condiciones especiales de entrega.")

class Albaran(BaseModel):
    document_info: DocumentInfo
    client: Client
    items: List[Item]
    totals: Totals
    delivery: Delivery
    notes: Optional[str] = Field(None, description="Notas adicionales del albarán.")


@CrewBase
class CrewaiVisionToolCrew:
    agents_config = 'config/agents.yaml'
    tasks_config = 'config/tasks.yaml'

    # Instancias de herramientas
    easyocr_tool = EasyOCRTool()
    tesseract_tool = TesseractOCRTool()
    ollama_vision_tool = OllamaVisionTool()
    #openai_vision_tool = OpenAIVisionTool()

    # ---------- AGENTES (nombres = claves YAML) ----------
    @agent
    def image_text_extractor_ollama_vision(self) -> Agent:
        return Agent(
            config=self.agents_config['image_text_extractor_ollama_vision'],
            tools=[self.ollama_vision_tool],
            #tools=[self.openai_vision_tool],
            verbose=True
        )

    @agent
    def image_text_extractor_tesseract(self) -> Agent:
        return Agent(
            config=self.agents_config['image_text_extractor_tesseract'],
            tools=[self.tesseract_tool],
            verbose=True
        )

    @agent
    def image_text_extractor_easyocr(self) -> Agent:
        return Agent(
            config=self.agents_config['image_text_extractor_easyocr'],
            tools=[self.easyocr_tool],
            verbose=True
        )

    @agent
    def image_text_analyser(self) -> Agent:
        return Agent(
            config=self.agents_config['image_text_analyser'],
            verbose=True
        )

    @agent
    def document_validator(self) -> Agent:
        return Agent(
            config=self.agents_config['document_validator'],
            verbose=True
        )

    # ---------- TAREAS (nombres = claves YAML) ----------
    @task
    def text_extraction_task_ollama_vision(self) -> Task:
        return Task(config=self.tasks_config['text_extraction_task_ollama_vision'])

    @task
    def text_extraction_task_tesseract(self) -> Task:
        return Task(config=self.tasks_config['text_extraction_task_tesseract'])

    @task
    def text_extraction_task_easyocr(self) -> Task:
        return Task(config=self.tasks_config['text_extraction_task_easyocr'])

    @task
    def text_analysis_task_ollama_vision(self) -> Task:
        return Task(
            config=self.tasks_config['text_analysis_task_ollama_vision'],
            output_pydantic=Albaran
        )

    @task
    def text_analysis_task_tesseract(self) -> Task:
        return Task(
            config=self.tasks_config['text_analysis_task_tesseract'],
            output_pydantic=Albaran
        )

    @task
    def text_analysis_task_easyocr(self) -> Task:
        return Task(
            config=self.tasks_config['text_analysis_task_easyocr'],
            output_pydantic=Albaran
        )

    @task
    def document_validation_task(self) -> Task:
        return Task(
            config=self.tasks_config['document_validation_task'],
            output_pydantic=Albaran,
        )

    @crew
    def crew(self) -> Crew:
        # Puedes confiar en las dependencias por "context",
        # pero es buena práctica dejar el orden explícito:
        return Crew(
            agents=self.agents,
            tasks=[
                self.text_extraction_task_ollama_vision(),
                self.text_extraction_task_tesseract(),
                self.text_extraction_task_easyocr(),
                self.text_analysis_task_ollama_vision(),
                self.text_analysis_task_tesseract(),
                self.text_analysis_task_easyocr(),
                self.document_validation_task(),
            ],
            process=Process.sequential,  # las 3 primeras son async por task
            verbose=True,
        )
