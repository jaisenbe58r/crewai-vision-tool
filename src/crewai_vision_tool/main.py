#!/usr/bin/env python
import os
import sys
import warnings

from dotenv import load_dotenv

from crewai_vision_tool.crew import CrewaiVisionToolCrew

load_dotenv()

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")

DEFAULT_IMAGE = os.getenv("IMAGE_URL", "input/image_test_4.jpg")


def run():
    """Ejecuta la Crew sobre una imagen.

    La imagen se toma del primer argumento de la línea de comandos, de la
    variable de entorno ``IMAGE_URL`` o, en su defecto, de una imagen de ejemplo.
    """
    image_url = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_IMAGE
    inputs = {"image_url": image_url}

    result = CrewaiVisionToolCrew().crew().kickoff(inputs=inputs)
    print(result.raw)
    return result


if __name__ == "__main__":
    run()
