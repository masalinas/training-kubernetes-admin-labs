# Spec Delta: lab-exercises-generator

## Purpose

Proporciona la generación automatizada y compilación de 214 ejercicios prácticos guiados de administración de Kubernetes (2 por diapositiva) y su solucionario técnico verificado en un único documento PDF con diseño editorial profesional y navegación bidireccional.

## ADDED Requirements

### Requirement: Cobertura exhaustiva de diapositivas y estructura de ejercicios
El sistema SHALL estructurar exactamente dos ejercicios prácticos para cada una de las 107 diapositivas de la presentación oficial del curso, abarcando los 11 módulos (M00 a M10). Cada ejercicio SHALL incluir identificación de módulo y diapositiva, objetivo formativo, enunciado con restricciones claras y resolución técnica completa.

#### Scenario: Carga y validación del banco completo de ejercicios
- **WHEN** el motor de generación carga el catálogo de ejercicios
- **THEN** se verifican exactamente 214 ejercicios correspondientes a las 107 diapositivas sin omitir ningún módulo del temario oficial.

### Requirement: Generación de documento PDF unificado en dos partes
El sistema SHALL compilar un único archivo PDF que organice de forma secuencial la portada institucional, la guía de preparación de laboratorio para el alumno, la Parte I (cuaderno de enunciados de los 214 ejercicios), una página separadora de sección y la Parte II (solucionario técnico paso a paso).

#### Scenario: Compilación del archivo PDF final
- **WHEN** se ejecuta el pipeline de compilación documental
- **THEN** se genera un único archivo PDF en la carpeta de distribución conteniendo tanto los enunciados como las soluciones completas sin cortes anómalos de página.

### Requirement: Soluciones técnicas reproducibles y verificables
Cada una de las soluciones generadas en la Parte II SHALL proporcionar los comandos imperativos de `kubectl` o manifiestos declarativos en YAML necesarios para resolver la tarea, junto con un comando explícito de comprobación del estado esperado en el clúster.

#### Scenario: Ejecución de verificación en una solución
- **WHEN** el alumno consulta la resolución de cualquier ejercicio en la Parte II
- **THEN** dispone de la sintaxis exacta de ejecución y de un comando de validación para contrastar el resultado en su clúster de prácticas.

### Requirement: Navegación bidireccional y esquema jerárquico de marcadores
El sistema SHALL generar hipervínculos internos entre cada enunciado de la Parte I y su respectiva solución en la Parte II (y viceversa), e inyectar en el PDF un árbol jerárquico de marcadores (*Outlines*) estructurado por Partes, Módulos y Diapositivas para facilitar la navegación rápida.

#### Scenario: Navegación por esquema de marcadores en el visor PDF
- **WHEN** el usuario abre el documento PDF en un visor compatible
- **THEN** se visualiza el árbol de marcadores con acceso directo a cada módulo y diapositiva, y los hipervínculos internos permiten saltar instantáneamente entre enunciados y soluciones.

### Requirement: Estilo visual editorial y fidelidad tipográfica
El documento generado SHALL implementar el sistema de estilos de publicación del proyecto hermano CKA, utilizando tipografías *Inter* y *JetBrains Mono*, tamaño de página A4 con márgenes optimizados, cabeceras y pies de página con numeración dinámica, insignias de estado y bloques de código con contraste adecuado.

#### Scenario: Renderizado estético y paginación
- **WHEN** el motor headless procesa las hojas de estilo del documento
- **THEN** los saltos de página respetan la integridad de las tarjetas de ejercicios y el formato visual mantiene la consistencia editorial requerida.
