# crew_app.py
from crewai import LLM, Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task

from .models import Albaran, AlbaranRaw
from .tools.tools_local_ocr import EasyOCRTool, PaddleOCRTool, TesseractOCRTool
from .tools.tool_ollama_vision import OllamaVisionTool
from .tools.tool_openai_vision import OpenAIVisionTool
from .validators import coherencia_totales

# LLM de razonamiento para analista y validador (decisión P7, specs 002/003).
# El YAML no admite temperature/reasoning_effort, por eso se construye aquí.
REASONING_LLM = LLM(
    model="openai/gpt-5.5",
    temperature=0.2,
    reasoning_effort="medium",
)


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
            llm=REASONING_LLM,
            verbose=True
        )

    @agent
    def document_validator(self) -> Agent:
        return Agent(
            config=self.agents_config['document_validator'],
            llm=REASONING_LLM,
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
            output_pydantic=AlbaranRaw
        )

    @task
    def text_analysis_task_tesseract(self) -> Task:
        return Task(
            config=self.tasks_config['text_analysis_task_tesseract'],
            output_pydantic=AlbaranRaw
        )

    @task
    def text_analysis_task_easyocr(self) -> Task:
        return Task(
            config=self.tasks_config['text_analysis_task_easyocr'],
            output_pydantic=AlbaranRaw
        )

    @task
    def document_validation_task(self) -> Task:
        return Task(
            config=self.tasks_config['document_validation_task'],
            output_pydantic=Albaran,
            guardrail=coherencia_totales,
            guardrail_max_retries=2,
        )

    @task
    def validation_report_task(self) -> Task:
        return Task(config=self.tasks_config['validation_report_task'])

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
                self.validation_report_task(),
            ],
            process=Process.sequential,  # las 3 primeras son async por task
            verbose=True,
        )
