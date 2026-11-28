# ODSC · Prototipo de clasificación de publicaciones (laboratorio)

Bot + backend (FastAPI) + interfaz web para clasificar publicaciones **ficticias** como
`informativa`, `opinion`, `satira`, `afirmacion_verificable` o `ambigua`, con indicadores de posible
desinformación, revisión humana, auditoría y reportes CSV/JSON.

> No verifica la veracidad de nada: detecta señales lingüísticas y prioriza qué revisar a mano.
> No se conecta a Instagram: la fuente es una API local simulada (`/mock-instagram/v1/media`).

## Puesta en marcha

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # y completa JWT_SECRET (instrucción dentro del archivo)
uvicorn app.main:app --reload
```

Al crearse la BD se crea un usuario predeterminado por rol: `admin`, `analyst` y `viewer`.
Sus contraseñas se toman de `DEFAULT_ADMIN_PASSWORD`, `DEFAULT_ANALYST_PASSWORD` y
`DEFAULT_VIEWER_PASSWORD` en `.env`; si están vacías se generan aleatoriamente y se muestran
una sola vez en la consola. Para crear usuarios adicionales:

```bash
python create_user.py analista2 analyst   # pide la contraseña por teclado
```

Abre http://127.0.0.1:8000. `GEMINI_API_KEY` es opcional: sin ella funciona solo el motor de reglas
(el análisis de capturas de imagen sí la necesita).

## Interfaz

Pensada para escritorio (HTML/CSS/JS sin dependencias, fuentes servidas desde `static/fonts`):

- **Cola**: despachos ordenados por prioridad de revisión (FLASH = riesgo alto, URGENTE = medio,
  RUTINA = bajo), con búsqueda, filtros y panel de detalle para confirmar o corregir la categoría.
- **Ingreso** (analyst/admin): texto, captura de imagen o lote JSON (acepta el formato de
  `data/posts_demo.json`).
- **Auditoría** (admin): últimos eventos con su enlace de hash y verificación de la cadena completa.
- Atajos: `/` buscar, `J`/`K` moverse en la cola, `Esc` cerrar el despacho, `N` nuevo despacho,
  `R` actualizar.

## Ejecutar el bot (lee la fuente simulada, clasifica, exporta y evalúa)

```bash
export BOT_USER=analista1 BOT_PASSWORD='tu-clave'     # Windows PowerShell: $env:BOT_USER="..."
python bot.py
```

Genera `reports/reporte_*.csv|json` e imprime exactitud, falsos positivos/negativos de riesgo y la
matriz esperada→obtenida.

## Pruebas de seguridad

```bash
python -m pytest -v
```

Usan una base de datos temporal y no tocan tus datos. Los resultados y capturas que entregues deben
ser **los de tu propia ejecución**.

## Roles

| Rol | Puede |
|---|---|
| viewer | Consultar publicaciones |
| analyst | Lo anterior + clasificar, revisar/corregir, exportar |
| admin | Todo + ver y verificar la auditoría |

## Controles implementados (para tu matriz de controles)

| Control | Dónde |
|---|---|
| Autenticación JWT con expiración, hash scrypt, mensajes genéricos, bloqueo tras 5 fallos | `app/security.py`, `app/main.py` (`/auth/login`) |
| Autorización por rol (el rol se lee de la BD en cada solicitud) | `require_role` en `app/security.py` |
| Validación estricta de entradas (tipos, longitudes, patrones, campos extra prohibidos) | `app/schemas.py` |
| Validación del contenido real de imágenes (firma, no cabecera), límite de tamaño | `sniff_image` en `app/main.py` |
| Secretos solo por entorno; arranque falla si falta `JWT_SECRET` | `app/config.py`, `.gitignore` |
| Auditoría append-only con cadena de hashes y verificación | `app/db.py`, `/audit/verify` |
| Limitación de solicitudes (login, API, LLM) | `rate_limit` en `app/security.py` |
| Protección contra duplicados (id y hash del contenido) | `insert_post` en `app/main.py` |
| Cabeceras de seguridad y CSP estricta (sin scripts inline) | middleware en `app/main.py`, `static/` |
| Manejo de errores sin filtrar detalles ni valores recibidos | handlers en `app/main.py` |
| Defensa básica contra inyección en el prompt (el contenido se trata como datos) | `SYSTEM_PROMPT` en `app/analyzer.py` |
| Exportación CSV protegida contra inyección de fórmulas | `_safe_cell` en `app/main.py` |
| Minimización de datos (la imagen subida no se guarda) | `/posts/image` |

## Limitaciones conocidas (útiles para el informe y la sustentación)

- El motor de reglas es léxico: no entiende contexto, ironía sin marcas ni verdad de los hechos.
- El conjunto `data/posts_demo.json` y las reglas se escribieron juntos, así que la exactitud que
  muestra el bot es optimista. Amplía el dataset con publicaciones propias y difíciles.
- Rate limiting y bloqueo de cuenta son en memoria / por proceso: con varios workers habría que
  moverlos a Redis o a la BD.
- Sin HTTPS en local: en un despliegue real iría detrás de un proxy con TLS.
- SQLite sin cifrado en reposo.
