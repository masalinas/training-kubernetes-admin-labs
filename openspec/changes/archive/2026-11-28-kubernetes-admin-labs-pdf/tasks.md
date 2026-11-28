# Tasks: Implementación del Generador de Cuaderno de Laboratorio y Solucionario en PDF

## 1. Infraestructura de Scripting y Estilos Visuales

- [x] 1.1 Configurar estructura de directorios (`scripts/data/`, `dist/`, `docs/`) y script base con detección automática de binarios de Google Chrome / Chromium y verificación de importación de `pypdf`.
- [x] 1.2 Implementar hoja de estilos CSS de publicación (Inter, JetBrains Mono, tarjetas de ejercicio `.exercise-card`, cajas de solución `.solution-card`, badges por módulo, reglas de corte de página `break-inside: avoid` y encabezados/pies A4).

## 2. Banco de Ejercicios y Solucionario - Bloque 1 (M00 a M05)

- [x] 2.1 Crear `scripts/data/m00_intro.py` con 8 ejercicios y soluciones (Slides #01 a #04: Introducción, Metodología, Prerrequisitos de laboratorio y Roadmap).
- [x] 2.2 Crear `scripts/data/m01_architecture.py` con 22 ejercicios y soluciones (Slides #05 a #15: Control Plane, Workers, CNI Calico/Flannel, Kubeadm y Kubeconfig).
- [x] 2.3 Crear `scripts/data/m02_workloads.py` con 22 ejercicios y soluciones (Slides #16 a #26: Pods, Ciclo de vida, Deployments, RollingUpdate, StatefulSets, DaemonSets, Jobs/CronJobs).
- [x] 2.4 Crear `scripts/data/m03_networking.py` con 24 ejercicios y soluciones (Slides #27 a #38: Services ClusterIP/NodePort/LoadBalancer, Ingress, CoreDNS y ndots).
- [x] 2.5 Crear `scripts/data/m04_storage.py` con 20 ejercicios y soluciones (Slides #39 a #48: CSI, PV, PVC, Retención, StorageClass dinámico, Snapshots).
- [x] 2.6 Crear `scripts/data/m05_scheduling.py` con 20 ejercicios y soluciones (Slides #49 a #58: Requests/Limits, QoS, Cuotas, nodeSelector, Afinidad de Nodos y Pods, Taints/Tolerations).

## 3. Banco de Ejercicios y Solucionario - Bloque 2 (M06 a M10)

- [x] 3.1 Crear `scripts/data/m06_security.py` con 26 ejercicios y soluciones (Slides #59 a #71: RBAC Roles/RoleBindings, ServiceAccounts, NetworkPolicies, PSS y Secretos).
- [x] 3.2 Crear `scripts/data/m07_observability.py` con 26 ejercicios y soluciones (Slides #72 a #84: Sondas Liveness/Readiness/Startup, Prometheus, Grafana, Logs y Troubleshooting metódico).
- [x] 3.3 Crear `scripts/data/m08_helm.py` con 18 ejercicios y soluciones (Slides #85 a #93: Anatomía de Helm Chart, Templates Go, values.yaml, Releases, Rollbacks y Hooks).
- [x] 3.4 Crear `scripts/data/m09_day2_ops.py` con 20 ejercicios y soluciones (Slides #94 a #103: Autoscaling HPA/VPA, Mantenimiento Cordon/Drain, PDB, Upgrade Kubeadm y Backup/Restore de etcd).
- [x] 3.5 Crear `scripts/data/m10_wrapup.py` con 8 ejercicios y soluciones (Slides #104 a #107: Competencias finales, simulacros CKA/CKS y herramientas de ecosistema).

## 4. Ensamblado del Documento HTML y Navegación Bidireccional

- [x] 4.1 Implementar `scripts/data/registry.py` que consolide y valide la integridad del catálogo (verificando exactamente 107 diapositivas y 214 ejercicios con IDs correlativos).
- [x] 4.2 Construir el generador HTML en `scripts/generate_lab_pdf.py` con Portada, Guía del alumno, Parte I (Enunciados), Separador de sección y Parte II (Solucionario), inyectando anclas cruzadas `#sol-ex-...` y `#ex-...`.

## 5. Compilación a PDF, Inyección de Marcadores y Verificación

- [x] 5.1 Implementar en `scripts/generate_lab_pdf.py` la compilación headless mediante Chrome y la inyección de marcadores jerárquicos (*Outlines*) con `pypdf`.
- [x] 5.2 Ejecutar la compilación completa para generar `dist/kubernetes-administracion-laboratorios.pdf` y verificar la integridad de las 214 soluciones, paginación y navegación de marcadores.
