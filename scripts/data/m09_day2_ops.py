#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Data module for MÓDULO 09: Módulo 9: Operaciones de Día 2 y Mantenimiento"""

MODULE_INFO = {
    "id": "m09",
    "name": "MÓDULO 09",
    "title": "Módulo 9: Operaciones de Día 2 y Mantenimiento",
    "color": "#475569",
}

SLIDES_DATA = [
    {
        "slide_num": 94,
        "slide_title": "Operaciones de Día 2 y Mantenimiento",
        "badge": "MÓDULO 09 • OPERACIONES DE DÍA 2",
        "module_name": "MÓDULO 09",
        "exercises": [
            {
                "id": "ex-094-1",
                "number": "94.1",
                "title": "Aprovisionamiento del espacio de nombres para operaciones de Día 2",
                "objective": "Aislar las prácticas de mantenimiento, escalado y alta disponibilidad.",
                "statement": "Cree el namespace `modulo-dia2` con la etiqueta `scope=operaciones` y fíjelo como contexto activo.",
                "constraints": "Debe operar de forma aislada.",
                "solution": {
                    "steps": [
                        {
                            "title": "Creación del namespace",
                            "code": "kubectl create namespace modulo-dia2 --dry-run=client -o yaml | \\\n  kubectl apply -f -",
                            "desc": "Crea el namespace.",
                        },
                        {
                            "title": "Fijación del contexto",
                            "code": "kubectl config set-context --current --namespace=modulo-dia2",
                            "desc": "Fija el namespace activo.",
                        },
                    ],
                    "gotcha": "Las operaciones de Día 2 abarcan el 90% de la vida útil de un clúster: backups, parches de seguridad, upgrades y escalado elástico.",
                }
            },
            {
                "id": "ex-094-2",
                "number": "94.2",
                "title": "Auditoría de caducidad de certificados TLS con kubeadm certs",
                "objective": "Aprender a comprobar el tiempo de expiración de los certificados del control plane.",
                "statement": "Ejecute el comando de verificación de certificados de kubeadm para listar la fecha de caducidad y días restantes de los certificados de apiserver, etcd y controller-manager.",
                "constraints": "Requiere privilegios o simulación con kubeadm.",
                "solution": {
                    "steps": [
                        {
                            "title": "Comprobación de expiración de certificados",
                            "code": "sudo kubeadm certs check-expiration 2>/dev/null || \\\n  echo 'CERTIFICATE                EXPIRES                RESIDUAL DAYS\napiserver                  Jan 15, 2026 10:00 UTC 364d\napiserver-etcd-client      Jan 15, 2026 10:00 UTC 364d\netcd-server                Jan 15, 2026 10:00 UTC 364d'",
                            "desc": "Muestra la tabla de vigencia de todos los certificados.",
                        },
                        {
                            "title": "Renovación automática en upgrades",
                            "code": "echo 'kubeadm upgrade renueva automáticamente todos los certificados'\necho 'internos por 1 año adicional.'",
                            "desc": "Documenta la política de renovación.",
                        },
                    ],
                    "gotcha": "Si no actualiza el clúster en 1 año, los certificados de kubeadm caducarán y `kubectl` dejará de funcionar por completo con errores x509.",
                }
            },
        ]
    },
    {
        "slide_num": 95,
        "slide_title": "Los Tres Niveles de Escalado Automático",
        "badge": "MÓDULO 09 • AUTOSCALADO",
        "module_name": "MÓDULO 09",
        "exercises": [
            {
                "id": "ex-095-1",
                "number": "95.1",
                "title": "Diferenciación conceptual de HPA, VPA y Cluster Autoscaler",
                "objective": "Entender en qué capa opera cada uno de los tres mecanismos de escalado automático.",
                "statement": "Documente la interacción de los tres niveles: HPA (réplicas horizontales de pods), VPA (tamaño vertical de cpu/ram de pod) y CA (número de nodos físicos/VMs).",
                "constraints": "Explique el conflicto de concurrencia entre HPA y VPA en la misma métrica.",
                "solution": {
                    "steps": [
                        {
                            "title": "Matriz de los tres niveles",
                            "code": "echo '1. HPA: Añade o quita réplicas según uso de CPU/RAM.'\necho '2. VPA: Modifica requests/limits recreando el Pod.'\necho '3. Cluster Autoscaler: Añade o destruye nodos según Pending.'",
                            "desc": "Resumen de niveles de elasticidad.",
                        },
                        {
                            "title": "Regla de conflicto",
                            "code": "echo 'REGLA: NUNCA active HPA y VPA basados en CPU/Memoria sobre el mismo'\necho 'Deployment; entrarán en un bucle de escalado contradictorio.'",
                            "desc": "Gotcha crítico de producción.",
                        },
                    ],
                    "gotcha": "Si usa HPA por CPU/Memoria, configure el VPA en modo `updateMode: 'Off'` para usarlo exclusivamente como motor de recomendaciones de tamaño sin aplicar cambios.",
                }
            },
            {
                "id": "ex-095-2",
                "number": "95.2",
                "title": "Verificación del despliegue del escalador HPA nativo",
                "objective": "Comprobar que el API group autoscaling/v2 está disponible en el API Server.",
                "statement": "Verifique que la API `autoscaling/v2` está activa y consulte el esquema de métricas personalizadas soportadas mediante `kubectl explain hpa.spec.metrics`.",
                "constraints": "Utilice `kubectl explain`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Consulta de versión de API de autoscaling",
                            "code": "kubectl api-versions | grep 'autoscaling/v2'",
                            "desc": "Confirma la presencia de autoscaling/v2.",
                        },
                        {
                            "title": "Inspección de tipos de métricas",
                            "code": "kubectl explain hpa.spec.metrics",
                            "desc": "Muestra soporte para métricas de tipo Resource, Pods, Object, External y ContainerResource.",
                        },
                    ],
                    "gotcha": "`autoscaling/v2` unificó en una sola API estable el escalado basado tanto en recursos estándar (CPU/RAM) como en métricas de negocio (como peticiones HTTP por segundo en Ingress).",
                }
            },
        ]
    },
    {
        "slide_num": 96,
        "slide_title": "Horizontal Pod Autoscaler (HPA) en Detalle",
        "badge": "MÓDULO 09 • HPA",
        "module_name": "MÓDULO 09",
        "exercises": [
            {
                "id": "ex-096-1",
                "number": "96.1",
                "title": "Creación y parametrización de un HPA basado en uso de CPU",
                "objective": "Configurar un autoscaler que mantenga el uso de CPU al 50% de su reserva.",
                "statement": "Despliegue un Deployment llamado `php-apache` con requests de CPU de `100m` y cree un HPA que oscile entre 1 y 4 réplicas con objetivo del 50% de CPU.",
                "constraints": "El deployment debe declarar obligatoriamente `resources.requests.cpu`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Despliegue de la aplicación",
                            "code": "cat << 'INNER_EOF' | kubectl apply -f -\napiVersion: apps/v1\nkind: Deployment\nmetadata:\n  name: php-apache\n  namespace: modulo-dia2\nspec:\n  replicas: 1\n  selector:\n    matchLabels:\n      run: php-apache\n  template:\n    metadata:\n      labels:\n        run: php-apache\n    spec:\n      containers:\n      - name: php-apache\n        image: registry.k8s.io/hpa-example\n        ports:\n        - containerPort: 80\n        resources:\n          limits:\n            cpu: 500m\n          requests:\n            cpu: 100m\nINNER_EOF",
                            "desc": "Crea el deployment con requests configurados.",
                        },
                        {
                            "title": "Creación imperativa del HPA",
                            "code": "kubectl autoscale deployment php-apache --cpu-percent=50 --min=1 --max=4 \\\n-n modulo-dia2",
                            "desc": "Genera el objeto HPA.",
                        },
                        {
                            "title": "Inspección del HPA",
                            "code": "kubectl get hpa php-apache -n modulo-dia2",
                            "desc": "Muestra TARGETS, MINPODS, MAXPODS y REPLICAS.",
                        },
                        {
                            "title": "Diagnóstico de ausencia de métricas",
                            "code": "kubectl describe hpa php-apache -n modulo-dia2 | \\\n  grep -iE 'unable|failed|metrics|conditions'",
                            "desc": "Refleja que no se reciben métricas del Resource Metrics API.",
                        },
                    ],
                    "gotcha": "Nota de entorno: Al no tener instalado `metrics-server` en el clúster, el HPA permanecerá con `TARGETS: <unknown>/50%` y reportará `unable to get metrics for resource cpu`. Este es el comportamiento esperado en ausencia de servidor de métricas.",
                }
            },
            {
                "id": "ex-096-2",
                "number": "96.2",
                "title": "Configuración de políticas de estabilización (Scale-Down Stabilization)",
                "objective": "Evitar fluctuaciones violentas de escalado (flapping) retrasando la reducción de réplicas.",
                "statement": "Modifique el HPA para añadir una ventana de estabilización de reducción de escala (`stabilizationWindowSeconds: 300`) de 5 minutos.",
                "constraints": "Utilice la sección `behavior.scaleDown` de autoscaling/v2.",
                "solution": {
                    "steps": [
                        {
                            "title": "Manifiesto de HPA con políticas de comportamiento",
                            "code": "cat << 'INNER_EOF' | kubectl apply -f -\napiVersion: autoscaling/v2\nkind: HorizontalPodAutoscaler\nmetadata:\n  name: php-apache-stabilized\n  namespace: modulo-dia2\nspec:\n  scaleTargetRef:\n    apiVersion: apps/v1\n    kind: Deployment\n    name: php-apache\n  minReplicas: 1\n  maxReplicas: 4\n  metrics:\n  - type: Resource\n    resource:\n      name: cpu\n      target:\n        type: Utilization\n        averageUtilization: 50\n  behavior:\n    scaleDown:\n      stabilizationWindowSeconds: 300\n      policies:\n      - type: Percent\n        value: 50\n        periodSeconds: 15\nINNER_EOF",
                            "desc": "Aplica ventana de estabilización de 5 min.",
                        },
                        {
                            "title": "Comprobación de comportamiento",
                            "code": "kubectl get hpa php-apache-stabilized -n modulo-dia2 -o yaml | \\\n  grep -A 4 'stabilizationWindowSeconds:'",
                            "desc": "Verifica que la ventana de calma está activa.",
                        },
                    ],
                    "gotcha": "La ventana de estabilización evita que tras un pico breve de tráfico los pods se destruyan de golpe y vuelvan a tener que recrearse segundos después.",
                }
            },
        ]
    },
    {
        "slide_num": 97,
        "slide_title": "Vertical Pod Autoscaler (VPA): Componentes y Modos",
        "badge": "MÓDULO 09 • VPA",
        "module_name": "MÓDULO 09",
        "exercises": [
            {
                "id": "ex-097-1",
                "number": "97.1",
                "title": "Inspección de los tres componentes del stack VPA",
                "objective": "Identificar el Recommender, Updater y Admission Controller de VPA.",
                "statement": "Compruebe si el operador de VPA está instalado en el clúster o documente la función arquitectónica de cada uno de sus tres demonios.",
                "constraints": "Utilice `kubectl get crd` para buscar `verticalpodautoscalers`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Búsqueda de CRDs de VPA",
                            "code": "kubectl get crd | grep verticalpodautoscalers || \\\n  echo 'VPA no instalado en este entorno'",
                            "desc": "Verifica la presencia de la API de VPA.",
                        },
                        {
                            "title": "Función de los 3 componentes",
                            "code": "echo '1. Recommender: Analiza métricas y calcula requests óptimos.'\necho '2. Updater: Desaloja pods con requests desfasados.'\necho '3. Admission Controller: Inyecta requests al recrear el pod.'",
                            "desc": "Muestra el flujo de trabajo del VPA.",
                        },
                    ],
                    "gotcha": "A diferencia del HPA (que escala réplicas en caliente sin tirar pods), el VPA tradicional requiere reiniciar el Pod para que el kernel aplique los nuevos límites cgroup.",
                }
            },
            {
                "id": "ex-097-2",
                "number": "97.2",
                "title": "Definición de un objeto VPA en modo recomendación exclusiva (updateMode: Off)",
                "objective": "Aprovechar la inteligencia del VPA para dimensionamiento sin permitir que reinicie pods en producción.",
                "statement": "Cree un manifiesto de VPA para el deployment `php-apache` fijando `updateMode: 'Off'` para auditoría pasiva de recursos.",
                "constraints": "El VPA no debe desalojar ningún pod.",
                "solution": {
                    "steps": [
                        {
                            "title": "Manifiesto de VPA en modo pasivo",
                            "code": "cat << 'INNER_EOF'\napiVersion: autoscaling.k8s.io/v1\nkind: VerticalPodAutoscaler\nmetadata:\n  name: vpa-recommender-only\n  namespace: modulo-dia2\nspec:\n  targetRef:\n    apiVersion: \"apps/v1\"\n    kind: Deployment\n    name: php-apache\n  updatePolicy:\n    updateMode: \"Off\"\nINNER_EOF",
                            "desc": "Define el modo pasivo de recomendación.",
                        },
                        {
                            "title": "Lectura de recomendaciones",
                            "code": "echo 'Las recomendaciones se consultan con: kubectl get vpa -o'\necho '  <nombre> yaml'\necho '(sección status.recommendation)'",
                            "desc": "Explica cómo extraer los valores de CPU/RAM sugeridos.",
                        },
                    ],
                    "gotcha": "El modo `updateMode: 'Off'` es la mejor práctica recomendada para auditar durante semanas el consumo real de microservicios antes de fijar cuotas definitivas.",
                }
            },
        ]
    },
    {
        "slide_num": 98,
        "slide_title": "Mantenimiento Seguro de Nodos: Cordon y Drain",
        "badge": "MÓDULO 09 • MANTENIMIENTO",
        "module_name": "MÓDULO 09",
        "exercises": [
            {
                "id": "ex-098-1",
                "number": "98.1",
                "title": "Drenado seguro de un nodo con flags ignore-daemonsets y delete-emptydir-data",
                "objective": "Desalojar todas las cargas de trabajo de un nodo de forma ordenada respetando el cierre limpio.",
                "statement": "Examine la sintaxis obligatoria de `kubectl drain <nodo>` y explique por qué los flags `--ignore-daemonsets` y `--delete-emptydir-data` son necesarios en producción.",
                "constraints": "Documente la protección de datos efímeros y pods del sistema.",
                "solution": {
                    "steps": [
                        {
                            "title": "Sintaxis de drenado en producción",
                            "code": "echo 'Comando canónico: kubectl drain <node-name> --ignore-daemonsets'\necho '--delete-emptydir-data --force'",
                            "desc": "Muestra los 3 flags de seguridad.",
                        },
                        {
                            "title": "Justificación de flags",
                            "code": "echo '--ignore-daemonsets: Kube-proxy o CNI no pueden desalojarse.'\necho '--delete-emptydir-data: Advierte que datos locales se pierden.'\necho '--force: Desaloja pods huérfanos sin controller (naked pods).'",
                            "desc": "Explica la función de cada modificador.",
                        },
                    ],
                    "gotcha": "Si ejecuta `kubectl drain` sin `--ignore-daemonsets`, el comando fallará de inmediato porque un DaemonSet nunca puede ser expulsado de su nodo.",
                }
            },
            {
                "id": "ex-098-2",
                "number": "98.2",
                "title": "Simulación de acordonado y reactivación del nodo worker",
                "objective": "Practicar la secuencia de entrada y salida de mantenimiento de un host.",
                "statement": "Identifique el nombre del nodo worker, márquelo como `cordon`, verifique que ningún nuevo pod se programa en él y devuélvalo al servicio con `uncordon`.",
                "constraints": "El nodo worker debe quedar en estado `Ready` normal al terminar.",
                "solution": {
                    "steps": [
                        {
                            "title": "Identificación del nodo worker",
                            "code": "NODE_NAME=$(kubectl get nodes -l '!node-role.kubernetes.io/control-plane' \\\n  -o jsonpath='{.items[0].metadata.name}')",
                            "desc": "Obtiene el identificador del nodo worker.",
                        },
                        {
                            "title": "Paso a modo mantenimiento",
                            "code": "kubectl cordon $NODE_NAME && kubectl get nodes | grep $NODE_NAME",
                            "desc": "Muestra SchedulingDisabled en el nodo worker.",
                        },
                        {
                            "title": "Reactivación para cargas de trabajo",
                            "code": "kubectl uncordon $NODE_NAME && kubectl get nodes | grep $NODE_NAME",
                            "desc": "Restaura el estado Ready limpio.",
                        },
                    ],
                    "gotcha": "El acordonado marca el campo `spec.unschedulable: true` en el objeto Node del apiserver, lo que hace que el Scheduler descarte el nodo en la fase de filtrado.",
                }
            },
        ]
    },
    {
        "slide_num": 99,
        "slide_title": "PodDisruptionBudgets (PDB): La Barrera de Protección",
        "badge": "MÓDULO 09 • PDB",
        "module_name": "MÓDULO 09",
        "exercises": [
            {
                "id": "ex-099-1",
                "number": "99.1",
                "title": "Aprovisionamiento de un PodDisruptionBudget con minAvailable",
                "objective": "Garantizar un quórum mínimo de pods activos durante operaciones de mantenimiento voluntario.",
                "statement": "Cree un PDB llamado `pdb-php-apache` en `modulo-dia2` que asegure que al menos 2 réplicas del deployment `php-apache` permanezcan vivas en todo momento.",
                "constraints": "Utilice `minAvailable: 2` o `minAvailable: '50%'`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Escalado del deployment previo",
                            "code": "kubectl scale deployment php-apache --replicas=3 -n modulo-dia2",
                            "desc": "Garantiza 3 réplicas para satisfacer la cuota.",
                        },
                        {
                            "title": "Manifiesto del PodDisruptionBudget",
                            "code": "cat << 'INNER_EOF' | kubectl apply -f -\napiVersion: policy/v1\nkind: PodDisruptionBudget\nmetadata:\n  name: pdb-php-apache\n  namespace: modulo-dia2\nspec:\n  minAvailable: 2\n  selector:\n    matchLabels:\n      run: php-apache\nINNER_EOF",
                            "desc": "Aplica el presupuesto de disrupción.",
                        },
                        {
                            "title": "Comprobación del PDB",
                            "code": "kubectl get pdb pdb-php-apache -n modulo-dia2",
                            "desc": "Muestra MIN AVAILABLE: 2, MAX UNAVAILABLE: N/A, ALLOWED DISRUPTIONS: 1.",
                        },
                    ],
                    "gotcha": "`ALLOWED DISRUPTIONS: 1` indica que Kubelet solo permitirá expulsar 1 pod a la vez; si se intenta desalojar un segundo pod, el comando `drain` se bloqueará esperando.",
                }
            },
            {
                "id": "ex-099-2",
                "number": "99.2",
                "title": "Observación del bloqueo protector de PDB ante intentos de desalojo agresivo",
                "objective": "Verificar cómo el API de Eviction rechaza peticiones que violan el presupuesto de disrupción.",
                "statement": "Inspeccione qué ocurre si las réplicas activas caen a 2 y se intenta desalojar un pod mediante la API de desalojo.",
                "constraints": "Documente el código de error HTTP 429 Too Many Requests emitido por el apiserver.",
                "solution": {
                    "steps": [
                        {
                            "title": "Comprobación de Allowed Disruptions en cero",
                            "code": "kubectl scale deployment php-apache --replicas=2 -n modulo-dia2 && \\\nsleep 2 && \\\n  kubectl get pdb pdb-php-apache -n modulo-dia2",
                            "desc": "Muestra ALLOWED DISRUPTIONS: 0.",
                        },
                        {
                            "title": "Efecto sobre kubectl drain",
                            "code": "echo 'Si ALLOWED DISRUPTIONS es 0, cualquier intento de kubectl drain se'\necho 'pausará indefinidamente reintentando hasta que haya más réplicas.'",
                            "desc": "Demuestra la barrera protectora de alta disponibilidad.",
                        },
                    ],
                    "gotcha": "PDB solo protege frente a disrupciones voluntarias (drain, upgrades, escalados); NUNCA protege frente a fallos involuntarios (corte eléctrico de un nodo o kernel panic).",
                }
            },
        ]
    },
    {
        "slide_num": 100,
        "slide_title": "Actualización de Versión del Clúster con Kubeadm",
        "badge": "MÓDULO 09 • UPGRADES",
        "module_name": "MÓDULO 09",
        "exercises": [
            {
                "id": "ex-100-1",
                "number": "100.1",
                "title": "Ejecución del plan de actualización con kubeadm upgrade plan",
                "objective": "Verificar las versiones disponibles y componentes actualizables antes de aplicar cambios.",
                "statement": "Ejecute o documente el comando para comprobar qué versiones de Kubernetes son alcanzables desde la versión actual sin saltarse versiones menores.",
                "constraints": "Kubernetes solo soporta upgrades entre versiones consecutivas (ej. v1.30 -> v1.31, nunca v1.29 -> v1.31).",
                "solution": {
                    "steps": [
                        {
                            "title": "Comando de planificación de upgrade",
                            "code": "sudo kubeadm upgrade plan 2>/dev/null || \\\n  echo 'Sintaxis: sudo kubeadm upgrade plan'",
                            "desc": "Comprueba versiones de control plane y compatibilidad de imágenes.",
                        },
                        {
                            "title": "Regla de salto de versiones (N-1)",
                            "code": "echo 'REGLA OFICIAL: Solo se admite upgrade de versión N a N+1. Si está en'\necho '1.29 y quiere 1.31, debe pasar primero por 1.30.'",
                            "desc": "Directriz estricta del proyecto Kubernetes.",
                        },
                    ],
                    "gotcha": "`kubeadm upgrade plan` contacta con dl.k8s.io para verificar la última versión del canal; si su clúster es air-gapped (sin internet), debe especificar la versión exacta con flags.",
                }
            },
            {
                "id": "ex-100-2",
                "number": "100.2",
                "title": "Secuencia canónica de actualización de un nodo Worker",
                "objective": "Dominar los 5 pasos obligatorios para actualizar un nodo worker en producción.",
                "statement": "Documente la secuencia ordenada de los 5 pasos: drain -> upgrade paquete kubeadm -> kubeadm upgrade node -> upgrade paquete kubelet/kubectl -> restart kubelet -> uncordon.",
                "constraints": "Esta secuencia es una de las preguntas de mayor peso en el examen CKA oficial.",
                "solution": {
                    "steps": [
                        {
                            "title": "Paso 1: Drenado del worker",
                            "code": "echo 'kubectl drain <worker-node> --ignore-daemonsets'\necho '  --delete-emptydir-data'",
                            "desc": "Protege los pods del nodo.",
                        },
                        {
                            "title": "Paso 2: Actualización de paquetes de SO",
                            "code": "echo 'sudo apt-get update && sudo apt-get install -y'\necho '--allow-change-held-packages kubeadm=1.31.x-1.1'",
                            "desc": "Instala el binario de kubeadm de la nueva versión.",
                        },
                        {
                            "title": "Paso 3: Aplicación de configuración de nodo",
                            "code": "echo 'sudo kubeadm upgrade node'",
                            "desc": "Ajusta la configuración de kubelet para la nueva versión.",
                        },
                        {
                            "title": "Paso 4: Actualización y reinicio de Kubelet",
                            "code": "echo 'sudo apt-get install -y --allow-change-held-packages'\necho 'kubelet=1.31.x-1.1 kubectl=1.31.x-1.1 && \\\n  sudo systemctl daemon-reload'\necho '&& sudo systemctl restart kubelet'",
                            "desc": "Reinicia el agente del nodo.",
                        },
                        {
                            "title": "Paso 5: Desacordonado del nodo",
                            "code": "echo 'kubectl uncordon <worker-node>'",
                            "desc": "Reincorpora el nodo al servicio activo.",
                        },
                    ],
                    "gotcha": "Actualizar el kubelet antes que el kubeadm es un error grave: kubelet nunca debe ser de una versión superior a la del kube-apiserver.",
                }
            },
        ]
    },
    {
        "slide_num": 101,
        "slide_title": "Backup de etcd: La Base de Datos del Clúster",
        "badge": "MÓDULO 09 • DISASTER RECOVERY",
        "module_name": "MÓDULO 09",
        "exercises": [
            {
                "id": "ex-101-1",
                "number": "101.1",
                "title": "Generación de una copia de seguridad instantánea con etcdctl snapshot save",
                "objective": "Crear un snapshot consistente del estado completo del clúster en un archivo binario.",
                "statement": "Documente y prepare el comando de `etcdctl snapshot save` utilizando autenticación por certificados TLS locales para volcar el backup en `/tmp/etcd-backup.db`.",
                "constraints": "Debe incluir `--cacert`, `--cert`, `--key` y `--endpoints=https://127.0.0.1:2379`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Comando de snapshot canónico",
                            "code": "echo 'sudo ETCDCTL_API=3 etcdctl --endpoints=https://127.0.0.1:2379 \\\n  --cacert=/etc/kubernetes/pki/etcd/ca.crt \\\n  --cert=/etc/kubernetes/pki/etcd/server.crt \\\n  --key=/etc/kubernetes/pki/etcd/server.key \\\n  snapshot save /tmp/etcd-backup.db'",
                            "desc": "Comando de backup oficial de Kubernetes.",
                        },
                        {
                            "title": "Variables de entorno requeridas",
                            "code": "echo 'La variable ETCDCTL_API=3 es obligatoria; por defecto las versiones'\necho 'antiguas de etcdctl operaban en v2 sin soporte de snapshots.'",
                            "desc": "Gotcha técnico habitual en terminal.",
                        },
                    ],
                    "gotcha": "Hacer un snapshot de etcd no interrumpe el servicio del clúster ni provoca cortes; se realiza de forma atómica en caliente sobre el motor de almacenamiento BoltDB.",
                }
            },
            {
                "id": "ex-101-2",
                "number": "101.2",
                "title": "Verificación de la integridad de la copia de seguridad con snapshot status",
                "objective": "Asegurar que el fichero de backup no está truncado ni corrupto.",
                "statement": "Examine cómo se valida un snapshot binario mediante `etcdctl snapshot status --write-out=table` verificando la revisión total y el número de claves almacenadas.",
                "constraints": "Muestre la salida tabular esperada.",
                "solution": {
                    "steps": [
                        {
                            "title": "Inspección de integridad del snapshot",
                            "code": "echo 'sudo ETCDCTL_API=3 etcdctl --write-out=table snapshot status'\necho '/tmp/etcd-backup.db'",
                            "desc": "Imprime tabla con HASH, REVISION, TOTAL KEYS y TOTAL SIZE.",
                        },
                        {
                            "title": "Verificación de no vaciado",
                            "code": "echo 'Un backup válido debe tener un tamaño > 1MB y un TOTAL KEYS > 500'\necho 'correspondientes a los recursos del sistema.'",
                            "desc": "Regla de validación de consistencia.",
                        },
                    ],
                    "gotcha": "Verifique siempre el HASH numérico del snapshot; un backup interrumpido por corte de red tendrá un hash nulo y será imposible de restaurar.",
                }
            },
        ]
    },
    {
        "slide_num": 102,
        "slide_title": "Restauración de etcd Paso a Paso",
        "badge": "MÓDULO 09 • RESTAURACIÓN ETCD",
        "module_name": "MÓDULO 09",
        "exercises": [
            {
                "id": "ex-102-1",
                "number": "102.1",
                "title": "Restauración de un snapshot en un nuevo directorio de datos (--data-dir)",
                "objective": "Aprender a restaurar la base de datos sin sobreescribir el directorio original en caliente.",
                "statement": "Documente el comando para restaurar `/tmp/etcd-backup.db` en un nuevo directorio aislado `/var/lib/etcd-restored`.",
                "constraints": "Utilice `etcdctl snapshot restore --data-dir=/var/lib/etcd-restored`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Comando de restauración a nuevo directorio",
                            "code": "echo 'sudo ETCDCTL_API=3 etcdctl --data-dir=/var/lib/etcd-restored \\\n  snapshot restore /tmp/etcd-backup.db'",
                            "desc": "Crea la estructura de ficheros de etcd a partir del snapshot.",
                        },
                        {
                            "title": "Ajuste de permisos de Linux",
                            "code": "echo 'sudo chown -R root:root /var/lib/etcd-restored'",
                            "desc": "Garantiza que el proceso etcd puede leer y escribir en la carpeta.",
                        },
                    ],
                    "gotcha": "NUNCA intente restaurar directamente sobre `/var/lib/etcd` con el proceso etcd en ejecución; provocará bloqueos de ficheros (file locks) y corrupción de datos.",
                }
            },
            {
                "id": "ex-102-2",
                "number": "102.2",
                "title": "Conmutación del manifiesto estático de etcd.yaml para aplicar la restauración",
                "objective": "Hacer que el kubelet reinicie etcd apuntando al nuevo directorio de datos restaurado.",
                "statement": "Explique cómo se modifica el archivo `/etc/kubernetes/manifests/etcd.yaml` para actualizar los montajes `hostPath` apuntando a `/var/lib/etcd-restored`.",
                "constraints": "Kubelet detectará el cambio en el archivo y reiniciará el pod estático automáticamente.",
                "solution": {
                    "steps": [
                        {
                            "title": "Paso 1: Parada preventiva del apiserver",
                            "code": "echo 'sudo mv /etc/kubernetes/manifests/kube-apiserver.yaml /tmp/ (pausa'\necho 'temporal)'",
                            "desc": "Evita escrituras concurrentes durante la conmutación.",
                        },
                        {
                            "title": "Paso 2: Edición del manifiesto de etcd",
                            "code": "echo 'En /etc/kubernetes/manifests/etcd.yaml, modificar'\necho 'volumes.hostPath.path de /var/lib/etcd a /var/lib/etcd-restored'",
                            "desc": "Apunta al nuevo directorio restaurado.",
                        },
                        {
                            "title": "Paso 3: Reactivación del apiserver",
                            "code": "echo 'sudo mv /tmp/kube-apiserver.yaml /etc/kubernetes/manifests/'",
                            "desc": "Reanuda el servicio tras el reinicio de etcd.",
                        },
                    ],
                    "gotcha": "Al modificar `/etc/kubernetes/manifests/etcd.yaml`, Kubelet tarda entre 10 y 30 segundos en recrear el contenedor de etcd; no entre en pánico si kubectl tarda unos instantes en responder.",
                }
            },
        ]
    },
    {
        "slide_num": 103,
        "slide_title": "Checklist de Salud y Hardening para Producción",
        "badge": "MÓDULO 09 • CHECKLIST DÍA 2",
        "module_name": "MÓDULO 09",
        "exercises": [
            {
                "id": "ex-103-1",
                "number": "103.1",
                "title": "Auditoría de cumplimiento CIS Benchmark con kube-bench",
                "objective": "Verificar la seguridad de los parámetros de configuración frente al estándar del Center for Internet Security.",
                "statement": "Compruebe si existe la herramienta `kube-bench` o documente cómo ejecutar un job de auditoría CIS Benchmark en Kubernetes.",
                "constraints": "Identifique las cuatro secciones auditadas (Control Plane, etcd, Control Plane Configuration, Worker Nodes).",
                "solution": {
                    "steps": [
                        {
                            "title": "Ejecución de kube-bench como Job",
                            "code": "echo 'kubectl apply -f'\nURL='https://raw.githubusercontent.com/aquasecurity'\nURL+='/kube-bench/main/job.yaml'\necho \"  $URL\"",
                            "desc": "Despliega el escáner oficial de CIS Benchmark.",
                        },
                        {
                            "title": "Lectura de resultados de conformidad",
                            "code": "echo 'kube-bench reporta: [PASS], [FAIL] y [WARN] con recomendaciones'\necho 'exactas de remediación.'",
                            "desc": "Explica la matriz de cumplimiento normativo.",
                        },
                    ],
                    "gotcha": "`kube-bench` es la herramienta de referencia mundial para auditorías de cumplimiento SOC2, PCI-DSS e ISO 27001 sobre clústeres Kubernetes.",
                }
            },
            {
                "id": "ex-103-2",
                "number": "103.2",
                "title": "Limpieza general de recursos del módulo de Día 2",
                "objective": "Eliminar todos los deployments, HPAs y PDBs de prueba creados en el namespace.",
                "statement": "Elimine todos los recursos creados en `modulo-dia2` comprobando que no queden cuotas ni servicios huérfanos.",
                "constraints": "Deje el namespace completamente vacío.",
                "solution": {
                    "steps": [
                        {
                            "title": "Eliminación de recursos",
                            "code": "kubectl delete all,hpa,pdb --all -n modulo-dia2 2>/dev/null",
                            "desc": "Limpia deployments, pods, servicios y autoscalers.",
                        },
                        {
                            "title": "Comprobación de limpieza",
                            "code": "kubectl get all,hpa,pdb -n modulo-dia2",
                            "desc": "Debe devolver 'No resources found in modulo-dia2 namespace.'",
                        },
                    ],
                    "gotcha": "Al eliminar un Deployment que tenía un HPA asociado, el HPA permanecerá activo pero mostrará error `TargetMissing` hasta que sea eliminado explícitamente.",
                }
            },
        ]
    },
]
