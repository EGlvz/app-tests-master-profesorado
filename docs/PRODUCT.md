# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack
Artefacto HTML autocontenido publicado en claude.ai (HTML/CSS/JS en un solo fichero), partiendo del artefacto "Banco de tests · Ingeniero Técnico Industrial". Lo construye el hilo "Crear app de tests por asignatura".

## Users
Una alumna del Máster del Profesorado (especialidad Economía), que prepara los exámenes tipo test de sus asignaturas. Dos situaciones de uso confirmadas:
- Ordenador: sesiones largas de estudio, tests más extensos.
- Móvil: ratos sueltos, tests cortos.

## Product Purpose
Practicar los tests de cada asignatura del máster con intentos siempre distintos: se elige asignatura, se configura el intento y la app baraja preguntas y opciones. Éxito: la alumna llega al examen habiendo visto todas las preguntas reales y practicado los temas, y ve su progreso entre intentos.

## Positioning
Reúne en un único sitio las preguntas reales de los cuestionarios del máster (hoy dispersas en Word y PDF con formatos de corrección distintos, algunos escaneados) y un banco nuevo generado a partir de los temas, etiquetando siempre el origen de cada pregunta.

## Operating Context
- Menú principal con las asignaturas: EESF (Educación y entorno social y familiar), PCE (Procesos y contextos educativos), CCE (Currículos y complementos disciplinares en Economía), ADP (Aprendizaje y desarrollo de la personalidad; sin tests reales aún, solo banco generado).
- Fuente de datos: JSON por asignatura en /mnt/project-files/bancos/ (Banco_preguntas_<SIGLA>.json y Extraidas_<SIGLA>.json). Formato: {asignatura, nombre, version, preguntas:[{id, tema, tema_titulo, enunciado, opciones[2-5], correcta, explicacion?, origen}]}.

## Capabilities and Constraints
Confirmado por Eduardo (2026-12-16):
- Configuración antes de cada test nuevo: número de preguntas, temas (uno, varios o todos mezclados) y modo de corrección (inmediata tras cada pregunta o solo al terminar).
- Cada intento baraja el orden de las preguntas y el de sus opciones.
- Se mezclan preguntas reales y generadas, pero cada pregunta indica su origen ("del test" frente a "inventada/generada") y su tema.
- Historial de los 5 últimos intentos por asignatura (como mínimo nota y fecha).
- Preguntas de 2 a 5 opciones (algunas de CCE tienen 3).
- Debe funcionar bien en ordenador y en móvil.
Abierto: si se añade repaso específico de falladas (no pedido); dónde se guarda el historial (almacenamiento del artefacto o local).

## Evidence on Hand
Unas 400 preguntas reales (CCE ~260, EESF ~70, PCE ~40) y bancos generados (EESF 56, PCE 56, CCE 60, ADP 56). Erratas conocidas: duplicados en Extraidas_CCE y Extraidas_PCE; en CCE el test "difícil" contradice los temas en porcentajes de enseñanzas mínimas (los bancos siguen los temas).

## Product Principles
1. Cada intento es distinto: barajar siempre preguntas y opciones.
2. Transparencia del origen: quien estudia sabe siempre si una pregunta es de un test real o generada, y de qué tema.
3. Configurar en segundos: los ajustes del intento caben en una pantalla y recuerdan la última elección.
4. Dos ritmos, una app: sesión larga en ordenador y ratos cortos en el móvil con la misma lógica.
5. Progreso visible: el historial reciente muestra si mejora.

## Accessibility & Inclusion
Uso táctil cómodo en móvil y lectura prolongada en ordenador; contraste suficiente para textos largos. Sin requisitos formales adicionales.
