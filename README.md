# Interview Lab

[![CI](https://github.com/jaydelmoral/interview-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/jaydelmoral/interview-lab/actions/workflows/ci.yml)
![License: AGPL-3.0](https://img.shields.io/badge/code-AGPL--3.0-blue)
![Content: CC BY 4.0](https://img.shields.io/badge/content-CC%20BY%204.0-lightgrey)

🇬🇧 [English README](README.en.md)

**Simulador local de entrevistas técnicas que arma un examen a la medida del puesto que buscas.**
Pega la vacante o tu CV, elige seniority, lenguaje y módulos, y practica con **temporizador por sección**, **pruebas ocultas** que compilan y ejecutan tu código Java y un reporte de **qué reforzar**. Todo corre en tu equipo: tu CV no se envía a ningún lado.

![Landing](docs/img/landing.jpg)

## ¿Qué problema resuelve?
Las entrevistas técnicas fallan por razones previsibles: no tener IDE, la presión del tiempo, casos borde olvidados, formatos de pregunta desconocidos y **leer mal el enunciado en inglés**. Interview Lab te deja ensayar justo eso, con el tipo de examen que pide *tu* vacante.

## Características
- **Simulacros a la medida:** análisis local (sin IA ni internet) de CV o vacante → detecta seniority, lenguaje/versión y módulos; tú ajustas.
- **Módulos:** código y Big O, "predice la salida" (Java 8–21), SQL, QA (TDD y BDD), microservicios, DevOps, arquitectura, seguridad, Unix. *(IA/LLMs: próximamente.)*
- **Temporizador por sección** (estándar, exigente −20 %, relajado +25 %), reanudable. Un **menú de secciones** te deja empezar por la que prefieras, marcar secciones como completadas y **revisarlas y editarlas** mientras dure su tiempo.
- **Calificador real:** compila y ejecuta pruebas ocultas en una JVM, con tiempos, y explica *qué falló, por qué y cómo mejorar*.
- **Práctica guiada:** **Ejecutar** prueba tu código con los ejemplos o con tus propias entradas (sin gastar un envío), consola con lo esperado y lo obtenido, errores con su línea, y pistas, teoría y una solución explicada en modo Aprender (bloqueadas en modo Entrevista).
- **Evaluación general de código:** varias tareas de dificultad creciente con **un solo reloj**, navegación libre, autoguardado, crédito parcial y un puntaje de 0 a 600 con una **fórmula propia y documentada**; contadores de integridad opcionales e informativos (sin vigilancia: no se guarda ningún texto ni sale nada de tu equipo).
- **Bilingüe ES/EN** y **ayuda en español** para enunciados en inglés: botón para traducir o recuadro al pasar el cursor.
- **Mi banco:** pega enlaces (con lectura segura) o apuntes y conviértelos en preguntas y tarjetas. Generación local; **IA local opcional con Ollama** (tu texto no sale de tu equipo) o con tu propia llave en la nube.
- **Banco con fuentes:** cada pregunta cita documentación oficial y lleva estado de revisión (borrador/revisada); niveles Senior, Staff y Principal; bancos grandes como *paquetes* privados aparte (`packs/`).
- **Historial:** tus simulacros y envíos quedan en SQLite local, con tendencias y temas débiles.
- **Editor tipo VS Code opcional** (Monaco): `python3 tools/fetch_monaco.py` descarga una versión fijada y verifica su hash. Con él, **sugerencias de código como las de un IDE para Java** (métodos tras el punto con sus tipos, ayuda de parámetros, el tipo al pasar el cursor, plantillas como `sout`, los errores del compilador subrayados mientras escribes y el `import` de una clase estándar agregado por ti), encendidas por defecto y con una casilla en ⚙ para apagarlas.
- **Instalador de lenguajes** (`python3 install.py`): tú decides qué instalar; la app nunca instala nada. PDF opcional con `pdftotext`.
- **Tus propios ejercicios:** plantilla + validador; los datos quedan en `workspace/`, fuera de git.
- **Úsalo desde tu asistente (MCP):** `interview-lab-mcp` conecta **tu** Interview Lab con Claude Code, Claude Desktop, Cursor o VS Code, **solo de lectura**: pistas una por una, revisión de tu última entrega, teoría y un plan para tu semana. En Claude Code, un plugin añade una *skill* de entrenador y tres comandos (`/interview-lab:today`, `:review`, `:explain`). Nunca ve las soluciones: la app las bloquea hasta tu primera entrega, para cualquier cliente. Guía: [docs/MCP.md](docs/MCP.md).
- **Tablero de resultados:** antes de empezar ves cómo se evalúa (ejemplo etiquetado); al terminar, tu reporte real con KPIs, resultado por sección, tiempo, perfil por módulo, **áreas de oportunidad** priorizadas y las preguntas a repasar. Se guarda como PDF.
- Modo claro/oscuro con botón (sigue tu sistema hasta que eliges) y el logotipo de cada modo.

![Tablero de resultados](docs/img/dashboard-sample.jpg)

![Examen con traducción al pasar el cursor](docs/img/exam-hover-translation.jpg)

El editor con asistencia de código (el editor Monaco opcional): los errores del compilador subrayados mientras escribes, los métodos del tipo real con sus tipos y el `import` que arregla una clase desconocida.

![Un error subrayado, con el mensaje del compilador](docs/img/editor-errors.png)
![Los métodos de una List después del punto](docs/img/editor-suggestions.png)
![El arreglo rápido que agrega el import](docs/img/editor-import.png)

## Inicio rápido
La imagen publicada (linux/amd64 y linux/arm64, con el editor incluido), sin clonar nada:
```bash
mkdir -p workspace && docker run --rm -p 127.0.0.1:8765:8765 -v "$PWD/workspace:/data" --user "$(id -u):$(id -g)" \
  --read-only --tmpfs /tmp:size=256m,exec --cap-drop ALL --security-opt no-new-privileges:true \
  ghcr.io/jaydelmoral/interview-lab:latest      # abre http://localhost:8765
```
O desde el código fuente:
```bash
git clone https://github.com/jaydelmoral/interview-lab.git
cd interview-lab
docker compose up --build      # abre http://localhost:8765
```
Sin Docker: JDK 21 + Python 3.9+ → `python3 server.py`. Detalles, variables y solución de problemas: **[docs/INSTALL.md](docs/INSTALL.md)**. Guía de uso con capturas: **[docs/USER-GUIDE.md](docs/USER-GUIDE.md)**.

## Arquitectura en una imagen
Un solo proceso Python (solo biblioteca estándar), arquitectura **hexagonal** y contenido como datos.

```mermaid
flowchart LR
    B["Navegador<br/>HTML + JS sin build"] -->|JSON| W["web<br/>Host/Origin/JSON guard"]
    W --> A["application<br/>casos de uso + puertos"]
    A --> D["domain<br/>reglas puras"]
    A -.puertos.-> X["adapters<br/>archivos · JVM · fetch seguro · generadores"]
    X --> J[("JDK 21<br/>pruebas ocultas")]
    X --> F[("workspace/<br/>tus datos")]
```
Diagramas C4, secuencias, modelo de datos y despliegue: **[docs/architecture/](docs/architecture/README.md)**.

## Decisiones de diseño (ADR)
Cada decisión importante está documentada: [14 ADR](docs/architecture/adr/README.md). Algunas:
| Decisión | ADR |
|---|---|
| Local primero, un proceso, solo biblioteca estándar | [0002](docs/architecture/adr/0002-local-first-single-process.md) |
| Capas hexagonales con puertos | [0003](docs/architecture/adr/0003-hexagonal-layering.md) |
| Calificar en JVM por prueba + contenedor endurecido | [0004](docs/architecture/adr/0004-jvm-subprocess-grading-and-container-hardening.md) |
| Examen reproducible; respuestas solo en el servidor | [0007](docs/architecture/adr/0007-exam-as-reproducible-definition.md) |
| Guardia de mismo origen (CSRF y DNS rebinding) | [0008](docs/architecture/adr/0008-same-origin-guard.md) |
| Lectura de enlaces a prueba de SSRF | [0009](docs/architecture/adr/0009-ssrf-safe-link-fetching.md) |
| IA como puerto opcional, con la llave del usuario | [0011](docs/architecture/adr/0011-optional-ai-generator-port.md) |

## Calidad y seguridad
- **45 pruebas automáticas** (dominio, adaptadores, API de extremo a extremo y JVM real) + validador de contenido en CI.
- Servidor solo en `127.0.0.1`; verifica `Host` y `Origin`; el código se califica sin tus variables de entorno y con límites de tiempo y memoria; contenedor sin privilegios y de solo lectura.
- **No es un sandbox para código hostil** y no debe exponerse a internet. Modelo de amenazas: **[docs/SECURITY-MODEL.md](docs/SECURITY-MODEL.md)**.

## Agrega tus ejercicios
```bash
python3 tools/new_problem.py mi-ejercicio "Mi título" --domain retail
python3 tools/validate.py mi-ejercicio
```
Usa un **giro** (aerolínea, banco…) en vez de nombres de empresas y escribe con tus palabras: **[docs/CONTENT-GUIDELINES.md](docs/CONTENT-GUIDELINES.md)**. Eres responsable de los derechos de lo que agregues.

## Documentación
[Índice](docs/README.md) · [Guía de uso](docs/USER-GUIDE.md) · [Instalación](docs/INSTALL.md) · [Arquitectura](docs/architecture/README.md) · [ADR](docs/architecture/adr/README.md) · [API](docs/API.md) · [Seguridad](docs/SECURITY-MODEL.md) · [Asistente (MCP)](docs/MCP.md) · [Roadmap](docs/ROADMAP.md) · [Contribuir](CONTRIBUTING.md)

## Licencias, autoría y avisos
- **Código:** [AGPL-3.0](LICENSE) con términos adicionales de atribución (ver [NOTICE](NOTICE)); si necesitas otras condiciones, hay [licencia comercial](LICENSE-COMMERCIAL.md). **Ejercicios, quiz y textos:** [CC BY 4.0](LICENSE-CONTENT.md) (texto oficial en `LICENSE-CONTENT.txt`). **Logotipos y marca de Collaboration: todos los derechos reservados**, no cubiertos por esas licencias; quien haga un fork debe reemplazarlos (`web/brand/brand.json`).
- Autoría: **Javier Morales Barrera ([@jaydelmoral](https://github.com/jaydelmoral))**, creado junto con **Claude** (asistente de IA de Anthropic). Ver [AUTHORS.md](AUTHORS.md) y [NOTICE](NOTICE).
- Proyecto independiente: **no está afiliado, patrocinado ni respaldado** por Oracle, los titulares de Java®, Spring u otras marcas, ni por plataformas de pruebas de código. Las marcas pertenecen a sus dueños y se usan solo para identificar tecnologías.
- Los ejercicios son originales (ideas algorítmicas clásicas con enunciados, datos y giros de negocio propios). Sin garantía (ver AGPL-3.0); practicar aquí no garantiza resultados en ninguna entrevista.
- El banco de conceptos y las preguntas se redactaron con ayuda de IA: **contrástalos con la documentación oficial**.
