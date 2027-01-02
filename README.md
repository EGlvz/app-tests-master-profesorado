# App de tests del Máster del Profesorado

App web para practicar los tests de EESF, PCE, CCE y ADP. La versión principal es `app-interfaz/` ("Tests del máster").

- `app-interfaz/`: versión elegida por Eduardo ("Tests del máster"). `tests-master-offline.html` se abre sin conexión; `build_data.py` regenera `preguntas.json` a partir de `bancos/`.
- `app/index.html`: primera versión, por asignatura (copia). Se abre directamente en el navegador (no necesita servidor).
- `bancos/`: preguntas en JSON. `Extraidas_<SIGLA>.json` salen de los cuestionarios reales de cada asignatura; `Banco_preguntas_<SIGLA>.json` son preguntas generadas a partir de los temas.
- `build/`: scripts. `extract.py`, `ocr_moodle.py` y `post.py` extraen las preguntas de los Word/PDF (incluido OCR de los PDF escaneados); `build.py` mete todos los JSON de `bancos/` en `template.html` y genera `app/index.html`.
- `docs/`: definición de producto y `preguntas-retiradas.json` (preguntas quitadas por no tener respaldo en el temario).

Formato de pregunta: `{id, tema, tema_titulo, enunciado, opciones[2-5], correcta (índice desde 0), explicacion?, origen, fijas?, tema_estimado?}`.

Para añadir preguntas: crea o edita un JSON en `bancos/` con ese formato y vuelve a ejecutar `build.py` (ajusta las rutas del principio del script).
