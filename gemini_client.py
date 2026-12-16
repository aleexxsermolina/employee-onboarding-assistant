"""Cliente del LLM (dueño: B).
Llama a la API y devuelve el texto de la respuesta y las métricas. Mantener la firma. También aparece una función adicional únicamente para las pruebas internas (if main), y que sirve para la comprobación de modelos disponibles.
"""

from config import MODEL, TEMPERATURE
from dotenv import load_dotenv
from google import genai
from google.genai import types
import time

load_dotenv()


def llamar_llm(
    prompt: str,
    *,
    model: str = MODEL,
    temperature: float = TEMPERATURE,
    json_mode: bool = False,
) -> tuple[str, dict]:
    """Llama al modelo y devuelve (texto, metricas).

    metricas: {"elapsed_ms", "prompt_tokens", "output_tokens", "total_tokens"}.
    Con json_mode=True el texto debe ser un JSON válido.

    """
    if json_mode:
        mime_type = "application/json"
    else:
        mime_type = None

    cliente = genai.Client()
    t0 = time.time()
    respuesta = cliente.models.generate_content(model=model, contents=prompt, config=types.GenerateContentConfig(temperature=temperature, response_mime_type=mime_type))

    elapsed_ms = int((time.time() - t0) * 1000)

    um = respuesta.usage_metadata
    prompt_tokens = um.prompt_token_count
    output_tokens = um.candidates_token_count
    total_tokens  = um.total_token_count

    metricas = {
        "elapsed_ms": elapsed_ms,
        "prompt_tokens": prompt_tokens,
        "output_tokens": output_tokens,
        "total_tokens": total_tokens,
    }
    return respuesta.text, metricas

     
def comprobar_modelos():
    cliente = genai.Client()
    lista_modelos = cliente.models.list()
    print("Lista de modelos disponibles: ")
    for m in lista_modelos:
        print(m.name)

if __name__ == "__main__":
    comprobar_modelos()
    primera = llamar_llm("Dime el nombre de la supernova más cercana a nosotros", json_mode=True)
    segunda = llamar_llm("Explícame el concepto de voltaje", json_mode=False)
    print(primera)
    print(segunda)
