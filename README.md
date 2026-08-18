# SEO Content API

API REST para generar contenido SEO con inteligencia artificial. El proyecto
esta construido con FastAPI y utiliza el SDK de OpenAI para generar respuestas
estructuradas y validadas con Pydantic.

La aplicacion puede conectarse tanto a OpenAI como a Azure OpenAI mediante
variables de entorno, sin cambiar el codigo de la API.

## Funcionalidades

- Investigacion de keywords semilla, long-tail y preguntas con clasificacion de
  intencion de busqueda.
- Generacion de articulos con titulo, secciones H2/H3, densidad de keyword y
  llamadas a la accion.
- Creacion de variantes de meta titles y meta descriptions respetando sus
  limites habituales de caracteres.
- Extraccion de preguntas frecuentes y generacion de un esquema JSON-LD
  `FAQPage` listo para incorporar a una pagina web.
- Adaptacion de articulos para Twitter/X, LinkedIn, Instagram y Facebook.
- Documentacion interactiva de la API mediante Swagger UI y ReDoc.

## Tecnologias

- Python 3.10 o superior
- FastAPI
- Uvicorn
- Pydantic
- OpenAI Python SDK
- python-dotenv

## Instalacion

Desde la raiz del repositorio, crea un entorno virtual e instala las
dependencias:

### Windows PowerShell

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### macOS y Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Configuracion

Crea un archivo `.env` en la raiz del proyecto. No incluyas este archivo ni
tus claves en el repositorio.

Puedes usar `.env.example` como referencia o copiarlo y completar la
configuracion:

```bash
cp .env.example .env
```

### OpenAI

```dotenv
OPENAI_API_KEY=tu_clave_de_openai
OPENAI_MODEL=gpt-4o-mini
```

### Azure OpenAI

```dotenv
AZURE_OPENAI_API_KEY=tu_clave_de_azure_openai
AZURE_OPENAI_ENDPOINT=https://tu-recurso.openai.azure.com/
OPENAI_API_VERSION=2024-10-21
OPENAI_MODEL=gpt-4o-mini
```

Cuando se define `AZURE_OPENAI_ENDPOINT`, la aplicacion utiliza
`AzureOpenAI`. En caso contrario, utiliza `OpenAI`. En Azure, el valor de
`OPENAI_MODEL` debe coincidir con el nombre del deployment disponible en el
recurso.

## Ejecucion

Inicia el servidor de desarrollo con recarga automatica:

```bash
uvicorn app.main:app --reload
```

La API estara disponible en `http://127.0.0.1:8000`.

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`
- Comprobacion de estado: `http://127.0.0.1:8000/health`

## Endpoints

Todos los endpoints de generacion reciben un cuerpo JSON y devuelven una
respuesta validada con un modelo Pydantic. La documentacion interactiva
incluye los esquemas completos de cada peticion y respuesta.

| Metodo | Endpoint | Descripcion |
| --- | --- | --- |
| `GET` | `/` | Comprueba que la API esta activa. |
| `POST` | `/api/keywords/generate` | Genera keywords y clasifica su intencion de busqueda. |
| `POST` | `/api/articles/generate` | Genera un articulo estructurado y optimizado para SEO. |
| `POST` | `/api/metadata/generate` | Genera variantes de titles y descriptions SEO. |
| `POST` | `/api/faqs/extract` | Extrae FAQs y devuelve su esquema JSON-LD `FAQPage`. |
| `POST` | `/api/social/summaries` | Genera publicaciones adaptadas a las plataformas solicitadas. |

## Pruebas

Instala las dependencias de desarrollo y ejecuta la suite sin consumir la API
de OpenAI:

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest
```

Las pruebas comprueban el health check y la validacion del esquema JSON-LD.

### Ejemplo: generar keywords

```bash
curl -X POST http://127.0.0.1:8000/api/keywords/generate \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "inteligencia artificial para empresas",
    "industry": "tecnologia",
    "language": "es"
  }'
```

Ejemplo de respuesta:

```json
{
  "seed_keywords": ["inteligencia artificial", "automatizacion empresarial"],
  "long_tail_keywords": ["como implementar inteligencia artificial en una empresa"],
  "questions": ["Que beneficios aporta la inteligencia artificial a una empresa?"],
  "intent_classification": [
    {
      "keyword": "inteligencia artificial",
      "intent": "informational"
    }
  ]
}
```

## Estructura del proyecto

```text
app/
├── main.py                 # Configuracion de FastAPI y registro de routers
├── config.py               # Variables de entorno y cliente de OpenAI
├── models/                 # Modelos Pydantic de peticion y respuesta
├── routers/                # Endpoints agrupados por funcionalidad
└── services/
    └── seo_service.py      # Prompts y logica de generacion
requirements.txt            # Dependencias del proyecto
```

## Seguridad y costes

- Mantiene las claves fuera del codigo mediante variables de entorno.
- No compartas el archivo `.env` ni expongas las claves en capturas o logs.
- Las peticiones de generacion envian el contenido al proveedor configurado y
  pueden generar costes segun su modelo y plan.
- Para un despliegue en produccion, utiliza un gestor de secretos y configura
  autenticacion, limites de uso y observabilidad antes de exponer la API.
