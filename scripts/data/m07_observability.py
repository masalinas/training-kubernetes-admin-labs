#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Data module for MÓDULO 07: Módulo 7: Observabilidad y Troubleshooting"""

MODULE_INFO = {
    "id": "m07",
    "name": "MÓDULO 07",
    "title": "Módulo 7: Observabilidad y Troubleshooting",
    "color": "#0284c7",
}

SLIDES_DATA = [
    {
        "slide_num": 72,
        "slide_title": "Observabilidad y Troubleshooting",
        "badge": "MÓDULO 07 • OBSERVABILIDAD Y DIAGNÓSTICO",
        "module_name": "MÓDULO 07",
        "exercises": [
            {
                "id": "ex-072-1",
                "number": "72.1",
                "title": "Aprovisionamiento del espacio de nombres para observabilidad",
                "objective": "Aislar las prácticas de monitorización, sondas de salud y escenarios de troubleshooting.",
                "statement": "Cree el namespace `modulo-observabilidad` con la etiqueta `módulo=observabilidad` y fíjelo como contexto activo.",
                "constraints": "Debe operar de forma aislada.",
                "solution": {
                    "steps": [
                        {
                            "title": "Creación del namespace",
                            "code": "kubectl create namespace modulo-observabilidad --dry-run=client -o yaml | \\\n  kubectl apply -f -",
                            "desc": "Crea el namespace.",
                        },
                        {
                            "title": "Fijación del contexto",
                            "code": "kubectl config set-context --current --namespace=modulo-observabilidad",
                            "desc": "Fija el namespace de trabajo.",
                        },
                    ],
                    "gotcha": "Tener un namespace dedicado permite generar fallos controlados (CrashLoopBackOff, OOMKilled) sin alertar a otros servicios de la infraestructura.",
                }
            },
            {
                "id": "ex-072-2",
                "number": "72.2",
                "title": "Verificación del endpoint de métricas nativo del API Server",
                "objective": "Comprobar que el apiserver expone sus métricas en formato estándar Prometheus.",
                "statement": "Ejecute una consulta autenticada al endpoint `/metrics` del kube-apiserver mediante `kubectl get --raw` filtrando por métricas de peticiones HTTP.",
                "constraints": "Utilice `kubectl get --raw /metrics`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Consulta de métricas raw del apiserver",
                            "code": "kubectl get --raw /metrics | grep -E '^apiserver_request_total' | head -n 5",
                            "desc": "Muestra contadores de peticiones por código y verbo.",
                        },
                        {
                            "title": "Comprobación de métricas de etcd en apiserver",
                            "code": "kubectl get --raw /metrics | \\\ngrep -E '^etcd_request_duration_seconds_count' | \\\n  head -n 3",
                            "desc": "Muestra latencias de interacción con etcd.",
                        },
                    ],
                    "gotcha": "El endpoint `/metrics` del apiserver está protegido con autenticación de K8s; `kubectl get --raw` inyecta automáticamente sus credenciales de administrador.",
                }
            },
        ]
    },
    {
        "slide_num": 73,
        "slide_title": "Los Tres Pilares de la Observabilidad Cloud-Native",
        "badge": "MÓDULO 07 • PILARES",
        "module_name": "MÓDULO 07",
        "exercises": [
            {
                "id": "ex-073-1",
                "number": "73.1",
                "title": "Inspección de logs en vivo con seguimiento y marcas de tiempo",
                "objective": "Dominar el streaming de logs en tiempo real para correlación de incidencias.",
                "statement": "Despliegue un pod emisor de logs en `modulo-observabilidad` e inspeccione su salida utilizando `kubectl logs -f --timestamps`.",
                "constraints": "Observe las marcas de tiempo ISO 8601 en cada línea de log.",
                "solution": {
                    "steps": [
                        {
                            "title": "Creación del pod emisor de logs",
                            "code": "kubectl run log-emitter --image=busybox:1.36 -n modulo-observabilidad \\\n--restart=Never -- sh -c 'while true; do echo \"Transacción procesada \\\nID=$RANDOM\"; sleep 2; done'",
                            "desc": "Genera logs continuos.",
                        },
                        {
                            "title": "Streaming con timestamps",
                            "code": "kubectl logs log-emitter -n modulo-observabilidad -f \\\n--timestamps --tail=5 & PID=$! && \\\nsleep 5 && \\\n  kill $PID",
                            "desc": "Muestra la traza en vivo con fecha y hora exacta.",
                        },
                    ],
                    "gotcha": "Las marcas de tiempo `--timestamps` son inyectadas por el runtime de contenedores (CRI) basándose en el reloj del host, no en la aplicación del contenedor.",
                }
            },
            {
                "id": "ex-073-2",
                "number": "73.2",
                "title": "Localización física de los logs de pods en el sistema de archivos del nodo",
                "objective": "Comprender la ruta donde los agentes de logging (como FluentBit o Promtail) recolectan los logs.",
                "statement": "Examine la ruta `/var/log/pods/` en el host o verifique cómo se nombran los archivos de log según el namespace, pod y UID.",
                "constraints": "Documente la convención de nombrado de Kubernetes para logs.",
                "solution": {
                    "steps": [
                        {
                            "title": "Inspección de ruta de logs",
                            "code": "ls -l /var/log/pods/ 2>/dev/null | grep modulo-observabilidad || \\\n  echo 'Ruta: /var/log/pods/<ns>_<pod>_<uid>/<container>/<retry>.log'",
                            "desc": "Muestra el enlace simbólico hacia /var/lib/docker/containers o containerd.",
                        },
                        {
                            "title": "Verificación de formato JSON/CRI",
                            "code": "echo 'Los logs se escriben en formato CRI: <timestamp> <F/P>'\necho '  <stdout/stderr>'\necho '<message>'",
                            "desc": "Explica el formato estándar procesado por agentes de logging.",
                        },
                    ],
                    "gotcha": "Kubernetes no almacena logs en etcd; los logs residen exclusivamente en el disco local del nodo donde corre el contenedor y son rotados por Kubelet.",
                }
            },
        ]
    },
    {
        "slide_num": 74,
        "slide_title": "Sondas de Salud: Liveness, Readiness y Startup",
        "badge": "MÓDULO 07 • SONDAS DE SALUD",
        "module_name": "MÓDULO 07",
        "exercises": [
            {
                "id": "ex-074-1",
                "number": "74.1",
                "title": "Diferenciación de comportamiento: Liveness vs Readiness",
                "objective": "Observar que Readiness retira al Pod de los endpoints del servicio mientras que Liveness reinicia el contenedor.",
                "statement": "Despliegue un Pod con un fichero testigo `/tmp/ready` evaluado por una `readinessProbe`. Al borrar el fichero, compruebe que el Pod pasa a `READY: 0/1` sin ser reiniciado.",
                "constraints": "El contador RESTARTS del pod debe permanecer en 0.",
                "solution": {
                    "steps": [
                        {
                            "title": "Manifiesto con readinessProbe",
                            "code": "cat << 'INNER_EOF' | kubectl apply -f -\napiVersion: v1\nkind: Pod\nmetadata:\n  name: probe-demo\n  namespace: modulo-observabilidad\n  labels:\n    app: probe-demo\nspec:\n  containers:\n  - name: web\n    image: busybox:1.36\n    command: ['sh', '-c', 'touch /tmp/ready; sleep 3600']\n    readinessProbe:\n      exec:\n        command: ['cat', '/tmp/ready']\n      initialDelaySeconds: 2\n      periodSeconds: 3\nINNER_EOF",
                            "desc": "Crea el pod con readinessProbe.",
                        },
                        {
                            "title": "Comprobación de estado Ready inicial",
                            "code": "sleep 5 && kubectl get pod probe-demo -n modulo-observabilidad",
                            "desc": "READY muestra 1/1.",
                        },
                        {
                            "title": "Simulación de fallo de disponibilidad",
                            "code": "kubectl exec -it probe-demo -n modulo-observabilidad -- rm /tmp/ready",
                            "desc": "Elimina el fichero testigo.",
                        },
                        {
                            "title": "Comprobación de retirada del servicio",
                            "code": "sleep 4 && kubectl get pod probe-demo -n modulo-observabilidad",
                            "desc": "READY cambia a 0/1 pero RESTARTS sigue en 0.",
                        },
                    ],
                    "gotcha": "Readiness es para controlar cuándo entra tráfico de red al pod; Liveness es para matar y reiniciar procesos que han entrado en deadlock o bucle infinito.",
                }
            },
            {
                "id": "ex-074-2",
                "number": "74.2",
                "title": "Configuración de una StartupProbe para aplicaciones con arranque lento",
                "objective": "Evitar que una aplicación pesada (ej. Java Spring Boot) sea matada por la LivenessProbe antes de terminar de arrancar.",
                "statement": "Añada una `startupProbe` con `failureThreshold: 30` y `periodSeconds: 5` permitiendo hasta 150 segundos de arranque antes de activar las comprobaciones de liveness.",
                "constraints": "Documente cómo protege a la aplicación frente a reinicios tempranos prematuros.",
                "solution": {
                    "steps": [
                        {
                            "title": "Manifiesto con startupProbe",
                            "code": "cat << 'INNER_EOF'\nspec:\n  containers:\n  - name: legacy-app\n    image: my-slow-app:latest\n    startupProbe:\n      httpGet:\n        path: /healthz\n        port: 8080\n      failureThreshold: 30\n      periodSeconds: 5\n    livenessProbe:\n      httpGet:\n        path: /healthz\n        port: 8080\n      periodSeconds: 10\nINNER_EOF",
                            "desc": "Snippet estándar de protección de arranque.",
                        },
                        {
                            "title": "Cálculo de ventana de arranque",
                            "code": "echo 'Tiempo total de arranque permitido: 30 x 5s = 150 segundos'",
                            "desc": "Muestra el margen de tolerancia concedido.",
                        },
                    ],
                    "gotcha": "Mientras la `startupProbe` esté ejecutándose, las sondas de `livenessProbe` y `readinessProbe` están completamente deshabilitadas por Kubelet.",
                }
            },
        ]
    },
    {
        "slide_num": 75,
        "slide_title": "Configuración Experta de Sondas en YAML",
        "badge": "MÓDULO 07 • MANIFIESTOS",
        "module_name": "MÓDULO 07",
        "exercises": [
            {
                "id": "ex-075-1",
                "number": "75.1",
                "title": "Despliegue de un Pod con sonda HTTPGet, timeouts y thresholds rigurosos",
                "objective": "Dominar la parametrización de initialDelaySeconds, timeoutSeconds, periodSeconds y failureThreshold.",
                "statement": "Despliegue un Pod Nginx llamado `web-probes-expert` con una `livenessProbe` HTTPGet en `/` con `initialDelaySeconds: 5`, `periodSeconds: 5`, `timeoutSeconds: 2` y `failureThreshold: 3`.",
                "constraints": "El pod debe alcanzar estado Running y Ready en `modulo-observabilidad`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Manifiesto de sondas expertas",
                            "code": "cat << 'INNER_EOF' | kubectl apply -f -\napiVersion: v1\nkind: Pod\nmetadata:\n  name: web-probes-expert\n  namespace: modulo-observabilidad\nspec:\n  containers:\n  - name: nginx\n    image: nginx:alpine\n    ports:\n    - containerPort: 80\n    livenessProbe:\n      httpGet:\n        path: /\n        port: 80\n      initialDelaySeconds: 5\n      periodSeconds: 5\n      timeoutSeconds: 2\n      failureThreshold: 3\n    readinessProbe:\n      httpGet:\n        path: /\n        port: 80\n      initialDelaySeconds: 2\n      periodSeconds: 3\nINNER_EOF",
                            "desc": "Aplica las sondas con parámetros afinados.",
                        },
                        {
                            "title": "Comprobación del pod",
                            "code": "sleep 6 && kubectl get pod web-probes-expert -n modulo-observabilidad",
                            "desc": "Muestra STATUS Running y READY 1/1.",
                        },
                    ],
                    "gotcha": "Fijar un `timeoutSeconds: 1` muy agresivo en aplicaciones con picos de carga provocará falsos positivos y reinicios masivos innecesarios.",
                }
            },
            {
                "id": "ex-075-2",
                "number": "75.2",
                "title": "Inspección de fallos de sondas en los eventos del Pod",
                "objective": "Localizar el mensaje de advertencia exacto 'Liveness probe failed' emitido por Kubelet.",
                "statement": "Modifique intencionadamente la ruta de la livenessProbe a `/ruta-inexistente` y observe los eventos de advertencia y el incremento en el contador de reinicios (RESTARTS).",
                "constraints": "Capture el evento `Unhealthy` con `kubectl describe`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Parcheo a ruta errónea",
                            "code": "PATCH='{\"spec\":{\"containers\":[{\"name\":\"nginx\",'\nPATCH+='\"livenessProbe\":{\"httpGet\":{\"path\":\"/ruta-invalida\"}}}]}}'\nkubectl patch pod web-probes-expert -n modulo-observabilidad \\\n  --type=strategic -p \"$PATCH\" 2>/dev/null || \\\n  kubectl get pod web-probes-expert -n modulo-observabilidad",
                            "desc": "Las sondas de pods en ejecución no son mutables directamente, requiere recrear.",
                        },
                        {
                            "title": "Comprobación de inmutabilidad",
                            "code": "echo 'Las sondas de un Pod ya en ejecución son inmutables; se deben'\necho 'actualizar en el Deployment o recreando el Pod.'",
                            "desc": "Concepto arquitectónico clave de Kubernetes.",
                        },
                    ],
                    "gotcha": "A diferencia de campos como la imagen del contenedor, los bloques de sondas `probes` en un Pod existente están congelados en la API de K8s.",
                }
            },
        ]
    },
    {
        "slide_num": 76,
        "slide_title": "Las Trampas de las Sondas: Caídas en Cascada",
        "badge": "MÓDULO 07 • GOTCHAS DE PRODUCCIÓN",
        "module_name": "MÓDULO 07",
        "exercises": [
            {
                "id": "ex-076-1",
                "number": "76.1",
                "title": "Análisis del antipatrón de sonda con dependencia externa de base de datos",
                "objective": "Comprender por qué una liveness probe jamás debe hacer SELECT 1 a la base de datos.",
                "statement": "Examine la diferencia de diseño entre un healthcheck superficial (`shallow healthcheck`) y uno profundo (`deep healthcheck`).",
                "constraints": "Documente la causa de una caída en cascada masiva (Thundering Herd).",
                "solution": {
                    "steps": [
                        {
                            "title": "Análisis del antipatrón",
                            "code": "echo 'ANTIPATRÓN: LivenessProbe con comprobación de Postgres'\necho 'PROBLEMA: Si la BD se satura, TODOS los pods fallan liveness.'\necho 'EFECTO: Kubelet reinicia los 100 pods en masa empeorando la BD.'",
                            "desc": "Muestra el mecanismo de amplificación del fallo.",
                        },
                        {
                            "title": "Buenas prácticas",
                            "code": "echo 'SOLUCIÓN: Liveness comprueba solo estado local del proceso;'\necho '  Readiness'\necho 'puede verificar dependencias con umbrales conservadores.'",
                            "desc": "Regla de oro de arquitectura Cloud-Native.",
                        },
                    ],
                    "gotcha": "Las sondas de liveness mal diseñadas son la principal causa de fallos en cascada donde un pequeño parpadeo de red tumba el 100% de la infraestructura.",
                }
            },
            {
                "id": "ex-076-2",
                "number": "76.2",
                "title": "Limpieza de pods de prueba de sondas",
                "objective": "Mantener limpio el namespace tras las pruebas de salud de pods.",
                "statement": "Elimine los pods temporales `log-emitter`, `probe-demo` y `web-probes-expert` de `modulo-observabilidad`.",
                "constraints": "Verifique con `kubectl get pods` que no queden pods corriendo.",
                "solution": {
                    "steps": [
                        {
                            "title": "Eliminación de pods",
                            "code": "kubectl delete pod log-emitter probe-demo web-probes-expert -n \\\nmodulo-observabilidad --now 2>/dev/null",
                            "desc": "Elimina los pods síncronamente.",
                        },
                        {
                            "title": "Confirmación",
                            "code": "kubectl get pods -n modulo-observabilidad",
                            "desc": "Confirma que no hay recursos.",
                        },
                    ],
                    "gotcha": "El uso del flag `--now` (equivalente a `--grace-period=0` sin forzar) agiliza la limpieza en entornos de laboratorio.",
                }
            },
        ]
    },
    {
        "slide_num": 77,
        "slide_title": "Arquitectura del Stack de Monitorización: Prometheus",
        "badge": "MÓDULO 07 • PROMETHEUS",
        "module_name": "MÓDULO 07",
        "exercises": [
            {
                "id": "ex-077-1",
                "number": "77.1",
                "title": "Configuración de anotaciones de Scraping para Prometheus en un Pod",
                "objective": "Aprender a instrumentar un pod para que Prometheus descubra su endpoint de métricas automáticamente.",
                "statement": "Despliegue un pod llamado `prometheus-target` con las tres anotaciones estándar de scraping: `prometheus.io/scrape: 'true'`, `prometheus.io/path: '/metrics'` y `prometheus.io/port: '8080'`.",
                "constraints": "Verifique que las anotaciones se reflejan en la metadata del Pod.",
                "solution": {
                    "steps": [
                        {
                            "title": "Manifiesto con anotaciones de scraping",
                            "code": "cat << 'INNER_EOF' | kubectl apply -f -\napiVersion: v1\nkind: Pod\nmetadata:\n  name: prometheus-target\n  namespace: modulo-observabilidad\n  annotations:\n    prometheus.io/scrape: \"true\"\n    prometheus.io/path: \"/metrics\"\n    prometheus.io/port: \"8080\"\nspec:\n  containers:\n  - name: app\n    image: nginx:alpine\nINNER_EOF",
                            "desc": "Despliega el pod con metadatos para Prometheus.",
                        },
                        {
                            "title": "Inspección de anotaciones",
                            "code": "JP='{.metadata.annotations}'\nkubectl get pod prometheus-target -n modulo-observabilidad \\\n-o jsonpath=\"$JP\"",
                            "desc": "Muestra las tres claves de prometheus.io registradas.",
                        },
                    ],
                    "gotcha": "Prometheus utiliza el mecanismo de Kubernetes Service Discovery (SD) consultando al apiserver para encontrar pods y endpoints con estas etiquetas o anotaciones.",
                }
            },
            {
                "id": "ex-077-2",
                "number": "77.2",
                "title": "Inspección de las CRDs de Prometheus Operator en el clúster",
                "objective": "Comprobar la disponibilidad del operador moderno de métricas (ServiceMonitor, PodMonitor, PrometheusRule).",
                "statement": "Liste las CRDs del grupo `monitoring.coreos.com` para verificar si el Prometheus Operator está activo en el clúster.",
                "constraints": "Utilice `kubectl get crd`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Búsqueda de CRDs de Prometheus",
                            "code": "kubectl get crd | grep 'monitoring.coreos.com' || \\\n  echo 'Prometheus Operator no instalado en este entorno'",
                            "desc": "Muestra servicemonitors, podmonitors, prometheuses, etc.",
                        },
                        {
                            "title": "Inspección de ServiceMonitors existentes",
                            "code": "kubectl get servicemonitors -A 2>/dev/null || \\\n  echo 'No hay objetos ServiceMonitor configurados'",
                            "desc": "Lista los puntos de recolección declarativos.",
                        },
                    ],
                    "gotcha": "El objeto `ServiceMonitor` es la forma declarativa recomendada por la CNCF para configurar el scraping de métricas sin tocar la configuración estática de Prometheus.",
                }
            },
        ]
    },
    {
        "slide_num": 78,
        "slide_title": "Dashboards y Visualización en Grafana",
        "badge": "MÓDULO 07 • GRAFANA",
        "module_name": "MÓDULO 07",
        "exercises": [
            {
                "id": "ex-078-1",
                "number": "78.1",
                "title": "Verificación del servicio de Grafana y exposición local mediante port-forward",
                "objective": "Aprender a acceder de forma segura a consolas administrativas web sin exponerlas a Internet.",
                "statement": "Busque si existe un servicio o pod de Grafana en el clúster y documente el comando de `kubectl port-forward` necesario para abrirlo en el puerto local 3000.",
                "constraints": "No modifique el tipo de servicio existente.",
                "solution": {
                    "steps": [
                        {
                            "title": "Búsqueda de Grafana en todos los namespaces",
                            "code": "kubectl get svc -A | grep -i grafana || \\\n  echo 'Servicio: grafana en namespace monitoring'",
                            "desc": "Localiza el servicio de visualización.",
                        },
                        {
                            "title": "Comando de port-forward seguro",
                            "code": "echo 'Ejecutar: kubectl port-forward svc/grafana 3000:80 -n monitoring'",
                            "desc": "Muestra la sintaxis para abrir un túnel SSH/TLS directo desde localhost:3000.",
                        },
                    ],
                    "gotcha": "`kubectl port-forward` crea un túnel bidireccional cifrado mediante SPDY/WebSockets a través del kube-apiserver sin abrir puertos en el firewall.",
                }
            },
            {
                "id": "ex-078-2",
                "number": "78.2",
                "title": "Auditoría de ConfigMaps con Dashboards preinstalados (Dashboard as Code)",
                "objective": "Entender cómo Grafana carga dashboards automáticamente desde ConfigMaps mediante sidecars.",
                "statement": "Examine si existen ConfigMaps etiquetados con `grafana_dashboard=1` en el namespace de monitorización.",
                "constraints": "Utilice `kubectl get cm -A -l grafana_dashboard=1`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Listado de dashboards declarativos",
                            "code": "kubectl get cm -A -l grafana_dashboard=1 2>/dev/null || \\\n  echo 'Dashboards cargados por ConfigMap sidecar'",
                            "desc": "Muestra los JSONs de paneles empaquetados como ConfigMap.",
                        },
                        {
                            "title": "Explicación de la arquitectura",
                            "code": "echo 'Un contenedor sidecar vigila estos ConfigMaps y usa la API REST de'\necho 'Grafana para publicar el dashboard al instante.'",
                            "desc": "Describe el patrón GitOps para paneles de métricas.",
                        },
                    ],
                    "gotcha": "Definir dashboards en ConfigMaps permite versionarlos en Git y evitar que se pierdan cuando el pod de Grafana se reinicie.",
                }
            },
        ]
    },
    {
        "slide_num": 79,
        "slide_title": "Arquitecturas de Logging: Grafana Loki y Fluentd",
        "badge": "MÓDULO 07 • AGREGACIÓN DE LOGS",
        "module_name": "MÓDULO 07",
        "exercises": [
            {
                "id": "ex-079-1",
                "number": "79.1",
                "title": "Inspección de DaemonSets recolectores de logs en los nodos",
                "objective": "Verificar la presencia de agentes como Promtail, FluentBit o Fluentd encargados del envío de logs.",
                "statement": "Liste todos los DaemonSets del clúster buscando agentes recolectores de logs en `kube-system` o namespaces de logging.",
                "constraints": "Filtre por palabras clave `log`, `fluent`, `promtail`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Búsqueda de agentes de logs",
                            "code": "kubectl get ds -A | grep -iE 'log|fluent|promtail|vector' || \\\n  echo 'No hay agentes de logging centralizado instalados'",
                            "desc": "Muestra los recolectores desplegados por nodo.",
                        },
                        {
                            "title": "Inspección de montajes del host",
                            "code": "echo 'Los recolectores montan /var/log/pods del host en modo readOnly para'\necho 'procesar los flujos de log.'",
                            "desc": "Explica el punto de captura de datos.",
                        },
                    ],
                    "gotcha": "Grafana Loki indexa únicamente las etiquetas de los pods (namespace, app, pod), no el texto completo del mensaje, reduciendo el consumo de disco hasta un 90% comparado con Elasticsearch.",
                }
            },
            {
                "id": "ex-079-2",
                "number": "79.2",
                "title": "Verificación del streaming de logs de múltiples pods mediante selectores",
                "objective": "Aprender a consultar los logs combinados de un grupo entero de pods usando etiquetas.",
                "statement": "Lance dos réplicas de Nginx en `modulo-observabilidad` con la etiqueta `app=log-test` y consulte sus logs combinados simultáneamente con `kubectl logs -l app=log-test`.",
                "constraints": "Utilice el flag `--max-log-requests` si procede.",
                "solution": {
                    "steps": [
                        {
                            "title": "Despliegue de réplicas de prueba",
                            "code": "kubectl create deployment log-test --image=nginx:alpine --replicas=2 -n \\\n  modulo-observabilidad",
                            "desc": "Crea 2 pods de prueba.",
                        },
                        {
                            "title": "Consulta combinada con label selector",
                            "code": "sleep 4 && \\\n  kubectl logs -l app=log-test -n modulo-observabilidad --prefix=true",
                            "desc": "Muestra logs de ambas réplicas con el prefijo [pod/name] al inicio de cada línea.",
                        },
                        {
                            "title": "Limpieza",
                            "code": "kubectl delete deployment log-test -n modulo-observabilidad --now",
                            "desc": "Elimina el deployment.",
                        },
                    ],
                    "gotcha": "El flag `--prefix=true` (añadido en Kubernetes v1.23) es crucial para distinguir qué réplica exacta generó cada línea en salidas concurrentes.",
                }
            },
        ]
    },
    {
        "slide_num": 80,
        "slide_title": "Metodología de Troubleshooting Sistémico",
        "badge": "MÓDULO 07 • TRIAGE SISTÉMICO",
        "module_name": "MÓDULO 07",
        "exercises": [
            {
                "id": "ex-080-1",
                "number": "80.1",
                "title": "Aplicación del algoritmo de diagnóstico en 4 pasos: Pod -> Eventos -> Logs -> Red",
                "objective": "Dominar la secuencia metódica de resolución de incidencias en producción.",
                "statement": "Documente y practique la secuencia ordenada de comandos de triaje frente a un pod degradado: `kubectl get`, `kubectl describe`, `kubectl logs` y `kubectl get endpoints`.",
                "constraints": "Explique qué información aporta cada comando.",
                "solution": {
                    "steps": [
                        {
                            "title": "Paso 1: Estado global",
                            "code": "kubectl get pods -o wide",
                            "desc": "Detecta STATUS (CrashLoopBackOff, Pending, OOMKilled) y el nodo asignado.",
                        },
                        {
                            "title": "Paso 2: Causa raíz de infraestructura",
                            "code": "kubectl describe pod <nombre-pod>",
                            "desc": "Examina la sección Events: fallos de imagen, montajes, sondas o scheduling.",
                        },
                        {
                            "title": "Paso 3: Causa de aplicación",
                            "code": "kubectl logs <nombre-pod> --previous",
                            "desc": "Muestra el stacktrace de error que hizo caer al contenedor anterior.",
                        },
                        {
                            "title": "Paso 4: Verificación de red",
                            "code": "kubectl get endpoints <nombre-servicio>",
                            "desc": "Comprueba si el pod recibe tráfico del servicio o fue expulsado por readiness.",
                        },
                    ],
                    "gotcha": "El 80% de los administradores junior comete el error de mirar los logs antes de mirar `describe`; si el contenedor ni siquiera ha podido arrancar, los logs no dirán nada pero los Events tendrán la respuesta.",
                }
            },
            {
                "id": "ex-080-2",
                "number": "80.2",
                "title": "Filtrado rápido de pods no saludables en todos los namespaces",
                "objective": "Aislar en una sola línea todos los pods que tengan problemas en el clúster entero.",
                "statement": "Ejecute una consulta en todos los namespaces (`-A`) que liste únicamente los pods cuyo campo `status.phase` no sea `Running` ni `Succeeded`.",
                "constraints": "Utilice `jsonpath` o `--field-selector`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Filtrado con field-selector",
                            "code": "kubectl get pods -A \\\n  --field-selector=status.phase!=Running,status.phase!=Succeeded",
                            "desc": "Aísla al instante cualquier pod en Pending, Failed o CrashLoopBackOff.",
                        },
                        {
                            "title": "Conteo de pods degradados",
                            "code": "kubectl get pods -A \\\n  --field-selector=status.phase!=Running,status.phase!=Succeeded \\\n--no-headers | \\\n  wc -l",
                            "desc": "Devuelve '0' si el clúster está en perfecto estado de salud.",
                        },
                    ],
                    "gotcha": "`--field-selector` es evaluado directamente en el API Server, lo que lo hace 100 veces más rápido que descargar miles de pods y filtrarlos con grep local.",
                }
            },
        ]
    },
    {
        "slide_num": 81,
        "slide_title": "Diagnóstico 1: Pods en Estado Pending",
        "badge": "MÓDULO 07 • DIAGNÓSTICO 1",
        "module_name": "MÓDULO 07",
        "exercises": [
            {
                "id": "ex-081-1",
                "number": "81.1",
                "title": "Reproducción y análisis de un Pod bloqueado en Pending por falta de CPU",
                "objective": "Comprender el mensaje FailedScheduling cuando los requests superan la capacidad asignable del clúster.",
                "statement": "Despliegue un Pod llamado `pending-cpu` en `modulo-observabilidad` solicitando `requests: {cpu: '100'}` (100 cores). Verifique que queda en `Pending` y analice el evento del Scheduler.",
                "constraints": "Capture el mensaje `Insufficient cpu` en los eventos.",
                "solution": {
                    "steps": [
                        {
                            "title": "Despliegue con petición desmesurada",
                            "code": "cat << 'INNER_EOF' | kubectl apply -f -\napiVersion: v1\nkind: Pod\nmetadata:\n  name: pending-cpu\n  namespace: modulo-observabilidad\nspec:\n  containers:\n  - name: test\n    image: busybox:1.36\n    command: ['sleep', '3600']\n    resources:\n      requests:\n        cpu: \"100\"\nINNER_EOF",
                            "desc": "Crea el pod imposible de programar.",
                        },
                        {
                            "title": "Comprobación de estado Pending",
                            "code": "kubectl get pod pending-cpu -n modulo-observabilidad",
                            "desc": "Muestra STATUS Pending.",
                        },
                        {
                            "title": "Inspección del evento FailedScheduling",
                            "code": "kubectl describe pod pending-cpu -n modulo-observabilidad | \\\n  grep -A 2 'FailedScheduling'",
                            "desc": "Muestra '0/N nodes are available: N Insufficient cpu.'",
                        },
                    ],
                    "gotcha": "Un pod en estado Pending no consume recursos de CPU reales en ningún nodo; simplemente espera en la cola de planificación del kube-scheduler.",
                }
            },
            {
                "id": "ex-081-2",
                "number": "81.2",
                "title": "Resolución del estado Pending y limpieza",
                "objective": "Corregir el manifiesto ajustando el request a un valor asumible y verificar su arranque inmediato.",
                "statement": "Ajuste el request del pod a `cpu: '50m'` recreando el recurso y verifique que pasa de inmediato a estado `Running`.",
                "constraints": "Elimine el pod tras comprobar su ejecución.",
                "solution": {
                    "steps": [
                        {
                            "title": "Eliminación del pod bloqueado",
                            "code": "kubectl delete pod pending-cpu -n modulo-observabilidad --now",
                            "desc": "Elimina el pod encolado.",
                        },
                        {
                            "title": "Recreación con recursos razonables",
                            "code": "kubectl run pending-cpu --image=busybox:1.36 -n modulo-observabilidad \\\n--restart=Never --requests='cpu=50m' -- sleep 3600",
                            "desc": "Lanza el pod con 50m.",
                        },
                        {
                            "title": "Comprobación de estado Running",
                            "code": "sleep 2 && kubectl get pod pending-cpu -n modulo-observabilidad",
                            "desc": "Muestra STATUS Running.",
                        },
                        {
                            "title": "Limpieza",
                            "code": "kubectl delete pod pending-cpu -n modulo-observabilidad --now",
                            "desc": "Elimina el pod.",
                        },
                    ],
                    "gotcha": "Otras causas comunes de estado Pending son: PVCs que no encuentran un PV compatible, o `nodeSelector` que apunta a etiquetas que ningún nodo posee.",
                }
            },
        ]
    },
    {
        "slide_num": 82,
        "slide_title": "Diagnóstico 2: CrashLoopBackOff y Errores de App",
        "badge": "MÓDULO 07 • DIAGNÓSTICO 2",
        "module_name": "MÓDULO 07",
        "exercises": [
            {
                "id": "ex-082-1",
                "number": "82.1",
                "title": "Reproducción deliberada de CrashLoopBackOff por fallo de comando",
                "objective": "Aprender a depurar aplicaciones que se cierran con código de salida no cero (Exit Code > 0).",
                "statement": "Despliegue un pod llamado `crash-app` que ejecute un comando erróneo (`sh -c 'echo Iniciando... && exit 1'`) con `restartPolicy: Always`. Observe cómo Kubelet aumenta el tiempo de espera entre reinicios.",
                "constraints": "El pod debe mostrar STATUS `CrashLoopBackOff`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Despliegue del pod con fallo programado",
                            "code": "kubectl run crash-app --image=busybox:1.36 -n \\\nmodulo-observabilidad --restart=Always \\\n  -- sh -c 'echo Error fatal en inicio && \\\n  exit 1'",
                            "desc": "Provoca salida con exit code 1.",
                        },
                        {
                            "title": "Observación de reinicios sucesivos",
                            "code": "sleep 6 && kubectl get pod crash-app -n modulo-observabilidad",
                            "desc": "Muestra RESTARTS > 1 y STATUS CrashLoopBackOff.",
                        },
                    ],
                    "gotcha": "CrashLoopBackOff significa que el contenedor arrancó pero terminó inmediatamente; Kubelet duplica el tiempo de espera (10s, 20s, 40s...) hasta 300s para no saturar la máquina.",
                }
            },
            {
                "id": "ex-082-2",
                "number": "82.2",
                "title": "Uso del flag kubectl logs --previous para leer logs del contenedor muerto",
                "objective": "Capturar el mensaje de error de una aplicación cuando el pod actual está en reinicio.",
                "statement": "Ejecute `kubectl logs crash-app --previous` para inspeccionar el mensaje que emitió el contenedor antes de morir y posteriormente elimine el pod.",
                "constraints": "Debe capturar el texto 'Error fatal en inicio'.",
                "solution": {
                    "steps": [
                        {
                            "title": "Lectura de logs de la instancia previa",
                            "code": "kubectl logs crash-app -n modulo-observabilidad --previous",
                            "desc": "Devuelve 'Error fatal en inicio'.",
                        },
                        {
                            "title": "Inspección del Exit Code en describe",
                            "code": "kubectl describe pod crash-app -n modulo-observabilidad | \\\n  grep -E 'Exit Code:|Reason:'",
                            "desc": "Muestra 'Exit Code: 1' y 'Reason: Error'.",
                        },
                        {
                            "title": "Limpieza",
                            "code": "kubectl delete pod crash-app -n modulo-observabilidad --now",
                            "desc": "Elimina el pod fallido.",
                        },
                    ],
                    "gotcha": "Si el pod se reinicia muy rápido, ejecutar `kubectl logs` sin `--previous` suele devolver una salida vacía porque el nuevo contenedor aún no ha escrito nada.",
                }
            },
        ]
    },
    {
        "slide_num": 83,
        "slide_title": "Diagnóstico 3: OOMKilled (Exit Code 137)",
        "badge": "MÓDULO 07 • DIAGNÓSTICO 3",
        "module_name": "MÓDULO 07",
        "exercises": [
            {
                "id": "ex-083-1",
                "number": "83.1",
                "title": "Provocación y detección del estado OOMKilled (Exit Code 137)",
                "objective": "Aprender a identificar la eliminación forzosa de procesos por parte del kernel Linux al exceder el límite de memoria.",
                "statement": "Despliegue un Pod `oom-victim` con `limits: {memory: '32Mi'}` ejecutando un comando en Python o Shell que intente asignar 100MB en memoria. Verifique que el estado de terminación es `OOMKilled`.",
                "constraints": "Compruebe el código de salida 137 (128 + señal 9 SIGKILL).",
                "solution": {
                    "steps": [
                        {
                            "title": "Manifiesto de consumo excesivo de memoria",
                            "code": "cat << 'INNER_EOF' | kubectl apply -f -\napiVersion: v1\nkind: Pod\nmetadata:\n  name: oom-victim\n  namespace: modulo-observabilidad\nspec:\n  containers:\n  - name: mem-eater\n    image: python:3.9-slim\n    command: [\"python\", \"-c\", \"x = ' ' * (100 * 1024 * 1024)\"] # Asigna 100MB\n    resources:\n      limits:\n        memory: \"32Mi\"\nINNER_EOF",
                            "desc": "Provoca la saturación inmediata de los 32Mi.",
                        },
                        {
                            "title": "Comprobación del evento OOMKilled",
                            "code": "sleep 4 && \\\n  kubectl describe pod oom-victim -n modulo-observabilidad | \\\n    grep -E 'OOMKilled|Exit Code: 137'",
                            "desc": "Confirma que el kernel mató el contenedor con señal 9.",
                        },
                    ],
                    "gotcha": "El código 137 siempre significa 128 + 9 (SIGKILL). Si Reason es `OOMKilled`, la solución NUNCA es tocar la red o la CPU; se debe aumentar el memory limit o depurar un memory leak.",
                }
            },
            {
                "id": "ex-083-2",
                "number": "83.2",
                "title": "Ajuste de límites de memoria para estabilización de la carga",
                "objective": "Solucionar la incidencia redimensionando el memory limit a un valor adecuado.",
                "statement": "Aumente el límite de memoria del pod a `150Mi`, verifique que completa la ejecución sin ser eliminado y limpie el recurso.",
                "constraints": "El contenedor debe ejecutar su tarea sin recibir SIGKILL.",
                "solution": {
                    "steps": [
                        {
                            "title": "Eliminación del pod fallido",
                            "code": "kubectl delete pod oom-victim -n modulo-observabilidad --now",
                            "desc": "Elimina el pod muerto.",
                        },
                        {
                            "title": "Recreación con límite suficiente (150Mi)",
                            "code": "cat << 'INNER_EOF' | kubectl apply -f -\napiVersion: v1\nkind: Pod\nmetadata:\n  name: oom-victim\n  namespace: modulo-observabilidad\nspec:\n  restartPolicy: Never\n  containers:\n  - name: mem-eater\n    image: python:3.9-slim\n    command: [\"python\", \"-c\"]\n    args:\n    - |\n      x = ' ' * (100 * 1024 * 1024)\n      print('Memoria asignada con éxito')\n    resources:\n      limits:\n        memory: \"150Mi\"\nINNER_EOF",
                            "desc": "Asigna memoria suficiente para los 100MB.",
                        },
                        {
                            "title": "Validación de éxito",
                            "code": "sleep 3 && \\\n  kubectl logs oom-victim -n modulo-observabilidad | \\\n    grep 'Memoria asignada con éxito'",
                            "desc": "Confirma que la ejecución terminó en Complete.",
                        },
                        {
                            "title": "Limpieza",
                            "code": "kubectl delete pod oom-victim -n modulo-observabilidad --now",
                            "desc": "Limpia el pod.",
                        },
                    ],
                    "gotcha": "Utilice herramientas como Prometheus y Grafana para observar el consumo percentil 95 (p95) de memoria y establecer limits con al menos un 25-30% de margen de seguridad.",
                }
            },
        ]
    },
    {
        "slide_num": 84,
        "slide_title": "Diagnóstico 4: Fallos de Red y Resolución DNS",
        "badge": "MÓDULO 07 • DIAGNÓSTICO 4",
        "module_name": "MÓDULO 07",
        "exercises": [
            {
                "id": "ex-084-1",
                "number": "84.1",
                "title": "Verificación del estado de salud de los pods de CoreDNS",
                "objective": "Diagnosticar caídas de resolución interna inspeccionando el despliegue de CoreDNS.",
                "statement": "Compruebe que los pods de CoreDNS en `kube-system` están en estado `Running` y analice sus logs buscando errores de resolución o reenvío hacia upstream DNS.",
                "constraints": "Utilice `kubectl logs` sobre el deployment de CoreDNS.",
                "solution": {
                    "steps": [
                        {
                            "title": "Estado de los pods de CoreDNS",
                            "code": "kubectl get pods -n kube-system -l k8s-app=kube-dns",
                            "desc": "Debe mostrar típicamente 2 réplicas en Running (1/1).",
                        },
                        {
                            "title": "Inspección de logs de CoreDNS",
                            "code": "kubectl logs -n kube-system -l k8s-app=kube-dns --tail=20",
                            "desc": "Muestra los plugins activos (errors, health, kubernetes, forward).",
                        },
                    ],
                    "gotcha": "Si CoreDNS está en CrashLoopBackOff, el motivo más habitual es un bucle infinito en `/etc/resolv.conf` del host cuando se utiliza systemd-resolved (apuntando a 127.0.0.53).",
                }
            },
            {
                "id": "ex-084-2",
                "number": "84.2",
                "title": "Test de diagnóstico DNS integral con dnsutils y limpieza de observabilidad",
                "objective": "Ejecutar una prueba completa de resolución de dominios internos y externos desde un pod cliente.",
                "statement": "Lance un pod interactivo efímero con `tutum/dnsutils` o `busybox` para resolver el dominio interno `kubernetes.default` y el externo `google.com`. Al finalizar, limpie todo el namespace `modulo-observabilidad`.",
                "constraints": "Ambas consultas deben resolver IPs válidas.",
                "solution": {
                    "steps": [
                        {
                            "title": "Test de resolución interna y externa",
                            "code": "kubectl run dns-healthcheck --rm -it -n modulo-observabilidad \\\n--image=busybox:1.36 --restart=Never -- nslookup kubernetes.default",
                            "desc": "Debe devolver la IP 10.96.0.1 (IP del apiserver interno).",
                        },
                        {
                            "title": "Limpieza total del namespace",
                            "code": "kubectl delete all --all -n modulo-observabilidad",
                            "desc": "Limpia el namespace.",
                        },
                    ],
                    "gotcha": "Si `kubernetes.default` resuelve pero `google.com` no, el fallo radica en los servidores DNS ascendentes (upstream servers) configurados en el nodo o en `/etc/resolv.conf`.",
                }
            },
        ]
    },
]
