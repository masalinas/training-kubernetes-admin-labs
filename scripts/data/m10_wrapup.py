#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Data module for MÓDULO 10: Conclusiones y Hoja de Ruta"""

MODULE_INFO = {
    "id": "m10",
    "name": "MÓDULO 10",
    "title": "Conclusiones y Hoja de Ruta",
    "color": "#9333ea",
}

SLIDES_DATA = [
    {
        "slide_num": 104,
        "slide_title": "Conclusiones y Hoja de Ruta",
        "badge": "MÓDULO 10 • CIERRE Y EVALUACIÓN",
        "module_name": "MÓDULO 10",
        "exercises": [
            {
                "id": "ex-104-1",
                "number": "104.1",
                "title": "Aprovisionamiento del espacio de nombres de cierre de laboratorio",
                "objective": "Aislar las tareas finales de consolidación y balance de competencias.",
                "statement": "Cree el namespace `modulo-conclusiones` y configure su contexto de trabajo en él.",
                "constraints": "Debe operar como último espacio de nombres del curso.",
                "solution": {
                    "steps": [
                        {
                            "title": "Creación del namespace",
                            "code": "kubectl create namespace modulo-conclusiones --dry-run=client -o yaml | kubectl apply -f -",
                            "desc": "Crea el namespace.",
                        },
                        {
                            "title": "Fijación del contexto",
                            "code": "kubectl config set-context --current --namespace=modulo-conclusiones",
                            "desc": "Fija el namespace de trabajo.",
                        },
                    ],
                    "gotcha": "El dominio de la administración de Kubernetes no termina en el temario; la evolución del ecosistema CNCF requiere aprendizaje continuo.",
                }
            },
            {
                "id": "ex-104-2",
                "number": "104.2",
                "title": "Auditoría de estado de salud consolidado de todos los nodos",
                "objective": "Verificar que el clúster termina el curso en perfecto estado de funcionamiento.",
                "statement": "Ejecute una consulta completa sobre todos los nodos del clúster verificando que ninguno presenta taints residuales ni condiciones de presión.",
                "constraints": "Todos los nodos deben reflejar STATUS `Ready` sin `SchedulingDisabled`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Auditoría de estado de nodos",
                            "code": "kubectl get nodes -o wide",
                            "desc": "Verifica que todos los nodos están Ready.",
                        },
                        {
                            "title": "Comprobación de ausencia de taints inesperados",
                            "code": "kubectl get nodes -o custom-columns=NAME:.metadata.name,TAINTS:.spec.taints",
                            "desc": "Confirma que solo existen los taints estándar de control plane.",
                        },
                    ],
                    "gotcha": "Dejar un nodo con taints residuales tras unas prácticas puede provocar que despliegues futuros se queden en Pending sin motivo aparente.",
                }
            },
        ]
    },
    {
        "slide_num": 105,
        "slide_title": "Resumen de Competencias Adquiridas",
        "badge": "MÓDULO 10 • BALANCE DEL CURSO",
        "module_name": "MÓDULO 10",
        "exercises": [
            {
                "id": "ex-105-1",
                "number": "105.1",
                "title": "Inventario exhaustivo de recursos desplegados en el clúster",
                "objective": "Consolidar el balance de objetos administrados durante los 10 módulos formativos.",
                "statement": "Ejecute un inventario general que contabilice el número total de Namespaces, Deployments, StatefulSets, DaemonSets, Services y PVCs activos en el clúster.",
                "constraints": "Utilice `kubectl get` con conteo por líneas.",
                "solution": {
                    "steps": [
                        {
                            "title": "Conteo consolidado de recursos",
                            "code": "echo \"Namespaces:   $(kubectl get ns --no-headers | wc -l)\"\necho \"Deployments:  $(kubectl get deploy -A --no-headers | wc -l)\"\necho \"StatefulSets: $(kubectl get sts -A --no-headers | wc -l)\"\necho \"DaemonSets:   $(kubectl get ds -A --no-headers | wc -l)\"\necho \"Services:     $(kubectl get svc -A --no-headers | wc -l)\"\necho \"PVCs:         $(kubectl get pvc -A --no-headers | wc -l)\" ",
                            "desc": "Imprime el cuadro de mando de recursos del clúster.",
                        },
                        {
                            "title": "Verificación de estabilidad",
                            "code": "kubectl get pods -A --field-selector=status.phase!=Running,status.phase!=Succeeded",
                            "desc": "Confirma que no hay cargas rotas en ningún namespace.",
                        },
                    ],
                    "gotcha": "`kubectl get all` no muestra 'todo'; recursos como Ingress, PVCs, Secretos, Roles o CRDs deben consultarse explícitamente.",
                }
            },
            {
                "id": "ex-105-2",
                "number": "105.2",
                "title": "Auditoría de eventos recientes del clúster para detección de advertencias",
                "objective": "Asegurar que no existen advertencias (Warnings) críticas desatendidas en el clúster.",
                "statement": "Liste todos los eventos de tipo `Warning` ocurridos en todos los namespaces durante la última hora.",
                "constraints": "Utilice `--field-selector type=Warning`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Filtrado de eventos de advertencia",
                            "code": "kubectl get events -A --field-selector type=Warning --sort-by='.metadata.creationTimestamp' 2>/dev/null | tail -n 10 || echo 'No hay eventos de tipo Warning en el clúster'",
                            "desc": "Aísla problemas de conectividad, caídas o cuotas excedidas.",
                        },
                        {
                            "title": "Diagnóstico de normalidad",
                            "code": "echo 'Un clúster sano en producción debe tener un ratio de Warnings cercano a cero.'",
                            "desc": "Criterio de referencia para operaciones de Día 2.",
                        },
                    ],
                    "gotcha": "Un exceso de eventos `FailedScheduling` o `BackOff` satura la memoria del apiserver y genera ruido en los canales de alerta.",
                }
            },
        ]
    },
    {
        "slide_num": 106,
        "slide_title": "Hoja de Ruta de Certificación: CKA y CKS",
        "badge": "MÓDULO 10 • CERTIFICACIONES CNCF",
        "module_name": "MÓDULO 10",
        "exercises": [
            {
                "id": "ex-106-1",
                "number": "106.1",
                "title": "Configuración de entorno de máxima velocidad para exámenes oficiales CKA/CKS",
                "objective": "Aprender los atajos de teclado y alias indispensables para resolver tareas contra reloj.",
                "statement": "Configure en su sesión de terminal los alias canónicos de examen: `k=kubectl`, autocompletado de bash y las variables rápidas de generación de YAML (`export do='--dry-run=client -o yaml'`).",
                "constraints": "Pruebe la creación de un pod en 3 segundos usando los atajos.",
                "solution": {
                    "steps": [
                        {
                            "title": "Configuración de alias y variables de velocidad",
                            "code": "alias k=kubectl\nsource <(kubectl completion bash)\ncomplete -F __start_kubectl k\nexport do=\"--dry-run=client -o yaml\"\nexport now=\"--force --grace-period=0\" ",
                            "desc": "Configura los atajos oficiales recomendados por la Linux Foundation.",
                        },
                        {
                            "title": "Prueba de velocidad imperativa",
                            "code": "k run fast-pod --image=nginx:alpine $do > /tmp/fast.yaml && head -n 8 /tmp/fast.yaml && rm /tmp/fast.yaml",
                            "desc": "Genera el esqueleto YAML de un pod en 1 segundo sin tocar el clúster.",
                        },
                    ],
                    "gotcha": "En el examen CKA oficial dispondrá de 120 minutos para 17 preguntas; memorizar `export do='--dry-run=client -o yaml'` ahorra más de 25 minutos de tecleo.",
                }
            },
            {
                "id": "ex-106-2",
                "number": "106.2",
                "title": "Simulación de resolución de escenario típico de examen CKA",
                "objective": "Desplegar un Deployment con Service ClusterIP asociado en un solo comando rápido.",
                "statement": "Cree un Deployment llamado `cka-target` con 2 réplicas de Nginx en `modulo-conclusiones` y expóngalo simultáneamente en el puerto 8080 mediante la CLI.",
                "constraints": "Tiempo objetivo de resolución: menos de 30 segundos.",
                "solution": {
                    "steps": [
                        {
                            "title": "Creación rápida de deployment",
                            "code": "k create deployment cka-target --image=nginx:alpine --replicas=2 -n modulo-conclusiones",
                            "desc": "Crea el deployment.",
                        },
                        {
                            "title": "Exposición instantánea de servicio",
                            "code": "k expose deployment cka-target --port=8080 --target-port=80 --name=cka-target-svc -n modulo-conclusiones",
                            "desc": "Crea el servicio asociado en un único paso.",
                        },
                        {
                            "title": "Comprobación de endpoints",
                            "code": "k get ep cka-target-svc -n modulo-conclusiones",
                            "desc": "Verifica que el servicio ha descubierto las 2 réplicas.",
                        },
                        {
                            "title": "Limpieza inmediata",
                            "code": "k delete deployment,svc cka-target cka-target-svc -n modulo-conclusiones $now 2>/dev/null",
                            "desc": "Limpia con borrado instantáneo.",
                        },
                    ],
                    "gotcha": "En los exámenes de certificación no use editores lentos ni escriba YAMLs a mano desde cero; genere siempre la base con `kubectl create/run ... --dry-run=client -o yaml > f.yaml` y edite solo lo necesario.",
                }
            },
        ]
    },
    {
        "slide_num": 107,
        "slide_title": "Herramientas Indispensables y Recursos Recomendados",
        "badge": "MÓDULO 10 • RECURSOS Y COMUNIDAD",
        "module_name": "MÓDULO 10",
        "exercises": [
            {
                "id": "ex-107-1",
                "number": "107.1",
                "title": "Verificación del ecosistema de plugins Krew de kubectl",
                "objective": "Aprender a extender las capacidades nativas de kubectl con plugins comunitarios.",
                "statement": "Compruebe si el gestor de plugins `krew` está instalado o documente los tres plugins de productividad más utilizados: `ctx`, `ns` y `neat`.",
                "constraints": "Documente la función de cada herramienta.",
                "solution": {
                    "steps": [
                        {
                            "title": "Búsqueda de plugins instalados",
                            "code": "kubectl krew version 2>/dev/null || kubectl plugin list",
                            "desc": "Lista plugins disponibles en el PATH.",
                        },
                        {
                            "title": "Top 3 de plugins indispensables",
                            "code": "echo '1. kubectl-ctx / kubectl-ns: Alternancia instantánea entre clústeres y namespaces.'\necho '2. kubectl-neat: Limpia metadatos irrelevantes (creationTimestamp, status, uid) de los YAMLs exportados.'\necho '3. k9s: Consola interactiva de terminal en curses para navegación visual ultrarrápida del clúster.'",
                            "desc": "Resumen de herramientas de cabecera del administrador.",
                        },
                    ],
                    "gotcha": "`kubectl neat` es fundamental para GitOps: limpia el 'ruido' autogenerado por el API Server antes de confirmar los archivos YAML en repositorios de Git.",
                }
            },
            {
                "id": "ex-107-2",
                "number": "107.2",
                "title": "Limpieza final absoluta y restauración del contexto default",
                "objective": "Dejar el clúster completamente limpio y restablecido en el namespace default.",
                "statement": "Elimine todos los namespaces de laboratorio creados durante el curso (`modulo-workloads`, `modulo-redes`, `modulo-storage`, `modulo-scheduling`, `modulo-seguridad`, `modulo-observabilidad`, `modulo-helm`, `modulo-dia2`, `modulo-conclusiones`) y restaure el contexto a `default`.",
                "constraints": "El clúster debe quedar en estado original idéntico al inicio del curso.",
                "solution": {
                    "steps": [
                        {
                            "title": "Restauración de contexto a default",
                            "code": "kubectl config set-context --current --namespace=default",
                            "desc": "Devuelve el foco al namespace principal.",
                        },
                        {
                            "title": "Eliminación en bloque de namespaces de laboratorio",
                            "code": "kubectl delete ns modulo-workloads modulo-redes modulo-storage modulo-scheduling modulo-seguridad modulo-observabilidad modulo-helm modulo-dia2 modulo-conclusiones --timeout=120s 2>/dev/null || echo 'Namespaces eliminados o en proceso de cierre'",
                            "desc": "Limpia la totalidad de cargas del curso.",
                        },
                        {
                            "title": "Comprobación de namespaces restantes",
                            "code": "kubectl get ns",
                            "desc": "Confirma que solo sobreviven los namespaces del sistema (default, kube-system, kube-public, kube-node-lease).",
                        },
                    ],
                    "gotcha": "Felicidades por completar los 214 ejercicios del curso oficial de Kubernetes Administración. ¡Tu clúster está limpio y listo para producción!",
                }
            },
        ]
    },
]
