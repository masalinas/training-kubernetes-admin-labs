# Cuaderno Práctico de Laboratorio y Solucionario Técnico de Kubernetes (30 Horas)
## 214 Ejercicios Prácticos, Comprobaciones y Soluciones Paso a Paso por Diapositiva

<div align="center">

![Kubernetes](https://img.shields.io/badge/Kubernetes-v1.31_%7C_v1.32-326CE5?logo=kubernetes&logoColor=white)
![Duración](https://img.shields.io/badge/Duración-30_Horas-0ea5e9)
![Certificación](https://img.shields.io/badge/Certificación-CKA_%7C_CKS-blue?logo=linuxfoundation&logoColor=white)
![Ejercicios](https://img.shields.io/badge/Ejercicios-214_Prácticas-0ea5e9)
![Soluciones](https://img.shields.io/badge/Solucionario-214_Técnicas-10b981)
![Módulos](https://img.shields.io/badge/Módulos-11_Bloques_(107_Slides)-orange)
![Páginas](https://img.shields.io/badge/Extensión-203_Páginas-purple)
![Deliverable](https://img.shields.io/badge/PDF-kubernetes--administracion--laboratorios.pdf-red?logo=adobeacrobatreader)
![Deliverable](https://img.shields.io/badge/HTML-kubernetes--administracion--laboratorios.html-E34F26?logo=html5&logoColor=white)

**Material Práctico Oficial y Motor de Generación:** Cuaderno de laboratorio completo de 203 páginas maquetadas con diseño editorial profesional, 214 ejercicios prácticos guiados (2 por cada una de las 107 diapositivas del temario oficial), solucionario técnico exhaustivo con verificaciones de éxito, navegación bidireccional mediante hipervínculos internos y esquema jerárquico de marcadores (*Outlines*).

</div>

---

Este repositorio contiene el material práctico completo y el motor de generación documental automatizado para el curso oficial de **Administración de Kubernetes (30 Horas)**. 

Está concebido como el complemento práctico indispensable de las 107 diapositivas del curso, proporcionando exactamente **dos ejercicios guiados por diapositiva** y su correspondiente **solucionario técnico verificado** al final del manual, consolidado en un único documento PDF con estilo editorial de publicación idéntico al estándar de los simulacros de certificación CKA.

---

### Entregables Generados

1. **[dist/kubernetes-administracion-laboratorios.pdf](file:///home/miguel/git/training-kubernetes-admin-labs/dist/kubernetes-administracion-laboratorios.pdf)**: Manual unificado en PDF (203 páginas, 2.7 MB) con portada institucional, guía del alumno, índice interactivo, **Parte I (Cuaderno de 214 Ejercicios)**, página separadora y **Parte II (Solucionario de 214 Resoluciones Técnicas)**. Incluye navegación bidireccional en cada tarjeta (`Ver solución →` ↔ `← Volver al enunciado`) y 242 marcadores jerárquicos integrados en el visor PDF.
2. **[docs/kubernetes-administracion-laboratorios.html](file:///home/miguel/git/training-kubernetes-admin-labs/docs/kubernetes-administracion-laboratorios.html)**: Documento HTML fuente (0.5 MB) con diseño responsivo, tipografía *Inter* y *JetBrains Mono*, badges coloreados por módulo y soporte nativo de impresión A4.

---

### Estructura de Módulos (107 Diapositivas • 214 Ejercicios)

| Módulo | Nombre y Temática | Diapositivas | Ejercicios | Enfoque de Práctica |
| :---: | :--- | :---: | :---: | :--- |
| **M00** | **Introducción y Metodología** | Slides #01 - #04 | 8 ejercicios | Verificación de herramientas CLI (`kubectl`, `kind`, `minikube`) y validación del entorno. |
| **M01** | **Arquitectura Profunda e Instalación** | Slides #05 - #15 | 22 ejercicios | Control Plane, Kubelet, Kubeadm multi-nodo, certificados TLS y configuración `kubeconfig`. |
| **M02** | **Workloads y Ciclo de Vida del Pod** | Slides #16 - #26 | 22 ejercicios | Pods multi-contenedor, Deployments, RollingUpdate, Rollback, StatefulSets, DaemonSets y CronJobs. |
| **M03** | **Redes Avanzadas y Exposición** | Slides #27 - #38 | 24 ejercicios | Services ClusterIP/NodePort/LoadBalancer, Ingress Controller Nginx, CoreDNS y resolución `ndots`. |
| **M04** | **Almacenamiento y Persistencia CSI** | Slides #39 - #48 | 20 ejercicios | Volúmenes CSI, PersistentVolumes, PVCs, políticas de retención, StorageClasses y VolumeSnapshots. |
| **M05** | **Gestión de Recursos y Scheduling** | Slides #49 - #58 | 20 ejercicios | Requests/Limits, QoS classes, LimitRanges, ResourceQuotas, NodeAffinity, PodAntiAffinity y Taints/Tolerations. |
| **M06** | **Seguridad del Clúster y Hardening** | Slides #59 - #71 | 26 ejercicios | RBAC (Roles/ClusterRoles), ServiceAccounts, NetworkPolicies Zero-Trust, Pod Security Standards (PSS) y Secrets. |
| **M07** | **Observabilidad y Troubleshooting** | Slides #72 - #84 | 26 ejercicios | Probes (Liveness/Readiness/Startup), Prometheus, Grafana, Logs JSON, crictl y diagnóstico sistemático. |
| **M08** | **Automatización con Helm** | Slides #85 - #93 | 18 ejercicios | Anatomía de Charts, Templates en Go, `values.yaml`, Releases, Upgrades, Rollbacks y Hooks de ciclo de vida. |
| **M09** | **Operaciones de Día 2 y Mantenimiento** | Slides #94 - #103 | 20 ejercicios | Autoscaling HPA/VPA, Mantenimiento de Nodos (`cordon`/`drain`), PodDisruptionBudgets, Upgrades con Kubeadm y Backup de etcd. |
| **M10** | **Conclusiones y Hoja de Ruta** | Slides #104 - #107 | 8 ejercicios | Síntesis de competencias, herramientas del ecosistema CNCF y simulacros prácticos tipo CKA/CKS. |

---

### Metodología Didáctica y Diseño Dual

Para cada una de las 107 diapositivas se implementa un modelo de aprendizaje progresivo compuesto por:

- **Ejercicio A.1 (Diagnóstico imperativo rápido):** Consulta directa y exploración rápida con `kubectl` para consolidar el concepto teórico central de la diapositiva en menos de 2 minutos.
- **Ejercicio A.2 (Escenario declarativo o prueba en caliente):** Despliegue de un manifiesto YAML, prueba de tolerancia a fallos, política de seguridad o verificación de resiliencia del clúster.
- **Solución Técnica Paso a Paso:** Al final del documento (Parte II), cada ejercicio dispone de su resolución detallada:
  - Paso 1: Manifiestos YAML completos y comandos imperativos exactos.
  - Paso 2: Comando explícito de comprobación del estado esperado en el clúster.
  - Paso 3: Explicación de *Gotchas de Producción* y advertencias técnicas relevantes.

---

### Características de Maquetación y Publicación

- **Diseño Editorial Inspirado en Certificaciones CKA:** Tarjetas de ejercicio con bordes neutros y soluciones en verde esmeralda (`#10b981`), bloques de código oscuros de alto contraste en *JetBrains Mono* y tipografía de lectura *Inter*.
- **Paginación Inteligente:** Reglas CSS avanzadas (`break-inside: avoid;`, `page-break-inside: avoid;`) que garantizan que ninguna tarjeta de ejercicio o solución se corte a mitad de página.
- **Navegación Bidireccional:** Más de 450 hipervínculos internos conectan de forma inmediata los enunciados con sus soluciones correspondientes y viceversa.
- **Marcadores PDF (*Outlines*):** Árbol de marcadores jerárquico de 3 niveles inyectado en el PDF mediante `pypdf`, permitiendo saltar a cualquier módulo o diapositiva desde el panel lateral de cualquier lector PDF (Acrobat Reader, Evince, Preview, Chrome).

---

### Requisitos del Entorno de Compilación

- **Python 3.8+**
- Dependencia Python: `pypdf` (`pip install pypdf`)
- **Google Chrome / Chromium Headless** (instalado en el sistema o gestionado vía Puppeteer cache)

---

### Scripts de Compilación

Para compilar o regenerar el material tras modificar los bancos de ejercicios:

```bash
# 1. Validar la integridad del catálogo (11 módulos, 107 diapositivas, 214 ejercicios):
PYTHONPATH=scripts python3 -m data.registry

# 2. Compilar el HTML unificado y generar el PDF final con marcadores:
PYTHONPATH=scripts python3 scripts/generate_lab_pdf.py
```

La salida se genera automáticamente en:
- `docs/kubernetes-administracion-laboratorios.html`
- `dist/kubernetes-administracion-laboratorios.pdf`

---

### Estructura del Repositorio

```text
training-kubernetes-admin-labs/
├── dist/
│   └── kubernetes-administracion-laboratorios.pdf   # Entregable PDF final (203 págs)
├── docs/
│   └── kubernetes-administracion-laboratorios.html  # Documento HTML fuente completo
├── openspec/                                       # Especificaciones del proyecto
│   ├── changes/archive/                            # Registro histórico de cambios archivados
│   └── specs/lab-exercises-generator/              # Especificación principal de la capacidad
├── scripts/
│   ├── generate_lab_pdf.py                         # Orquestador y compilador Headless PDF + Outlines
│   ├── styles.py                                   # Hoja de estilos CSS de publicación
│   ├── exercise_builders.py                        # Orquestador de constructores de ejercicios
│   ├── data/                                       # Banco de ejercicios y soluciones modularizado
│   │   ├── registry.py                             # Validador y registro central del catálogo
│   │   ├── m00_intro.py                            # Módulo 00 (Slides #01 - #04 • 8 ejercicios)
│   │   ├── m01_architecture.py                     # Módulo 01 (Slides #05 - #15 • 22 ejercicios)
│   │   ├── m02_workloads.py                        # Módulo 02 (Slides #16 - #26 • 22 ejercicios)
│   │   ├── m03_networking.py                       # Módulo 03 (Slides #27 - #38 • 24 ejercicios)
│   │   ├── m04_storage.py                          # Módulo 04 (Slides #39 - #48 • 20 ejercicios)
│   │   ├── m05_scheduling.py                       # Módulo 05 (Slides #49 - #58 • 20 ejercicios)
│   │   ├── m06_security.py                         # Módulo 06 (Slides #59 - #71 • 26 ejercicios)
│   │   ├── m07_observability.py                    # Módulo 07 (Slides #72 - #84 • 26 ejercicios)
│   │   ├── m08_helm.py                             # Módulo 08 (Slides #85 - #93 • 18 ejercicios)
│   │   ├── m09_day2_ops.py                         # Módulo 09 (Slides #94 - #103 • 20 ejercicios)
│   │   └── m10_wrapup.py                           # Módulo 10 (Slides #104 - #107 • 8 ejercicios)
│   └── builders/                                   # Constructores por módulo temático
└── README.md                                       # Documentación general del proyecto
```
