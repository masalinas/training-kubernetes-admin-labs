#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Data module for MÓDULO 02: Módulo 2: Gestión de Workloads y Ciclo de Vida"""

MODULE_INFO = {
    "id": "m02",
    "name": "MÓDULO 02",
    "title": "Módulo 2: Gestión de Workloads y Ciclo de Vida",
    "color": "#4f46e5",
}

SLIDES_DATA = [
    {
        "slide_num": 16,
        "slide_title": "Gestión de Workloads y Ciclo de Vida",
        "badge": "MÓDULO 02 • ORQUESTACIÓN DE CARGAS",
        "module_name": "MÓDULO 02",
        "exercises": [
            {
                "id": "ex-016-1",
                "number": "16.1",
                "title": "Aprovisionamiento del espacio de nombres para workloads",
                "objective": "Preparar un namespace aislado para todas las prácticas del módulo de cargas de trabajo.",
                "statement": "Cree un Namespace denominado `modulo-workloads` y etiquételo con `tier=apps` y `fase=laboratorio`.",
                "constraints": "Utilice la línea de comandos de forma declarativa o imperativa.",
                "solution": {
                    "steps": [
                        {
                            "title": "Creación del namespace",
                            "code": "kubectl create namespace modulo-workloads --dry-run=client -o yaml | \\\n  kubectl apply -f -",
                            "desc": "Crea el namespace de forma idempotente.",
                        },
                        {
                            "title": "Etiquetado",
                            "code": "kubectl label namespace modulo-workloads tier=apps fase=laboratorio \\\n  --overwrite",
                            "desc": "Asigna las etiquetas correspondientes.",
                        },
                    ],
                    "gotcha": "Usar `--dry-run=client -o yaml | kubectl apply -f -` permite ejecutar scripts de automatización sin que fallen si el namespace ya existía.",
                }
            },
            {
                "id": "ex-016-2",
                "number": "16.2",
                "title": "Configuración de namespace activo y verificación",
                "objective": "Asegurar que todas las operaciones del módulo se ejecuten en modulo-workloads.",
                "statement": "Establezca `modulo-workloads` como namespace activo en su contexto y verifique que no contiene ningún pod previo.",
                "constraints": "Compruebe con `kubectl get pods` sin pasar el parámetro `-n`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Cambio de contexto",
                            "code": "kubectl config set-context --current --namespace=modulo-workloads",
                            "desc": "Fija el namespace de trabajo.",
                        },
                        {
                            "title": "Comprobación de limpieza",
                            "code": "kubectl get all",
                            "desc": "Debe devolver 'No resources found in modulo-workloads namespace.'",
                        },
                    ],
                    "gotcha": "Evite trabajar en el namespace `default` durante pruebas para no mezclar recursos de diferentes módulos del temario.",
                }
            },
        ]
    },
    {
        "slide_num": 17,
        "slide_title": "El Pod: La Unidad Atómica de Cómputo",
        "badge": "MÓDULO 02 • FUNDAMENTOS DE WORKLOADS",
        "module_name": "MÓDULO 02",
        "exercises": [
            {
                "id": "ex-017-1",
                "number": "17.1",
                "title": "Despliegue de un Pod multi-contenedor con volumen compartido",
                "objective": "Entender el patrón Sidecar donde dos contenedores comparten red y almacenamiento efímero.",
                "statement": "Cree un Pod llamado `pod-sidecar` con dos contenedores: un generador de logs (busybox) que escriba la fecha cada segundo en `/var/log/app.log` y un lector (nginx) que monte el mismo volumen emptyDir en `/usr/share/nginx/html`.",
                "constraints": "Ambos contenedores deben compartir un volumen `emptyDir` llamado `shared-data`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Creación del manifiesto multi-contenedor",
                            "code": "cat << 'INNER_EOF' | kubectl apply -f -\napiVersion: v1\nkind: Pod\nmetadata:\n  name: pod-sidecar\n  namespace: modulo-workloads\nspec:\n  volumes:\n  - name: shared-data\n    emptyDir: {}\n  containers:\n  - name: log-writer\n    image: busybox:1.36\n    command: [\"sh\", \"-c\"]\n    args:\n    - \"while true; do date >> /var/log/app.log; sleep 2; done\"\n    volumeMounts:\n    - name: shared-data\n      mountPath: /var/log\n  - name: web-reader\n    image: nginx:alpine\n    volumeMounts:\n    - name: shared-data\n      mountPath: /usr/share/nginx/html\nINNER_EOF",
                            "desc": "Aplica el manifiesto con los dos contenedores compartiendo el volumen.",
                        },
                        {
                            "title": "Verificación de dos contenedores en ejecución",
                            "code": "kubectl get pod pod-sidecar -n modulo-workloads",
                            "desc": "La columna READY debe mostrar '2/2'.",
                        },
                    ],
                    "gotcha": "Ambos contenedores en un Pod comparten la misma interfaz de red (localhost) y espacio de red; no pueden vincularse al mismo puerto TCP simultáneamente.",
                }
            },
            {
                "id": "ex-017-2",
                "number": "17.2",
                "title": "Inspección de logs individualizada por contenedor",
                "objective": "Aprender a depurar y acceder a los logs de un contenedor específico en un Pod multi-contenedor.",
                "statement": "Consulte los logs del contenedor `log-writer` del pod `pod-sidecar` filtrando las últimas 5 líneas. Luego intente ejecutar el comando sin especificar `-c` y analice el error.",
                "constraints": "Use el parámetro `--container` o `-c`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Consulta de logs con selección de contenedor",
                            "code": "kubectl logs pod-sidecar -c log-writer -n modulo-workloads --tail=5",
                            "desc": "Muestra las últimas 5 líneas generadas por el sidecar.",
                        },
                        {
                            "title": "Ejecución sin flag de contenedor",
                            "code": "kubectl logs pod-sidecar -n modulo-workloads 2>&1 | head -n 2",
                            "desc": "Avisa de que al haber múltiples contenedores se debe especificar uno con -c.",
                        },
                    ],
                    "gotcha": "A partir de Kubernetes v1.21, se puede utilizar la anotación `kubectl.kubernetes.io/default-container` para fijar el contenedor por defecto en consultas de logs.",
                }
            },
        ]
    },
    {
        "slide_num": 18,
        "slide_title": "Fases y Condiciones del Pod",
        "badge": "MÓDULO 02 • CICLO DE VIDA",
        "module_name": "MÓDULO 02",
        "exercises": [
            {
                "id": "ex-018-1",
                "number": "18.1",
                "title": "Inspección de las cuatro condiciones nucleares de un Pod",
                "objective": "Auditar el array status.conditions: PodScheduled, Initialized, ContainersReady y Ready.",
                "statement": "Inspeccione mediante `jsonpath` el estado y razón de las 4 condiciones del pod `pod-sidecar` comprobando que todas tengan `status: True`.",
                "constraints": "Formatee la salida en columnas legibles: CONDICION, ESTADO y RAZÓN.",
                "solution": {
                    "steps": [
                        {
                            "title": "Extracción de condiciones",
                            "code": "JP='{range .status.conditions[*]}{.type}{\"\\t\"}{.status}{\"\\t\"}{.reason}'\nJP+='{\"\\n\"}{end}'\nkubectl get pod pod-sidecar -n modulo-workloads -o jsonpath=\"$JP\"",
                            "desc": "Muestra PodScheduled, Initialized, ContainersReady, Ready en True.",
                        },
                        {
                            "title": "Comprobación de fase global",
                            "code": "kubectl get pod pod-sidecar -n modulo-workloads -o \\\n  jsonpath='{.status.phase}'",
                            "desc": "Debe devolver 'Running'.",
                        },
                    ],
                    "gotcha": "Un Pod puede estar en fase 'Running' pero tener 'Ready: False' si alguno de sus contenedores ha fallado su readinessProbe.",
                }
            },
            {
                "id": "ex-018-2",
                "number": "18.2",
                "title": "Simulación y diagnóstico del estado ImagePullBackOff",
                "objective": "Provocar un fallo deliberado de descarga de imagen y diagnosticar la condición del contenedor.",
                "statement": "Despliegue un pod llamado `broken-image` solicitando la imagen inexistente `nginx:super-invalid-tag-999`. Verifique con `kubectl get` la transición a `ImagePullBackOff` y limpie el pod.",
                "constraints": "Diagnostique con `kubectl describe pod` la causa del error en los eventos.",
                "solution": {
                    "steps": [
                        {
                            "title": "Despliegue de imagen inválida",
                            "code": "kubectl run broken-image --image=nginx:super-invalid-tag-999 -n \\\nmodulo-workloads --restart=Never",
                            "desc": "Envía la solicitud con tag erróneo.",
                        },
                        {
                            "title": "Comprobación de estado erróneo",
                            "code": "sleep 4 && kubectl get pod broken-image -n modulo-workloads",
                            "desc": "Muestra STATUS ErrImagePull o ImagePullBackOff.",
                        },
                        {
                            "title": "Inspección de la causa raíz",
                            "code": "kubectl describe pod broken-image -n modulo-workloads | \\\n  grep -A 2 'Failed to pull image'",
                            "desc": "Muestra el código 404 del registry de contenedores.",
                        },
                        {
                            "title": "Limpieza",
                            "code": "kubectl delete pod broken-image -n modulo-workloads --now",
                            "desc": "Elimina el pod fallido.",
                        },
                    ],
                    "gotcha": "`ImagePullBackOff` significa que kubelet intentó descargar la imagen varias veces aplicando un backoff exponencial (10s, 20s, 40s...) hasta un máximo de 5 minutos.",
                }
            },
        ]
    },
    {
        "slide_num": 19,
        "slide_title": "Deployments y ReplicaSets: Gestión Declarativa",
        "badge": "MÓDULO 02 • WORKLOADS",
        "module_name": "MÓDULO 02",
        "exercises": [
            {
                "id": "ex-019-1",
                "number": "19.1",
                "title": "Creación y escalado declarativo de un Deployment",
                "objective": "Dominar el ciclo de control Deployment -> ReplicaSet -> Pods.",
                "statement": "Cree un Deployment llamado `web-deploy` con imagen `nginx:1.24-alpine` y 3 réplicas en `modulo-workloads`. Verifique el hash del ReplicaSet generado automáticamente.",
                "constraints": "Etiquete los pods con `app=web` y `tier=frontend`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Creación imperativa del Deployment",
                            "code": "kubectl create deployment web-deploy --image=nginx:1.24-alpine \\\n--replicas=3 -n modulo-workloads",
                            "desc": "Crea el objeto Deployment.",
                        },
                        {
                            "title": "Verificación del ReplicaSet asociado",
                            "code": "kubectl get rs -n modulo-workloads -l app=web-deploy",
                            "desc": "Muestra el ReplicaSet con el nombre web-deploy-<pod-template-hash>.",
                        },
                        {
                            "title": "Comprobación de réplicas",
                            "code": "kubectl get pods -n modulo-workloads -l app=web-deploy",
                            "desc": "Confirma que los 3 pods están en Running.",
                        },
                    ],
                    "gotcha": "Nunca se deben manipular directamente los ReplicaSets gestionados por un Deployment; cualquier cambio directo será sobreescrito por el bucle de reconciliación.",
                }
            },
            {
                "id": "ex-019-2",
                "number": "19.2",
                "title": "Escalado dinámico y reconciliación de réplicas",
                "objective": "Aumentar y reducir la capacidad de cómputo del Deployment de forma instantánea.",
                "statement": "Escale el deployment `web-deploy` a 5 réplicas. Verifique la creación inmediata de los 2 nuevos pods y luego redúzcalo a 2 réplicas.",
                "constraints": "Use el comando `kubectl scale`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Escalado a 5 réplicas",
                            "code": "kubectl scale deployment web-deploy --replicas=5 -n modulo-workloads",
                            "desc": "Aumenta la escala deseada a 5.",
                        },
                        {
                            "title": "Validación de 5 pods",
                            "code": "kubectl get deployment web-deploy -n modulo-workloads",
                            "desc": "READY debe indicar 5/5.",
                        },
                        {
                            "title": "Reducción a 2 réplicas",
                            "code": "kubectl scale deployment web-deploy --replicas=2 -n modulo-workloads",
                            "desc": "Reduce la escala a 2 réplicas y termina 3 pods de forma limpia.",
                        },
                    ],
                    "gotcha": "Al reducir réplicas, el ReplicaSet prioriza eliminar primero los pods que se encuentren en nodos con mayor densidad de réplicas para mantener la alta disponibilidad.",
                }
            },
        ]
    },
    {
        "slide_num": 20,
        "slide_title": "Estrategias de Actualización: RollingUpdate vs Recreate",
        "badge": "MÓDULO 02 • ESTRATEGIAS",
        "module_name": "MÓDULO 02",
        "exercises": [
            {
                "id": "ex-020-1",
                "number": "20.1",
                "title": "Configuración de RollingUpdate con parámetros maxSurge y maxUnavailable",
                "objective": "Garantizar actualizaciones con cero tiempo de indisponibilidad (Zero Downtime).",
                "statement": "Configure la estrategia de actualización de `web-deploy` para que use `RollingUpdate` con `maxSurge: 1` y `maxUnavailable: 0`.",
                "constraints": "Verifique los parámetros aplicados con `kubectl get deployment -o yaml`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Parcheo de la estrategia de actualización",
                            "code": "PATCH='{\"spec\":{\"strategy\":{\"type\":\"RollingUpdate\",'\nPATCH+='\"rollingUpdate\":{\"maxSurge\":1,\"maxUnavailable\":0}}}}'\nkubectl patch deployment web-deploy -n modulo-workloads \\\n  -p \"$PATCH\"",
                            "desc": "Garantiza que siempre haya al menos el 100% de réplicas disponibles durante el rollout.",
                        },
                        {
                            "title": "Inspección de la estrategia",
                            "code": "JP='{.spec.strategy.rollingUpdate}'\nkubectl get deployment web-deploy -n modulo-workloads -o jsonpath=\"$JP\"",
                            "desc": "Confirma maxSurge=1 y maxUnavailable=0.",
                        },
                    ],
                    "gotcha": "Si fija `maxUnavailable: 0`, el clúster debe contar con capacidad de cómputo libre suficiente en los nodos para alojar los pods 'surge' temporales.",
                }
            },
            {
                "id": "ex-020-2",
                "number": "20.2",
                "title": "Ejecución y monitorización en vivo del Rollout",
                "objective": "Actualizar la versión de la imagen y observar la sustitución progresiva de pods.",
                "statement": "Actualice la imagen de `web-deploy` a `nginx:1.25-alpine` y utilice `kubectl rollout status` para seguir la actualización hasta que finalice con éxito.",
                "constraints": "Compruebe la existencia de dos ReplicaSets durante la transición.",
                "solution": {
                    "steps": [
                        {
                            "title": "Actualización de imagen",
                            "code": "kubectl set image deployment/web-deploy nginx=nginx:1.25-alpine -n \\\n  modulo-workloads",
                            "desc": "Dispara el proceso de actualización continua.",
                        },
                        {
                            "title": "Seguimiento en vivo",
                            "code": "kubectl rollout status deployment/web-deploy -n \\\nmodulo-workloads --timeout=60s",
                            "desc": "Imprime 'deployment \"web-deploy\" successfully rolled out'.",
                        },
                        {
                            "title": "Verificación de ReplicaSets",
                            "code": "kubectl get rs -n modulo-workloads -l app=web-deploy",
                            "desc": "El ReplicaSet antiguo queda con 0 réplicas y el nuevo con 2 réplicas.",
                        },
                    ],
                    "gotcha": "El ReplicaSet antiguo no se borra; permanece con réplicas=0 para permitir un rollback instantáneo en caso de fallo.",
                }
            },
        ]
    },
    {
        "slide_num": 21,
        "slide_title": "Historial de Revisiones y Rollbacks Inmediatos",
        "badge": "MÓDULO 02 • ROLLBACKS",
        "module_name": "MÓDULO 02",
        "exercises": [
            {
                "id": "ex-021-1",
                "number": "21.1",
                "title": "Auditoría del historial de revisiones del Deployment",
                "objective": "Inspeccionar las revisiones registradas en el historial de despliegues.",
                "statement": "Consulte el historial de revisiones del Deployment `web-deploy` e inspeccione los detalles técnicos específicos de la revisión 1.",
                "constraints": "Utilice `kubectl rollout history`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Listado de revisiones",
                            "code": "kubectl rollout history deployment/web-deploy -n modulo-workloads",
                            "desc": "Muestra REVISION y CHANGE-CAUSE.",
                        },
                        {
                            "title": "Detalle de una revisión concreta",
                            "code": "kubectl rollout history deployment/web-deploy --revision=1 \\\n-n modulo-workloads",
                            "desc": "Muestra la plantilla de pod y la imagen que tenía la revisión 1 (nginx:1.24-alpine).",
                        },
                    ],
                    "gotcha": "El número máximo de revisiones retenidas se controla con `spec.revisionHistoryLimit` (por defecto 10 en versiones modernas de K8s).",
                }
            },
            {
                "id": "ex-021-2",
                "number": "21.2",
                "title": "Ejecución de un Rollback inmediato a la revisión anterior",
                "objective": "Revertir de forma atómica una versión en producción ante la detección de anomalías.",
                "statement": "Ejecute un `rollout undo` sobre `web-deploy` para regresar a la revisión previa y verifique que la imagen en ejecución vuelve a ser `nginx:1.24-alpine`.",
                "constraints": "Compruebe la imagen con `jsonpath` sobre los pods activos.",
                "solution": {
                    "steps": [
                        {
                            "title": "Ejecución del rollback",
                            "code": "kubectl rollout undo deployment/web-deploy -n modulo-workloads",
                            "desc": "Inicia la reversión a la versión previa.",
                        },
                        {
                            "title": "Espera a la finalización",
                            "code": "kubectl rollout status deployment/web-deploy -n modulo-workloads",
                            "desc": "Espera a que el rollback complete el reemplazo de pods.",
                        },
                        {
                            "title": "Comprobación de la imagen activa",
                            "code": "JP='{.spec.template.spec.containers[0].image}'\nkubectl get deployment web-deploy -n modulo-workloads -o jsonpath=\"$JP\"",
                            "desc": "Debe devolver 'nginx:1.24-alpine'.",
                        },
                    ],
                    "gotcha": "Un rollback crea una nueva revisión en el historial (ej. revisión 3), no elimina revisiones del historial.",
                }
            },
        ]
    },
    {
        "slide_num": 22,
        "slide_title": "StatefulSets: Cargas con Estado e Identidad",
        "badge": "MÓDULO 02 • STATEFULSETS",
        "module_name": "MÓDULO 02",
        "exercises": [
            {
                "id": "ex-022-1",
                "number": "22.1",
                "title": "Aprovisionamiento del Headless Service para StatefulSet",
                "objective": "Crear el servicio sin IP virtual (clusterIP: None) necesario para la identidad de red del StatefulSet.",
                "statement": "Cree un Service de tipo Headless llamado `srv-headless` en `modulo-workloads` con puerto 80 y selector `app=stateful-app`.",
                "constraints": "El campo `spec.clusterIP` debe ser exactamente `None`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Creación del Headless Service",
                            "code": "cat << 'INNER_EOF' | kubectl apply -f -\napiVersion: v1\nkind: Service\nmetadata:\n  name: srv-headless\n  namespace: modulo-workloads\nspec:\n  clusterIP: None\n  selector:\n    app: stateful-app\n  ports:\n  - port: 80\n    name: web\nINNER_EOF",
                            "desc": "Crea el servicio headless requerido.",
                        },
                        {
                            "title": "Verificación de clusterIP",
                            "code": "kubectl get svc srv-headless -n modulo-workloads",
                            "desc": "CLUSTER-IP debe mostrar exactamente 'None'.",
                        },
                    ],
                    "gotcha": "Un Headless Service no balancea carga por proxy; devuelve directamente las IPs de los pods en los registros A de CoreDNS.",
                }
            },
            {
                "id": "ex-022-2",
                "number": "22.2",
                "title": "Despliegue de un StatefulSet con nombres ordinales predecibles",
                "objective": "Verificar la creación secuencial y nombres deterministas (app-0, app-1).",
                "statement": "Despliegue un StatefulSet llamado `stateful-app` de 2 réplicas asociado a `serviceName: srv-headless` con imagen `nginx:alpine`.",
                "constraints": "Los pods deben nombrarse estrictamente `stateful-app-0` y `stateful-app-1`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Manifiesto del StatefulSet",
                            "code": "cat << 'INNER_EOF' | kubectl apply -f -\napiVersion: apps/v1\nkind: StatefulSet\nmetadata:\n  name: stateful-app\n  namespace: modulo-workloads\nspec:\n  serviceName: srv-headless\n  replicas: 2\n  selector:\n    matchLabels:\n      app: stateful-app\n  template:\n    metadata:\n      labels:\n        app: stateful-app\n    spec:\n      containers:\n      - name: nginx\n        image: nginx:alpine\n        ports:\n        - containerPort: 80\n          name: web\nINNER_EOF",
                            "desc": "Crea el StatefulSet.",
                        },
                        {
                            "title": "Verificación de pods ordinales",
                            "code": "kubectl get pods -n modulo-workloads -l app=stateful-app",
                            "desc": "Muestra stateful-app-0 y stateful-app-1 en estado Running.",
                        },
                    ],
                    "gotcha": "El pod stateful-app-1 no comenzará su creación hasta que stateful-app-0 esté en estado Running y Ready.",
                }
            },
        ]
    },
    {
        "slide_num": 23,
        "slide_title": "StatefulSet en la Práctica: Manifiesto y Headless Service",
        "badge": "MÓDULO 02 • STATEFULSETS",
        "module_name": "MÓDULO 02",
        "exercises": [
            {
                "id": "ex-023-1",
                "number": "23.1",
                "title": "Comprobación de la resolución DNS individual de réplicas",
                "objective": "Validar que cada pod del StatefulSet posee un registro FQDN único en CoreDNS.",
                "statement": "Lance un pod temporal de diagnóstico con `busybox` y resuelva con `nslookup` el nombre DNS directo del pod `stateful-app-0.srv-headless.modulo-workloads.svc.cluster.local`.",
                "constraints": "El comando debe devolver la IP privada exacta del pod stateful-app-0.",
                "solution": {
                    "steps": [
                        {
                            "title": "Resolución DNS de réplica individual",
                            "code": "kubectl run dns-test --rm -it -n modulo-workloads --image=busybox:1.36 \\\n--restart=Never -- nslookup stateful-app-0.srv-headless",
                            "desc": "Resuelve la IP del primer pod ordinal.",
                        },
                        {
                            "title": "Comparación con la IP del pod",
                            "code": "JP='{.status.podIP}'\nkubectl get pod stateful-app-0 -n modulo-workloads -o jsonpath=\"$JP\"",
                            "desc": "Confirma que la IP resuelta coincide con la del pod.",
                        },
                    ],
                    "gotcha": "Esta identidad de red fija permite a motores de bases de datos distribuidas (como Cassandra, Zookeeper o RabbitMQ) mantener quórum entre reinicios.",
                }
            },
            {
                "id": "ex-023-2",
                "number": "23.2",
                "title": "Escalado ordenado y eliminación controlada del StatefulSet",
                "objective": "Observar el apagado en orden inverso (LIFO) de las réplicas del StatefulSet.",
                "statement": "Escale `stateful-app` a 3 réplicas, verifique la aparición de `stateful-app-2`, y posteriormente reduzca a 1 réplica verificando que el primero en eliminarse es el índice más alto.",
                "constraints": "Observe la secuencia de eventos.",
                "solution": {
                    "steps": [
                        {
                            "title": "Escalado a 3 réplicas",
                            "code": "kubectl scale statefulset stateful-app --replicas=3 -n modulo-workloads",
                            "desc": "Crea stateful-app-2 tras estar ready las anteriores.",
                        },
                        {
                            "title": "Reducción a 1 réplica",
                            "code": "kubectl scale statefulset stateful-app --replicas=1 -n modulo-workloads",
                            "desc": "Elimina primero stateful-app-2 y luego stateful-app-1.",
                        },
                        {
                            "title": "Comprobación final",
                            "code": "kubectl get pods -n modulo-workloads -l app=stateful-app",
                            "desc": "Solo sobrevive stateful-app-0.",
                        },
                    ],
                    "gotcha": "Al eliminar un StatefulSet con `kubectl delete`, los volúmenes PVC asociados NO se eliminan automáticamente para proteger los datos frente a borrados accidentales.",
                }
            },
        ]
    },
    {
        "slide_num": 24,
        "slide_title": "DaemonSets: Un Pod en Cada Nodo del Clúster",
        "badge": "MÓDULO 02 • DAEMONSETS",
        "module_name": "MÓDULO 02",
        "exercises": [
            {
                "id": "ex-024-1",
                "number": "24.1",
                "title": "Despliegue de un DaemonSet de recolección de métricas ligeras",
                "objective": "Asegurar que se ejecute exactamente una réplica en cada nodo elegible del clúster.",
                "statement": "Cree un DaemonSet llamado `node-monitor` con imagen `busybox` ejecutando `sleep 3600` en `modulo-workloads`.",
                "constraints": "Verifique que el número de pods creados coincide con el número de nodos disponibles.",
                "solution": {
                    "steps": [
                        {
                            "title": "Manifiesto del DaemonSet",
                            "code": "cat << 'INNER_EOF' | kubectl apply -f -\napiVersion: apps/v1\nkind: DaemonSet\nmetadata:\n  name: node-monitor\n  namespace: modulo-workloads\nspec:\n  selector:\n    matchLabels:\n      name: node-monitor\n  template:\n    metadata:\n      labels:\n        name: node-monitor\n    spec:\n      containers:\n      - name: monitor\n        image: busybox:1.36\n        command: ['sh', '-c', 'sleep 3600']\nINNER_EOF",
                            "desc": "Despliega el DaemonSet.",
                        },
                        {
                            "title": "Verificación por nodo",
                            "code": "kubectl get pods -n modulo-workloads -l name=node-monitor -o wide",
                            "desc": "Muestra un pod asignado a cada nodo.",
                        },
                    ],
                    "gotcha": "Si desea que el DaemonSet se ejecute también en nodos de control plane (master), debe añadir la toleration correspondiente para el taint `node-role.kubernetes.io/control-plane`.",
                }
            },
            {
                "id": "ex-024-2",
                "number": "24.2",
                "title": "Comprobación de la tolerancia automática a nuevos nodos",
                "objective": "Comprender cómo el DaemonSet controller reacciona ante cambios en el clúster.",
                "statement": "Inspeccione la estrategia de actualización de `node-monitor` y compruebe los contadores `desiredNumberScheduled` y `currentNumberScheduled`.",
                "constraints": "Utilice `kubectl get ds` con salida personalizada.",
                "solution": {
                    "steps": [
                        {
                            "title": "Consulta de contadores de DaemonSet",
                            "code": "COLS='NAME:.metadata.name,DESIRED:.status.desiredNumberScheduled'\nCOLS+=',CURRENT:.status.currentNumberScheduled,READY:.status.numberReady'\nkubectl get ds node-monitor -n modulo-workloads -o custom-columns=\"$COLS\"",
                            "desc": "Verifica sincronización de contadores.",
                        },
                        {
                            "title": "Limpieza",
                            "code": "kubectl delete ds node-monitor -n modulo-workloads",
                            "desc": "Elimina el DaemonSet y sus pods asociados.",
                        },
                    ],
                    "gotcha": "En Kubernetes moderno es el `default-scheduler` quien programa los pods del DaemonSet respetando afinidades y taints, en lugar del antiguo daemonset-controller.",
                }
            },
        ]
    },
    {
        "slide_num": 25,
        "slide_title": "Jobs y CronJobs: Tareas Batch y Programadas",
        "badge": "MÓDULO 02 • BATCH & CRON",
        "module_name": "MÓDULO 02",
        "exercises": [
            {
                "id": "ex-025-1",
                "number": "25.1",
                "title": "Creación y seguimiento de un Job batch de cómputo único",
                "objective": "Ejecutar una tarea de cálculo hasta que finalice exitosamente (restartPolicy: OnFailure).",
                "statement": "Cree un Job llamado `job-calc-pi` que ejecute un contenedor con `perl` calculando 50 decimales de Pi (`perl -Mbignum=bpi -wle 'print bpi(50)'`).",
                "constraints": "Debe configurarse con `backoffLimit: 2` y `restartPolicy: OnFailure`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Manifiesto del Job",
                            "code": "cat << 'INNER_EOF' | kubectl apply -f -\napiVersion: batch/v1\nkind: Job\nmetadata:\n  name: job-calc-pi\n  namespace: modulo-workloads\nspec:\n  backoffLimit: 2\n  template:\n    spec:\n      restartPolicy: OnFailure\n      containers:\n      - name: pi\n        image: perl:5.34-slim\n        command: [\"perl\", \"-Mbignum=bpi\", \"-wle\", \"print bpi(50)\"]\nINNER_EOF",
                            "desc": "Lanza el cálculo de Pi.",
                        },
                        {
                            "title": "Comprobación de finalización",
                            "code": "kubectl wait --for=condition=complete job/job-calc-pi -n \\\nmodulo-workloads --timeout=60s",
                            "desc": "Espera a que el Job pase a estado Complete.",
                        },
                        {
                            "title": "Lectura del resultado",
                            "code": "kubectl logs -l job-name=job-calc-pi -n modulo-workloads",
                            "desc": "Muestra el número Pi impreso en la salida estándar.",
                        },
                    ],
                    "gotcha": "Los pods creados por un Job finalizado no se eliminan automáticamente para permitir auditar sus logs y códigos de salida.",
                }
            },
            {
                "id": "ex-025-2",
                "number": "25.2",
                "title": "Configuración de un CronJob programado cada minuto",
                "objective": "Programar ejecuciones periódicas tipo cron en el clúster con límite de retención.",
                "statement": "Cree un CronJob llamado `cron-heartbeat` que imprima 'Heartbeat OK' cada minuto (`*/1 * * * *`) reteniendo un máximo de 2 jobs exitosos pasados.",
                "constraints": "Fije `successfulJobsHistoryLimit: 2`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Creación imperativa del CronJob",
                            "code": "kubectl create cronjob cron-heartbeat \\\n  --image=busybox:1.36 \\\n  --schedule=\"*/1 * * * *\" \\\n  -n modulo-workloads \\\n  -- sh -c 'echo \"Heartbeat OK at $(date)\"'",
                            "desc": "Crea la tarea cron recurrente.",
                        },
                        {
                            "title": "Ajuste del límite de historial",
                            "code": "PATCH='{\"spec\":{\"successfulJobsHistoryLimit\":2}}'\nkubectl patch cronjob cron-heartbeat -n modulo-workloads -p \"$PATCH\"",
                            "desc": "Limita los jobs exitosos retenidos a 2.",
                        },
                        {
                            "title": "Inspección del CronJob",
                            "code": "kubectl get cronjob cron-heartbeat -n modulo-workloads",
                            "desc": "Muestra SCHEDULE, SUSPEND, ACTIVE y LAST SCHEDULE.",
                        },
                    ],
                    "gotcha": "Si una tarea tarda más en ejecutarse que la frecuencia de su schedule, configure `concurrencyPolicy: Forbid` para evitar que se solapen dos ejecuciones simultáneas.",
                }
            },
        ]
    },
    {
        "slide_num": 26,
        "slide_title": "Ciclo de Terminación del Pod: Cierre Limpio",
        "badge": "MÓDULO 02 • CICLO DE VIDA",
        "module_name": "MÓDULO 02",
        "exercises": [
            {
                "id": "ex-026-1",
                "number": "26.1",
                "title": "Configuración de preStop Hook y tiempo de gracia extendido",
                "objective": "Permitir a una aplicación finalizar conexiones activas y persistir estado antes del SIGKILL.",
                "statement": "Despliegue un Pod llamado `graceful-shutdown` con `terminationGracePeriodSeconds: 30` y un hook `preStop` que escriba 'Shutting down...' y duerma durante 5 segundos antes de salir.",
                "constraints": "Verifique que el pod se levanta correctamente en `modulo-workloads`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Manifiesto con preStop hook",
                            "code": "cat << 'INNER_EOF' | kubectl apply -f -\napiVersion: v1\nkind: Pod\nmetadata:\n  name: graceful-shutdown\n  namespace: modulo-workloads\nspec:\n  terminationGracePeriodSeconds: 30\n  containers:\n  - name: web\n    image: nginx:alpine\n    lifecycle:\n      preStop:\n        exec:\n          command: [\"sh\", \"-c\"]\n          args: [\"echo 'Cierre ordenado iniciado' > /dev/stderr; sleep 5\"]\nINNER_EOF",
                            "desc": "Configura el hook de apagado ordenado.",
                        },
                        {
                            "title": "Comprobación de pod activo",
                            "code": "kubectl get pod graceful-shutdown -n modulo-workloads",
                            "desc": "Confirma estado Running.",
                        },
                    ],
                    "gotcha": "El tiempo de ejecución del `preStop` hook consume parte del `terminationGracePeriodSeconds`; si el hook excede dicho periodo, kubelet enviará SIGKILL inmediatamente.",
                }
            },
            {
                "id": "ex-026-2",
                "number": "26.2",
                "title": "Verificación del tiempo de gracia durante la eliminación del Pod",
                "objective": "Observar la fase Terminating respetando los segundos de cierre limpio.",
                "statement": "Elimine el pod `graceful-shutdown` y mida con el comando `time` de Linux que el proceso de eliminación tarda al menos 5 segundos en completarse sin ser forzado.",
                "constraints": "No utilice el flag `--force` ni `--now`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Eliminación cronometrada",
                            "code": "time kubectl delete pod graceful-shutdown -n modulo-workloads",
                            "desc": "Muestra que el comando tarda ~6 segundos (5s de hook + SIGTERM).",
                        },
                        {
                            "title": "Confirmación de eliminación",
                            "code": "kubectl get pod graceful-shutdown -n modulo-workloads 2>&1 || \\\n  echo 'Pod eliminado limpiamente'",
                            "desc": "Verifica que el pod ya no existe en etcd.",
                        },
                    ],
                    "gotcha": "Forzar la eliminación de un pod con `--force --grace-period=0` elimina inmediatamente el objeto de etcd, pero el contenedor puede seguir corriendo temporalmente en el nodo worker.",
                }
            },
        ]
    },
]
