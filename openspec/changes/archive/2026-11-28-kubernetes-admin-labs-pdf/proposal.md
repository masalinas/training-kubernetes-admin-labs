# Proposal: Generador de Cuaderno de Ejercicios y Solucionario en PDF para Kubernetes Administración

## Why

Los alumnos del curso oficial de "Kubernetes Administración: Clústeres, Seguridad, Observabilidad y Día 2" necesitan afianzar de forma práctica e inmediata los conceptos teóricos y arquitectónicos presentados a lo largo de las 107 diapositivas del temario. Actualmente se cuenta con la presentación y la guía docente, pero se carece de un cuaderno de laboratorio integrado que ofrezca micro-ejercicios prácticos guiados para cada diapositiva con un solucionario técnico riguroso.

Este cambio introduce un pipeline de generación documental que compila 214 ejercicios sencillos (2 por cada diapositiva) junto con su solucionario paso a paso en un único documento PDF con estética editorial profesional idéntica a la simulación CKA del proyecto hermano.

## What Changes

- **Banco de datos modular de ejercicios (214 ejercicios)**: Estructuración de 2 ejercicios prácticos sencillos por cada una de las 107 diapositivas (cubriendo los 11 módulos, M00 a M10), con enunciados claros, objetivos didácticos, restricciones y soluciones paso a paso con comandos `kubectl`, manifiestos YAML y verificaciones.
- **Documento PDF unificado en dos partes**:
  - **Parte I (Enunciados)**: Cuaderno de ejercicios para el alumno con metadatos de módulo, contexto de ejecución e hipervínculos directos a la solución.
  - **Página separadora de sección**: Transición visual clara entre el cuaderno de trabajo y el solucionario.
  - **Parte II (Solucionario Técnico)**: Guía de resolución con comandos imperativos rápidos, manifiestos declarativos, comandos de comprobación y gotchas habituales, con enlace de retorno al enunciado.
- **Sistema de diseño visual editorial (estilo CKA)**: Implementación de plantilla HTML/CSS con tipografía moderna (*Inter* y *JetBrains Mono*), tarjetas de contenido, insignias temáticas por módulo, banners de cabecera y pie de página con numeración dinámica A4.
- **Motor de compilación headless y marcadores**: Pipeline automatizado con Google Chrome Headless e inyección de árbol jerárquico de bookmarks (PDF Outline) mediante `pypdf` para navegación ágil por módulo y diapositiva.

## Capabilities

### New Capabilities
- `lab-exercises-generator`: Motor de generación documental y compilación que transforma el catálogo de ejercicios y soluciones técnicas en un documento PDF unificado de alta fidelidad, con navegación bidireccional y esquema de marcadores.

### Modified Capabilities
*(Ninguna; repositorio de laboratorios de nueva creación sin capacidades previas registradas).*

## Impact

- **Código nuevo en el repositorio**:
  - `scripts/data/`: Módulos de datos con los 214 ejercicios y soluciones agrupados por módulo (`m00_intro.py` a `m10_wrapup.py`).
  - `scripts/generate_lab_pdf.py`: Orquestador de renderizado HTML, compilación Chrome Headless y post-procesado con `pypdf`.
  - `dist/`: Ubicación de salida del PDF compilado (`kubernetes-administracion-laboratorios.pdf`).
- **Dependencias**:
  - `python3` con biblioteca `pypdf` instalada.
  - `google-chrome` o `chromium` (o Puppeteer headless shell en el entorno Linux).
- **Compatibilidad**:
  - Ejercicios diseñados para clústeres Kubernetes estándar v1.31/v1.32 (Minikube / Kind o Kubeadm en VirtualBox según el módulo).
