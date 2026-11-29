#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Data module for MÓDULO 00: Introducción y Metodología"""

MODULE_INFO = {
    "id": "m00",
    "name": "MÓDULO 00",
    "title": "Introducción y Metodología",
    "color": "#2563eb",
}

SLIDES_DATA = [
    {
        "slide_num": 1,
        "slide_title": "KUBERNETES ADMINISTRACIÓN",
        "badge": "CURSO DE ADMINISTRACIÓN AVANZADA • 30 HORAS",
        "module_name": "MÓDULO 00",
        "exercises": [
            {
                "id": "ex-001-1",
                "number": "1.1",
                "title": "Verificación del cliente local kubectl",
                "objective": "Comprobar la versión instalada de kubectl sin requerir conexión activa al clúster.",
                "statement": "Ejecute el comando de kubectl adecuado para inspeccionar la versión del cliente en formato YAML, verificando que la versión mayor sea 1 y la menor >= 30.",
                "constraints": "Debe utilizar el flag que inhibe la conexión al servidor de API.",
                "solution": {
                    "steps": [
                        {
                            "title": "Ejecución de la consulta",
                            "code": "kubectl version --client -o yaml",
                            "desc": "Consulta la versión del binario cliente en formato estructurado YAML.",
                        },
                        {
                            "title": "Validación de versión",
                            "code": "kubectl version --client | grep -E 'Client Version: v1\\.(3[0-9])'",
                            "desc": "Confirma que el cliente pertenece a una versión moderna compatible.",
                        },
                    ],
                    "gotcha": "Si no se pasa el parámetro `--client`, en versiones anteriores a 1.28 el comando intentaba contactar al servidor y se bloqueaba por timeout.",
                }
            },
            {
                "id": "ex-001-2",
                "number": "1.2",
                "title": "Inspección de conectividad básica con el Control Plane",
                "objective": "Validar la conectividad de red y estado del endpoint del kube-apiserver.",
                "statement": "Utilice `kubectl cluster-info` para identificar la dirección IP y puerto del plano de control activo configurado en su kubeconfig.",
                "constraints": "El comando debe devolver el estado de los servicios core del clúster.",
                "solution": {
                    "steps": [
                        {
                            "title": "Obtención de endpoints del clúster",
                            "code": "kubectl cluster-info",
                            "desc": "Muestra los URLs del Kubernetes control plane y CoreDNS.",
                        },
                        {
                            "title": "Comprobación de latencia y estado",
                            "code": "kubectl cluster-info dump --output-directory=/tmp/k8s-cluster-summary || \\\n  kubectl get nodes",
                            "desc": "Verifica que el apiserver responde con código HTTP 200.",
                        },
                    ],
                    "gotcha": "Si obtiene un error 'connection refused', verifique que su entorno Minikube o máquinas virtuales Kubeadm estén encendidas y con la red activa.",
                }
            },
        ]
    },
    {
        "slide_num": 2,
        "slide_title": "Objetivos Formativos del Curso",
        "badge": "MÓDULO 00 • INTRODUCCIÓN",
        "module_name": "MÓDULO 00",
        "exercises": [
            {
                "id": "ex-002-1",
                "number": "2.1",
                "title": "Descubrimiento de recursos y verbos disponibles en la API",
                "objective": "Explorar el catálogo completo de tipos de recursos registrados en el API Server.",
                "statement": "Liste todos los recursos de la API que tienen soporte para Namespaces (`namespaced: true`), filtrando únicamente los de la versión `v1` core.",
                "constraints": "Use `kubectl api-resources` con flags de filtrado de nombres y orden.",
                "solution": {
                    "steps": [
                        {
                            "title": "Filtrado de recursos con namespace",
                            "code": "kubectl api-resources --namespaced=true --api-group='' -o wide",
                            "desc": "Lista Pods, Services, ConfigMaps, Secrets, etc. del grupo core.",
                        },
                        {
                            "title": "Comprobación de verbos soportados",
                            "code": "kubectl api-resources | grep -E '^pods\\s'",
                            "desc": "Verifica que los pods soportan verbos create, delete, get, list, patch, update, watch.",
                        },
                    ],
                    "gotcha": "Distinguir entre recursos globales (como Nodes, Namespaces, ClusterRoles) y recursos dependientes de namespace es vital para no cometer errores en políticas RBAC.",
                }
            },
            {
                "id": "ex-002-2",
                "number": "2.2",
                "title": "Verificación de versiones de API habilitadas",
                "objective": "Auditar los grupos y versiones de la API expuestos por el kube-apiserver.",
                "statement": "Ejecute `kubectl api-versions` y filtre para comprobar si las APIs de `apps/v1`, `batch/v1`, y `networking.k8s.io/v1` están activas.",
                "constraints": "Verifique que ninguna versión deprecated (como `extensions/v1beta1`) esté en uso.",
                "solution": {
                    "steps": [
                        {
                            "title": "Consulta de versiones",
                            "code": "kubectl api-versions | grep -E '^(apps|batch|networking\\.k8s\\.io)/v1$'",
                            "desc": "Muestra los grupos estables requeridos para el temario.",
                        },
                        {
                            "title": "Verificación de salida",
                            "code": "kubectl api-versions | wc -l",
                            "desc": "Confirma que hay al menos 30 grupos/versiones de API registrados en el clúster.",
                        },
                    ],
                    "gotcha": "Las APIs beta deprecadas en versiones previas a v1.25 rompen manifiestos antiguos. En v1.31+ solo se deben usar grupos estables v1.",
                }
            },
        ]
    },
    {
        "slide_num": 3,
        "slide_title": "Estrategia Dual de Laboratorio Práctico",
        "badge": "MÓDULO 00 • METODOLOGÍA",
        "module_name": "MÓDULO 00",
        "exercises": [
            {
                "id": "ex-003-1",
                "number": "3.1",
                "title": "Creación y aislamiento de un Namespace de laboratorio",
                "objective": "Aislar los entornos de prueba para evitar colisiones con el namespace default.",
                "statement": "Cree de forma imperativa un Namespace llamado `lab-preparacion` etiquetado con `entorno=formacion` y `curso=k8s-admin`.",
                "constraints": "No utilizar archivos YAML intermediarios.",
                "solution": {
                    "steps": [
                        {
                            "title": "Creación imperativa",
                            "code": "kubectl create namespace lab-preparacion",
                            "desc": "Crea el namespace en el clúster.",
                        },
                        {
                            "title": "Etiquetado del namespace",
                            "code": "kubectl label namespace lab-preparacion entorno=formacion curso=k8s-admin",
                            "desc": "Asigna las etiquetas organizativas requeridas.",
                        },
                    ],
                    "gotcha": "Los nombres de los namespaces deben cumplir el estándar DNS RFC 1123 (minúsculas, números y guiones).",
                }
            },
            {
                "id": "ex-003-2",
                "number": "3.2",
                "title": "Configuración del contexto de trabajo por defecto",
                "objective": "Cambiar el namespace activo en el contexto actual de Kubeconfig para ahorrar tecleo.",
                "statement": "Configure el contexto actual de `kubectl` para que apunte automáticamente al namespace `lab-preparacion` sin modificar otros contextos.",
                "constraints": "Compruebe el cambio lanzando una consulta de recursos sin el flag `-n`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Modificación del contexto actual",
                            "code": "kubectl config set-context --current --namespace=lab-preparacion",
                            "desc": "Fija el namespace por defecto en el archivo ~/.kube/config.",
                        },
                        {
                            "title": "Validación del namespace activo",
                            "code": "kubectl config view --minify | grep namespace:",
                            "desc": "Muestra que el contexto activo ahora apunta a lab-preparacion.",
                        },
                    ],
                    "gotcha": "Recuerde devolver el contexto a `default` al finalizar las sesiones para no dejar recursos huérfanos sin advertirlo.",
                }
            },
        ]
    },
    {
        "slide_num": 4,
        "slide_title": "Hoja de Ruta del Temario Oficial (9 Módulos)",
        "badge": "MÓDULO 00 • TEMARIO",
        "module_name": "MÓDULO 00",
        "exercises": [
            {
                "id": "ex-004-1",
                "number": "4.1",
                "title": "Exploración de la documentación interna con kubectl explain",
                "objective": "Aprender a consultar la referencia de esquemas de recursos directamente en la terminal.",
                "statement": "Utilice `kubectl explain` de forma recursiva para explorar los campos disponibles en `pod.spec.containers.resources`.",
                "constraints": "Identifique los campos exactos para definir peticiones (requests) y límites (limits).",
                "solution": {
                    "steps": [
                        {
                            "title": "Consulta de esquema",
                            "code": "kubectl explain pod.spec.containers.resources",
                            "desc": "Muestra la documentación embebida de claims, limits y requests.",
                        },
                        {
                            "title": "Inspección de subcampos",
                            "code": "kubectl explain pod.spec.containers.resources.limits",
                            "desc": "Explica la sintaxis de tipos de datos para CPU y memoria.",
                        },
                    ],
                    "gotcha": "`kubectl explain --recursive` es una de las herramientas más potentes durante incidentes o exámenes prácticos cuando no se dispone de navegador web.",
                }
            },
            {
                "id": "ex-004-2",
                "number": "4.2",
                "title": "Limpieza y reinicio del entorno de preparación",
                "objective": "Eliminar de forma limpia los recursos creados en la fase de prueba.",
                "statement": "Restaure el contexto actual de kubectl al namespace `default` y elimine de forma síncrona el namespace `lab-preparacion`.",
                "constraints": "Verifique que el namespace ya no existe en el listado.",
                "solution": {
                    "steps": [
                        {
                            "title": "Restauración de contexto",
                            "code": "kubectl config set-context --current --namespace=default",
                            "desc": "Regresa el foco al namespace estándar.",
                        },
                        {
                            "title": "Eliminación del namespace",
                            "code": "kubectl delete namespace lab-preparacion --timeout=60s",
                            "desc": "Elimina en cascada todos los objetos contenidos en el namespace.",
                        },
                    ],
                    "gotcha": "Al eliminar un namespace, el Kubernetes controller manager ejecuta finalizers en todos sus recursos. Si un pod no responde al cierre, el namespace queda en estado Terminating.",
                }
            },
        ]
    },
]
