# Design: Generador de Cuaderno de Ejercicios y Solucionario en PDF para Kubernetes Administración

## Context

Para la justificación y requerimientos normativos del sistema, consúltese `proposal.md` y `specs/lab-exercises-generator/spec.md`.

El repositorio `training-kubernetes-admin-labs` es el espacio de trabajo destinado a los laboratorios de administración de Kubernetes. Contamos con:
- La presentación fuente y metadatos de las 107 diapositivas en `/home/miguel/git/training-kubernetes-admin/dist/slides_meta.json` y `/home/miguel/git/training-kubernetes-admin/dist/GUIA_DEL_DOCENTE.md`.
- El motor de renderizado editorial y estilos tipográficos probados en `/home/miguel/git/poc-training-k8s-cka/scripts/generate_cka_exam_pdf.py`.

El objetivo es articular un generador autónomo en este repositorio que compile los 214 ejercicios y soluciones en un PDF unificado de alta fidelidad.

## Goals / Non-Goals

**Goals:**
- Estructurar los 214 ejercicios en paquetes Python modulares (`scripts/data/m00_intro.py` ... `m10_wrapup.py`) para máxima mantenibilidad técnica.
- Implementar una hoja de estilos CSS optimizada para impresión (A4 portrait) idéntica a la estética CKA: tipografía *Inter* / *JetBrains Mono*, bloques de código oscuros, tarjetas contenidas y badges por módulo.
- Compilar mediante Google Chrome Headless e inyectar marcadores jerárquicos de 3 niveles con `pypdf`.
- Generar hipervínculos bidireccionales en HTML (`#sol-ex-XX-Y` <-> `#ex-XX-Y`) para navegación instantánea entre enunciados y soluciones.

**Non-Goals:**
- No se implementa un evaluador/calificador automatizado por CLI en tiempo real (es un cuaderno de estudio y auto-aprendizaje con solucionario).
- No se modifica el código ni los scripts de generación de diapositivas en `training-kubernetes-admin`.

## Decisions

### 1. Arquitectura modular de datos (`scripts/data/`) frente a un único JSON gigantesco
- **Decisión**: Dividir los datos de los 214 ejercicios en módulos Python independientes por cada módulo del curso (`m00.py` a `m10.py`), unificados por un cargador central `registry.py`.
- **Alternativas consideradas**:
  - *Un único archivo JSON*: Difícil de mantener, propenso a errores de escape de strings multilínea (manifiestos YAML y comandos bash).
  - *Archivos Markdown sueltos*: Exigiría un parser complejo para extraer metadatos, comandos y soluciones.
- **Razón**: Python permite definir strings multilínea limpios (`r"""..."""`) para YAMLs y scripts de bash sin problemas de escape, permitiendo además validaciones unitarias inmediatas.

### 2. Estructura unificada en dos partes (Enunciados + Solucionario)
- **Decisión**: Un único archivo PDF con dos grandes secciones consecutivas:
  - **Parte I**: Enunciados de los 214 ejercicios agrupados por módulo y diapositiva.
  - **Página de separación**: Portada interna destacada.
  - **Parte II**: Solucionario completo con sintaxis, YAMLs y verificaciones.
- **Alternativas consideradas**:
  - *Dos PDFs independientes*: Descartado expresamente por el usuario para este caso formativo.
  - *Solución inmediatamente debajo de cada ejercicio*: Descartado pedagógicamente porque impide que el alumno intente resolver el ejercicio de forma autónoma antes de consultar la respuesta.

### 3. Tratamiento de diapositivas de portada y separadores
- **Decisión**: Asignar a las 11 diapositivas de portada/transición ejercicios de tipo **Warm-up y validación de infraestructura** (inspección de nodos, verificación de versiones de `kubectl`, creación de namespaces dedicados para el módulo).
- **Razón**: Cumple estrictamente la regla de "2 ejercicios por slide" (total 214) aportando valor didáctico práctico antes de iniciar la teoría de cada bloque.

### 4. Compilación con Chrome Headless y pypdf
- **Decisión**: Reutilizar el pipeline de Chrome Headless (`--headless --print-to-pdf --no-pdf-header-footer`) combinado con `pypdf` para mapear los identificadores HTML (`named_destinations`) en marcadores navegables.
- **Alternativas consideradas**:
  - *Weasyprint*: Soporte limitado de ciertas características avanzadas de CSS Grid y Google Web Fonts.
  - *LaTeX*: Mayor complejidad de templating para YAMLs y requiere paquetes TeX pesados.

## Risks / Trade-offs

- **[Riesgo] Documento extenso (~80-100 páginas) con posibles roturas indeseadas de tarjetas en el salto de página**  
  → *Mitigación*: Declarar explícitamente en el CSS `break-inside: avoid;` y `page-break-inside: avoid;` en `.exercise-card`, `.solution-card` y `.code-block`.

- **[Riesgo] Detección del binario de Chrome en diferentes distribuciones Linux**  
  → *Mitigación*: Implementar una lista de resolución automática de rutas de Chrome/Chromium (`google-chrome`, `google-chrome-stable`, `chromium`, o rutas Puppeteer del entorno local).

- **[Riesgo] Tiempo de renderizado del PDF con 214 ejercicios**  
  → *Mitigación*: La generación de HTML en memoria toma < 1 segundo; el renderizado de Chrome para 100 páginas A4 toma ~3-5 segundos.
