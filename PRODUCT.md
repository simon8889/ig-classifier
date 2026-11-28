# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Analistas (y lectores/administradores) de un laboratorio académico (ODSC) que clasifican publicaciones
**ficticias** de Instagram en escritorio. El prototipo se presenta en una sustentación académica, así que
también lo evalúa un jurado mirando la pantalla.

## Product Purpose

Clasificar publicaciones como `informativa`, `opinion`, `satira`, `afirmacion_verificable` o `ambigua`,
señalar indicadores lingüísticos de posible desinformación, asignar un nivel de riesgo (`bajo`, `medio`,
`alto`) y priorizar qué publicaciones necesitan revisión humana. No verifica la veracidad de nada.

## Positioning

Un clasificador construido con controles de seguridad visibles: autenticación JWT con bloqueo, roles
leídos de la BD en cada solicitud, CSP estricta, auditoría append-only con cadena de hashes verificable y
minimización de datos (las imágenes no se guardan).

## Operating Context

- Roles: `viewer` (consulta), `analyst` (clasifica, revisa, exporta), `admin` (todo + auditoría).
- Entradas: texto manual, captura de imagen (requiere GEMINI_API_KEY), carga masiva JSON (`/posts/batch`, solo motor de reglas, máx. 100).
- Salidas: tabla de resultados, revisión humana, exportación CSV/JSON, verificación de la cadena de auditoría.
- Un bot (`bot.py`) alimenta el sistema desde una API simulada de Instagram.

## Capabilities and Constraints

- Stack: FastAPI + HTML/CSS/JS sin dependencias ni build; fuentes autoalojadas en `/static`.
- CSP `default-src 'self'`: sin CDNs, sin scripts ni estilos inline; el token vive solo en memoria y el contenido dinámico se inserta con `textContent`.
- Interfaz en español.

## Evidence on Hand

- `data/posts_demo.json`: dataset de demostración. Todo el contenido es ficticio; no inventar métricas de exactitud.

## Product Principles

1. La seguridad se demuestra, no se decora: cada control visible corresponde a uno real.
2. Priorizar la revisión humana: lo que necesita ojos humanos debe ser lo primero que se ve.
3. Honestidad sobre los límites: es un detector de señales, no un verificador de hechos.
4. Eficiencia de escritorio: densidad legible, atajos de teclado y cero pasos innecesarios.
