#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/builders/m05.py
Módulo 05: Gestión de Recursos y Programación (Scheduling) (Slides 49 a 58)
"""

def build_m05(slides):
    out = []
    
    # Slide 49: Gestión de Recursos y Scheduling
    s = slides[0]
    out.append({
        "slide_num": s['globalNum'], "slide_title": s['title'], "badge": s.get('badge', 'ADMINISTRACIÓN'),
        "exercises": [
            {
                "id": "ex-049-1", "number": "49.1",
                "title": "Aprovisionamiento del espacio de nombres para scheduling",
                "objective": "Aislar las prácticas de asignación de recursos y afinidad de nodos.",
                "statement": "Cree el namespace `modulo-scheduling` con la etiqueta `módulo=scheduling-recursos` y fíjelo en el contexto de kubectl.",
                "constraints": "Verifique que el contexto queda fijado correctamente.",
                "solution": {
                    "steps": [
                        {"title": "Creación del namespace", "code": "kubectl create namespace modulo-scheduling --dry-run=client -o yaml | \\\n  kubectl apply -f -", "desc": "Crea el namespace."},
                        {"title": "Fijación del contexto", "code": "kubectl config set-context --current --namespace=modulo-scheduling", "desc": "Fija el namespace activo."}
                    ],
                    "gotcha": "Controlar qué namespace aloja cada workload permite aplicar cuotas de CPU/RAM granulares sin penalizar a otros equipos."
                }
            },
            {
                "id": "ex-049-2", "number": "49.2",
                "title": "Inspección de capacidad y recursos asignables de los Nodos",
                "objective": "Distinguir entre Capacity (hardware bruto) y Allocatable (recursos reales para pods).",
                "statement": "Consulte la CPU y memoria total `Capacity` frente a `Allocatable` del primer nodo del clúster comprobando la reserva de kube-reserved y system-reserved.",
                "constraints": "Utilice `kubectl get node` con formato jsonpath.",
                "solution": {
                    "steps": [
                        {"title": "Consulta de capacidad y asignable", "code": "COLS='NODE:.metadata.name,CAP_CPU:.status.capacity.cpu'\nCOLS+=',ALLOC_CPU:.status.allocatable.cpu,CAP_MEM:.status.capacity.memory'\nCOLS+=',ALLOC_MEM:.status.allocatable.memory'\nkubectl get nodes -o custom-columns=\"$COLS\"", "desc": "Compara capacidad física vs recursos libres para pods."},
                        {"title": "Diferencia de reserva de sistema", "code": "JP='{.items[0].metadata.name}'\nkubectl describe node $(kubectl get nodes -o jsonpath=\"$JP\") | \\\n  grep -A 8 'Allocatable:'", "desc": "Muestra la deducción realizada para el sistema operativo y el kubelet."}
                    ],
                    "gotcha": "`Allocatable` = `Capacity` - `kube-reserved` - `system-reserved` - `eviction-threshold`. El scheduler solo usa `Allocatable` al calcular si un pod cabe en el nodo."
                }
            }
        ]
    })

    # Slide 50: El Problema del 'Vecino Ruidoso' (Noisy Neighbor)
    s = slides[1]
    out.append({
        "slide_num": s['globalNum'], "slide_title": s['title'], "badge": s.get('badge', 'MÓDULO 05 • GESTIÓN DE RECURSOS'),
        "exercises": [
            {
                "id": "ex-050-1", "number": "50.1",
                "title": "Consulta de consumo en tiempo real con Metrics Server",
                "objective": "Verificar la disponibilidad del pipeline de métricas nativo con kubectl top.",
                "statement": "Ejecute `kubectl top nodes` y `kubectl top pods -A` para comprobar el uso instantáneo de CPU (en millicores) y memoria (en mebibytes).",
                "constraints": "Metrics Server debe estar instalado y respondiendo.",
                "solution": {
                    "steps": [
                        {"title": "Consumo de nodos", "code": "kubectl top nodes 2>/dev/null || \\\n  echo 'Metrics API no disponible (metrics-server no instalado)'", "desc": "Muestra consumo o informa de la ausencia del servidor de métricas."},
                        {"title": "Registro de la API de métricas", "code": "kubectl get apiservices | grep 'metrics.k8s.io' || \\\n  echo 'APIService v1beta1.metrics.k8s.io no registrada'", "desc": "Comprueba si la API metrics.k8s.io está registrada."}
                    ],
                    "gotcha": "Nota de entorno: En este clúster de prácticas no está instalado `metrics-server`. La ausencia de esta API impide ejecutar `kubectl top` y provoca que el HPA reporte `<unknown>`. Para instalarlo en kubeadm se aplica el manifiesto oficial con el flag `--kubelet-insecure-tls`."
                }
            },
            {
                "id": "ex-050-2", "number": "50.2",
                "title": "Despliegue de un pod consumidor sin límites (Noisy Neighbor)",
                "objective": "Observar cómo un contenedor sin límites puede degradar el host consumiendo recursos ilimitados.",
                "statement": "Despliegue un pod llamado `noisy-pod` ejecutando un loop de cómputo en `modulo-scheduling` y verifique que el scheduler lo admite sin reservas garantizadas.",
                "constraints": "Elimine el pod de inmediato para no saturar la máquina virtual.",
                "solution": {
                    "steps": [
                        {"title": "Creación del pod sin límites", "code": "kubectl run noisy-pod --image=busybox:1.36 -n modulo-scheduling \\\n--restart=Never -- sh -c 'sleep 3600'", "desc": "Crea el pod sin especificar requests ni limits."},
                        {"title": "Inspección de recursos vacíos", "code": "JP='{.spec.containers[0].resources}'\nkubectl get pod noisy-pod -n modulo-scheduling -o jsonpath=\"$JP\"", "desc": "Devuelve '{}' demostrando que no tiene restricciones impuestas."},
                        {"title": "Limpieza preventiva", "code": "kubectl delete pod noisy-pod -n modulo-scheduling --now", "desc": "Elimina el pod."}
                    ],
                    "gotcha": "Un contenedor sin límites de memoria puede consumir toda la RAM del nodo hasta provocar que el kernel ejecute el OOM Killer contra procesos críticos del host."
                }
            }
        ]
    })

    # Slide 51: Requests vs Limits a Nivel de Kernel
    s = slides[2]
    out.append({
        "slide_num": s['globalNum'], "slide_title": s['title'], "badge": s.get('badge', 'MÓDULO 05 • RECURSOS'),
        "exercises": [
            {
                "id": "ex-051-1", "number": "51.1",
                "title": "Configuración explícita de Requests y Limits en Pods",
                "objective": "Establecer la reserva mínima para el Scheduler y el techo máximo para cgroups de Linux.",
                "statement": "Cree un Pod llamado `resource-tuned` con `requests: {cpu: '100m', memory: '128Mi'}` y `limits: {cpu: '250m', memory: '256Mi'}` en `modulo-scheduling`.",
                "constraints": "Verifique los valores en la salida YAML del pod en ejecución.",
                "solution": {
                    "steps": [
                        {"title": "Manifiesto con recursos ajustados", "code": """cat << 'INNER_EOF' | kubectl apply -f -
apiVersion: v1
kind: Pod
metadata:
  name: resource-tuned
  namespace: modulo-scheduling
spec:
  containers:
  - name: app
    image: nginx:alpine
    resources:
      requests:
        cpu: "100m"
        memory: "128Mi"
      limits:
        cpu: "250m"
        memory: "256Mi"
INNER_EOF""", "desc": "Aplica requests y limits."},
                        {"title": "Inspección de recursos aplicados", "code": "JP='{.spec.containers[0].resources}'\nkubectl get pod resource-tuned -n modulo-scheduling -o jsonpath=\"$JP\"", "desc": "Muestra los bloques limits y requests fijados."}
                    ],
                    "gotcha": "100m significa 100 millicores (0.1 vCPU). La CPU es un recurso compresible (throttling), mientras que la memoria es no compresible (provoca OOMKilled si se supera el limit)."
                }
            },
            {
                "id": "ex-051-2", "number": "51.2",
                "title": "Inspección de cuotas cgroups de CPU y memoria en el contenedor",
                "objective": "Comprobar cómo Kubelet traduce requests y limits a las interfaces cgroup de Linux.",
                "statement": "Examine los archivos de cgroup dentro del pod `resource-tuned` para verificar el límite de memoria en bytes (`memory.max` o `memory.limit_in_bytes`).",
                "constraints": "256Mi equivale exactamente a 268435456 bytes.",
                "solution": {
                    "steps": [
                        {"title": "Lectura de cgroups de memoria", "code": "kubectl exec -it resource-tuned -n modulo-scheduling -- sh -c 'cat /sys/fs/cgroup/memory.max 2>/dev/null || \\\n  cat /sys/fs/cgroup/memory/memory.limit_in_bytes 2>/dev/null'", "desc": "Devuelve '268435456' en bytes."},
                        {"title": "Comprobación de cuota CFS de CPU", "code": "kubectl exec -it resource-tuned -n modulo-scheduling -- sh -c 'cat /sys/fs/cgroup/cpu.max 2>/dev/null || \\\n  cat /sys/fs/cgroup/cpu/cpu.cfs_quota_us 2>/dev/null'", "desc": "Muestra la cuota de tiempo asignada por el kernel scheduler."}
                    ],
                    "gotcha": "Kubernetes no limita la CPU de forma mágica: delega en el Completely Fair Scheduler (CFS) del kernel de Linux aplicando cuotas en microsegundos."
                }
            }
        ]
    })

    # Slide 52: Clases de Calidad de Servicio (QoS Classes)
    s = slides[3]
    out.append({
        "slide_num": s['globalNum'], "slide_title": s['title'], "badge": s.get('badge', 'MÓDULO 05 • QOS CLASSES'),
        "exercises": [
            {
                "id": "ex-052-1", "number": "52.1",
                "title": "Creación de un Pod con clase de servicio Guaranteed",
                "objective": "Asegurar la máxima prioridad de permanencia evitando que el pod sea evictado ante presión de nodo.",
                "statement": "Despliegue un Pod llamado `qos-guaranteed` en `modulo-scheduling` configurado de forma que Kubernetes le asigne automáticamente la clase `Guaranteed`.",
                "constraints": "Todos los contenedores deben definir requests y limits exactamente iguales para CPU y memoria.",
                "solution": {
                    "steps": [
                        {"title": "Manifiesto de Pod Guaranteed", "code": """cat << 'INNER_EOF' | kubectl apply -f -
apiVersion: v1
kind: Pod
metadata:
  name: qos-guaranteed
  namespace: modulo-scheduling
spec:
  containers:
  - name: db-core
    image: nginx:alpine
    resources:
      requests:
        cpu: "150m"
        memory: "128Mi"
      limits:
        cpu: "150m"
        memory: "128Mi"
INNER_EOF""", "desc": "Requests y limits idénticos garantizan QoS Guaranteed."},
                        {"title": "Comprobación de qosClass", "code": "JP='{.status.qosClass}'\nkubectl get pod qos-guaranteed -n modulo-scheduling -o jsonpath=\"$JP\"", "desc": "Debe devolver exactamente 'Guaranteed'."}
                    ],
                    "gotcha": "Los pods `Guaranteed` reciben un `oom_score_adj` de -997 en Linux, siendo los últimos candidatos que el sistema operativo matará si se agota la memoria del nodo."
                }
            },
            {
                "id": "ex-052-2", "number": "52.2",
                "title": "Comparativa de las tres clases: Guaranteed, Burstable y BestEffort",
                "objective": "Entender la jerarquía de desalojo de pods ante falta de recursos en el host.",
                "statement": "Despliegue un pod `qos-besteffort` (sin recursos) y compare su `status.qosClass` frente al pod `resource-tuned` (Burstable) y `qos-guaranteed`.",
                "constraints": "Liste en una única tabla los nombres de pods y su clase QoS calculada.",
                "solution": {
                    "steps": [
                        {"title": "Despliegue de Pod BestEffort", "code": "kubectl run qos-besteffort --image=busybox:1.36 -n modulo-scheduling \\\n--restart=Never -- sleep 3600", "desc": "Sin especificar ningún recurso."},
                        {"title": "Tabla comparativa de QoS", "code": "COLS='POD:.metadata.name,QOS_CLASS:.status.qosClass'\nkubectl get pods -n modulo-scheduling -o custom-columns=\"$COLS\"", "desc": "Muestra Guaranteed, Burstable y BestEffort en el listado."},
                        {"title": "Limpieza parcial", "code": "kubectl delete pod qos-besteffort -n modulo-scheduling --now", "desc": "Elimina el pod temporal."}
                    ],
                    "gotcha": "En situaciones de estrés de nodo, los primeros pods en ser eliminados son los `BestEffort`, seguidos de los `Burstable` que exceden sus requests."
                }
            }
        ]
    })

    # Slide 53: Manifiesto de Recursos y Políticas de Cuota
    s = slides[4]
    out.append({
        "slide_num": s['globalNum'], "slide_title": s['title'], "badge": s.get('badge', 'MÓDULO 05 • CUOTAS'),
        "exercises": [
            {
                "id": "ex-053-1", "number": "53.1",
                "title": "Aprovisionamiento de un ResourceQuota para limitar el namespace",
                "objective": "Prevenir el acaparamiento de recursos fijando un techo de CPU, memoria y número de pods.",
                "statement": "Cree un objeto `ResourceQuota` llamado `quota-compute` en `modulo-scheduling` que limite el namespace a un máximo de 4 Pods, 1 core de CPU y 1Gi de RAM.",
                "constraints": "Compruebe los contadores de uso con `kubectl describe quota`.",
                "solution": {
                    "steps": [
                        {"title": "Manifiesto de ResourceQuota", "code": """cat << 'INNER_EOF' | kubectl apply -f -
apiVersion: v1
kind: ResourceQuota
metadata:
  name: quota-compute
  namespace: modulo-scheduling
spec:
  hard:
    pods: "4"
    requests.cpu: "1"
    requests.memory: "1Gi"
    limits.cpu: "2"
    limits.memory: "2Gi"
INNER_EOF""", "desc": "Fija la cuota máxima del espacio de nombres."},
                        {"title": "Inspección de consumo de cuota", "code": "kubectl describe quota quota-compute -n modulo-scheduling", "desc": "Muestra los límites HARD frente a los valores USED actuales."}
                    ],
                    "gotcha": "Una vez activado un ResourceQuota en un namespace, CUALQUIER pod nuevo que no declare requests y limits explícitos será rechazado por el apiserver."
                }
            },
            {
                "id": "ex-053-2", "number": "53.2",
                "title": "Configuración de un LimitRange para inyección automática de valores por defecto",
                "objective": "Asegurar que los pods sin recursos reciban valores seguros por omisión.",
                "statement": "Cree un objeto `LimitRange` llamado `limit-defaults` en `modulo-scheduling` que asigne por defecto `100m` CPU y `64Mi` de RAM a cualquier contenedor que no los defina.",
                "constraints": "Pruebe a desplegar un pod simple sin recursos y verifique que el LimitRange le inyecta la cuota automáticamente.",
                "solution": {
                    "steps": [
                        {"title": "Manifiesto de LimitRange", "code": """cat << 'INNER_EOF' | kubectl apply -f -
apiVersion: v1
kind: LimitRange
metadata:
  name: limit-defaults
  namespace: modulo-scheduling
spec:
  limits:
  - default:
      cpu: "200m"
      memory: "128Mi"
    defaultRequest:
      cpu: "100m"
      memory: "64Mi"
    type: Container
INNER_EOF""", "desc": "Define valores por omisión y máximos."},
                        {"title": "Prueba de inyección automática", "code": "kubectl run auto-injected --image=busybox:1.36 -n modulo-scheduling \\\n--restart=Never -- sleep 3600", "desc": "Lanza pod sin declarar resources."},
                        {"title": "Verificación de recursos inyectados", "code": "JP='{.spec.containers[0].resources}'\nkubectl get pod auto-injected -n modulo-scheduling -o jsonpath=\"$JP\"", "desc": "Muestra los requests 100m/64Mi inyectados por el LimitRange."},
                        {"title": "Limpieza", "code": "kubectl delete pod auto-injected -n modulo-scheduling --now", "desc": "Limpia el pod."}
                    ],
                    "gotcha": "El `LimitRange` opera a nivel de Mutating Admission Webhook modificando el manifiesto antes de que sea validado y persistido en etcd."
                }
            }
        ]
    })

    # Slide 54: Selección Básica de Nodos: nodeSelector
    s = slides[5]
    out.append({
        "slide_num": s['globalNum'], "slide_title": s['title'], "badge": s.get('badge', 'MÓDULO 05 • NODESELECTOR'),
        "exercises": [
            {
                "id": "ex-054-1", "number": "54.1",
                "title": "Etiquetado manual de un Nodo del clúster",
                "objective": "Identificar nodos con características físicas específicas (como SSD, GPU o entorno).",
                "statement": "Asigne la etiqueta `disktype=fast-ssd` y `datacenter=madrid` al nodo activo del clúster.",
                "constraints": "Verifique que las etiquetas se reflejan en el listado de nodos.",
                "solution": {
                    "steps": [
                        {"title": "Etiquetado de nodo", "code": "NODE_NAME=$(kubectl get nodes -l '!node-role.kubernetes.io/control-plane' \\\n  -o jsonpath='{.items[0].metadata.name}') && \\\n  kubectl label node $NODE_NAME disktype=fast-ssd datacenter=madrid --overwrite", "desc": "Asigna las etiquetas clave-valor al nodo worker del clúster."},
                        {"title": "Filtrado de nodos por etiqueta", "code": "kubectl get nodes -l disktype=fast-ssd --show-labels", "desc": "Muestra solo los nodos que cumplen la etiqueta."}
                    ],
                    "gotcha": "Evite usar prefijos reservados como `kubernetes.io/` o `k8s.io/` en sus etiquetas personalizadas salvo que esté configurando parámetros nativos del sistema."
                }
            },
            {
                "id": "ex-054-2", "number": "54.2",
                "title": "Despliegue de un Pod dirigido mediante nodeSelector",
                "objective": "Forzar al Scheduler a colocar el pod exclusivamente en nodos que contengan una etiqueta exacta.",
                "statement": "Cree un Pod llamado `pod-on-ssd` con `nodeSelector: {disktype: 'fast-ssd'}` en `modulo-scheduling` y verifique que se programa en el nodo etiquetado.",
                "constraints": "El campo `spec.nodeName` debe coincidir con el nodo etiquetado.",
                "solution": {
                    "steps": [
                        {"title": "Manifiesto con nodeSelector", "code": """cat << 'INNER_EOF' | kubectl apply -f -
apiVersion: v1
kind: Pod
metadata:
  name: pod-on-ssd
  namespace: modulo-scheduling
spec:
  nodeSelector:
    disktype: fast-ssd
  containers:
  - name: nginx
    image: nginx:alpine
INNER_EOF""", "desc": "Fuerza la colocación por etiqueta de nodo."},
                        {"title": "Verificación del nodo asignado", "code": "kubectl get pod pod-on-ssd -n modulo-scheduling -o wide", "desc": "NODE muestra el nodo etiquetado con disktype=fast-ssd."}
                    ],
                    "gotcha": "`nodeSelector` solo admite coincidencia exacta (AND estricto); para operadores como In, NotIn, Exists o preferencias blandas se debe usar Node Affinity."
                }
            }
        ]
    })

    # Slide 55: Afinidad de Nodos (Node Affinity)
    s = slides[6]
    out.append({
        "slide_num": s['globalNum'], "slide_title": s['title'], "badge": s.get('badge', 'MÓDULO 05 • AFINIDAD DE NODOS'),
        "exercises": [
            {
                "id": "ex-055-1", "number": "55.1",
                "title": "Configuración de Afinidad de Nodos Dura (requiredDuringScheduling)",
                "objective": "Garantizar de forma obligatoria que un pod no se ejecute si el nodo no cumple una regla lógica.",
                "statement": "Despliegue un Pod llamado `affinity-hard` con una afinidad de nodo requerida donde `datacenter` pertenezca al conjunto `['madrid', 'barcelona']` utilizando el operador `In`.",
                "constraints": "Verifique que el pod se programa exitosamente.",
                "solution": {
                    "steps": [
                        {"title": "Manifiesto de Node Affinity dura", "code": """cat << 'INNER_EOF' | kubectl apply -f -
apiVersion: v1
kind: Pod
metadata:
  name: affinity-hard
  namespace: modulo-scheduling
spec:
  affinity:
    nodeAffinity:
      requiredDuringSchedulingIgnoredDuringExecution:
        nodeSelectorTerms:
        - matchExpressions:
          - key: datacenter
            operator: In
            values:
            - madrid
            - barcelona
  containers:
  - name: web
    image: nginx:alpine
INNER_EOF""", "desc": "Regla obligatoria para el scheduler."},
                        {"title": "Comprobación de programación", "code": "kubectl get pod affinity-hard -n modulo-scheduling -o wide", "desc": "Muestra estado Running en el nodo coincidente."}
                    ],
                    "gotcha": "'IgnoredDuringExecution' significa que si la etiqueta del nodo cambia después de que el pod ya está corriendo, el pod no será desalojado."
                }
            },
            {
                "id": "ex-055-2", "number": "55.2",
                "title": "Configuración de Afinidad de Nodos Blanda (preferredDuringScheduling)",
                "objective": "Expresar una preferencia ponderada con pesos (weights) sin bloquear la ejecución si no se cumple.",
                "statement": "Cree un Pod llamado `affinity-soft` que prefiera nodos con etiqueta `zona=norte` con peso 80, pero que sea capaz de programarse en cualquier otro nodo si no existe ninguno con esa etiqueta.",
                "constraints": "El pod debe pasar a Running incluso si ningún nodo tiene `zona=norte`.",
                "solution": {
                    "steps": [
                        {"title": "Manifiesto de Node Affinity preferida", "code": """cat << 'INNER_EOF' | kubectl apply -f -
apiVersion: v1
kind: Pod
metadata:
  name: affinity-soft
  namespace: modulo-scheduling
spec:
  affinity:
    nodeAffinity:
      preferredDuringSchedulingIgnoredDuringExecution:
      - weight: 80
        preference:
          matchExpressions:
          - key: zona
            operator: In
            values:
            - norte
  containers:
  - name: app
    image: nginx:alpine
INNER_EOF""", "desc": "Afinidad blanda con peso 80."},
                        {"title": "Comprobación de tolerancia", "code": "kubectl get pod affinity-soft -n modulo-scheduling", "desc": "Pasa a Running demostrando que la regla no era bloqueante."}
                    ],
                    "gotcha": "Las reglas preferidas asignan puntuaciones (score) de 1 a 100 en la fase de prioritización del Scheduler; el nodo con mayor puntuación acumulada gana."
                }
            }
        ]
    })

    # Slide 56: Afinidad y Anti-Afinidad de Pods (Inter-Pod)
    s = slides[7]
    out.append({
        "slide_num": s['globalNum'], "slide_title": s['title'], "badge": s.get('badge', 'MÓDULO 05 • ANTI-AFINIDAD'),
        "exercises": [
            {
                "id": "ex-056-1", "number": "56.1",
                "title": "Despliegue de Anti-Afinidad de Pods para Alta Disponibilidad",
                "objective": "Configurar anti-afinidad para obligar a dispersar réplicas entre los nodos del clúster.",
                "statement": "Despliegue un Deployment de 2 réplicas llamado `web-ha` con `podAntiAffinity` obligatoria por `hostname` y una toleration para el control-plane, dispersando una réplica en el worker y otra en el master.",
                "constraints": "Ambas réplicas deben alcanzar el estado Running en hosts diferentes.",
                "solution": {
                    "steps": [
                        {"title": "Manifiesto con podAntiAffinity y toleration", "code": """cat << 'INNER_EOF' | kubectl apply -f -
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web-ha
  namespace: modulo-scheduling
spec:
  replicas: 2
  selector:
    matchLabels:
      app: web-ha
  template:
    metadata:
      labels:
        app: web-ha
    spec:
      affinity:
        podAntiAffinity:
          requiredDuringSchedulingIgnoredDuringExecution:
          - labelSelector:
              matchExpressions:
              - key: app
                operator: In
                values:
                - web-ha
            topologyKey: "kubernetes.io/hostname"
      tolerations:
      - key: "node-role.kubernetes.io/control-plane"
        operator: "Exists"
        effect: "NoSchedule"
      containers:
      - name: nginx
        image: nginx:alpine
INNER_EOF""", "desc": "Dispersa las réplicas: una en el worker y otra en el master."},
                        {"title": "Verificación de dispersión por nodo", "code": "kubectl get pods -n modulo-scheduling -l app=web-ha -o wide", "desc": "Muestra un pod en el nodo worker y otro en el master."}
                    ],
                    "gotcha": "En un clúster de 2 nodos (1 master + 1 worker), la toleration para el taint del control plane permite dispersar una réplica en el worker y otra en el master. Si se omitiera la toleration, la 2ª réplica quedaría permanentemente en `Pending` al no existir un segundo worker disponible."
                }
            },
            {
                "id": "ex-056-2", "number": "56.2",
                "title": "Uso de Pod Affinity para co-localizar servicios con baja latencia",
                "objective": "Ubicar un frontend en el mismo nodo físico donde ya reside su caché local Redis.",
                "statement": "Cree un Pod `cache-redis` etiquetado con `role=cache` y un Pod `frontend-app` con `podAffinity` que busque estar en el mismo nodo (`topologyKey: kubernetes.io/hostname`).",
                "constraints": "Ambos pods deben terminar programados en el mismo host.",
                "solution": {
                    "steps": [
                        {"title": "Despliegue del pod de caché", "code": "kubectl run cache-redis --image=redis:alpine -n modulo-scheduling -l \\\n  role=cache", "desc": "Crea el pod de referencia."},
                        {"title": "Despliegue del pod dependiente", "code": """cat << 'INNER_EOF' | kubectl apply -f -
apiVersion: v1
kind: Pod
metadata:
  name: frontend-colocated
  namespace: modulo-scheduling
spec:
  affinity:
    podAffinity:
      requiredDuringSchedulingIgnoredDuringExecution:
      - labelSelector:
          matchExpressions:
          - key: role
            operator: In
            values:
            - cache
        topologyKey: "kubernetes.io/hostname"
  containers:
  - name: web
    image: nginx:alpine
INNER_EOF""", "desc": "Fuerza la co-ubicación con el pod de caché."},
                        {"title": "Comprobación de co-localización", "code": "kubectl get pods -n modulo-scheduling -l 'role in (cache),app notin \\\n(web-ha)' -o wide", "desc": "Verifica que ambos pods comparten el mismo NODE."}
                    ],
                    "gotcha": "La afinidad inter-pod penaliza el rendimiento del Scheduler en clústeres grandes con más de cientos de nodos debido a la complejidad de evaluar matrices cruzadas."
                }
            }
        ]
    })

    # Slide 57: Taints y Tolerations: Repulsión Selectiva de Nodos
    s = slides[8]
    out.append({
        "slide_num": s['globalNum'], "slide_title": s['title'], "badge": s.get('badge', 'MÓDULO 05 • TAINTS & TOLERATIONS'),
        "exercises": [
            {
                "id": "ex-057-1", "number": "57.1",
                "title": "Aplicación de un Taint de tipo NoSchedule a un nodo",
                "objective": "Repeler cargas de trabajo generales para reservar el nodo a propósitos específicos.",
                "statement": "Aplique un Taint al primer nodo del clúster con la clave `dedicado=seguridad` y efecto `NoSchedule`.",
                "constraints": "Compruebe que el taint queda registrado en el nodo.",
                "solution": {
                    "steps": [
                        {"title": "Aplicación del Taint", "code": "NODE_NAME=$(kubectl get nodes -l '!node-role.kubernetes.io/control-plane' \\\n  -o jsonpath='{.items[0].metadata.name}') && \\\n  kubectl taint nodes $NODE_NAME dedicado=seguridad:NoSchedule --overwrite", "desc": "Aplica la marca de repulsión sobre el nodo worker."},
                        {"title": "Inspección de taints del nodo", "code": "kubectl get node $NODE_NAME -o jsonpath='{.spec.taints}'", "desc": "Muestra key: dedicado, value: seguridad, effect: NoSchedule."}
                    ],
                    "gotcha": "`NoSchedule` no desaloja los pods que ya estaban corriendo en el nodo; únicamente impide que nuevos pods sin toleration sean asignados a partir de ese momento."
                }
            },
            {
                "id": "ex-057-2", "number": "57.2",
                "title": "Despliegue de un Pod con Toleration y eliminación del Taint",
                "objective": "Permitir a un pod tolerar la repulsión de un nodo taintado y restaurar el nodo a la normalidad.",
                "statement": "Despliegue un Pod `pod-tolerante` con la `toleration` adecuada para `dedicado=seguridad:NoSchedule`. Verifique que se programa en el nodo y posteriormente elimine el Taint del nodo.",
                "constraints": "Elimine el taint añadiendo el signo `-` al final de la definición.",
                "solution": {
                    "steps": [
                        {"title": "Manifiesto del Pod con Toleration", "code": """cat << 'INNER_EOF' | kubectl apply -f -
apiVersion: v1
kind: Pod
metadata:
  name: pod-tolerante
  namespace: modulo-scheduling
spec:
  tolerations:
  - key: "dedicado"
    operator: "Equal"
    value: "seguridad"
    effect: "NoSchedule"
  containers:
  - name: agent
    image: nginx:alpine
INNER_EOF""", "desc": "Permite al pod cruzar la barrera del Taint."},
                        {"title": "Comprobación de ejecución", "code": "kubectl get pod pod-tolerante -n modulo-scheduling", "desc": "Muestra estado Running en el nodo taintado."},
                        {"title": "Eliminación del Taint del nodo", "code": "NODE_NAME=$(kubectl get nodes -l '!node-role.kubernetes.io/control-plane' \\\n  -o jsonpath='{.items[0].metadata.name}') && \\\n  kubectl taint nodes $NODE_NAME dedicado:NoSchedule-", "desc": "Restaura el nodo worker eliminando el taint."}
                    ],
                    "gotcha": "Una `toleration` no garantiza que el pod vaya exclusivamente a ese nodo; solo le autoriza a entrar. Si desea exclusividad estricta, combine Taints con NodeAffinity."
                }
            }
        ]
    })

    # Slide 58: Evicciones de Pods y Presión de Nodo
    s = slides[9]
    out.append({
        "slide_num": s['globalNum'], "slide_title": s['title'], "badge": s.get('badge', 'MÓDULO 05 • OPERACIONES'),
        "exercises": [
            {
                "id": "ex-058-1", "number": "58.1",
                "title": "Inhabilitación de programación de un Nodo mediante Cordon",
                "objective": "Marcar un nodo como no programable antes de realizar labores de mantenimiento.",
                "statement": "Ponga el nodo worker del clúster en modo `cordon` y compruebe que su estado pasa a reflejar `SchedulingDisabled`.",
                "constraints": "No debe expulsar los pods activos existentes en el nodo.",
                "solution": {
                    "steps": [
                        {"title": "Ejecución de cordon", "code": "NODE_NAME=$(kubectl get nodes -l '!node-role.kubernetes.io/control-plane' \\\n  -o jsonpath='{.items[0].metadata.name}') && \\\n  kubectl cordon $NODE_NAME", "desc": "Marca el nodo worker como acordonado."},
                        {"title": "Comprobación de estado", "code": "kubectl get nodes", "desc": "El nodo worker muestra 'Ready,SchedulingDisabled'."}
                    ],
                    "gotcha": "`kubectl cordon` es el paso previo seguro indispensable antes de reiniciar o actualizar el sistema operativo de un nodo físico o VM."
                }
            },
            {
                "id": "ex-058-2", "number": "58.2",
                "title": "Rehabilitación de programación del Nodo mediante Uncordon y limpieza",
                "objective": "Devolver el nodo al pool de computación activo y limpiar los recursos del módulo.",
                "statement": "Ejecute `kubectl uncordon` sobre el nodo previamente acordonado y elimine todos los pods y deployments creados en `modulo-scheduling`.",
                "constraints": "El nodo debe regresar al estado `Ready` normal.",
                "solution": {
                    "steps": [
                        {"title": "Ejecución de uncordon", "code": "NODE_NAME=$(kubectl get nodes -l '!node-role.kubernetes.io/control-plane' \\\n  -o jsonpath='{.items[0].metadata.name}') && \\\n  kubectl uncordon $NODE_NAME", "desc": "Rehabilita la entrada de nuevos pods al nodo worker."},
                        {"title": "Verificación de estado Ready", "code": "kubectl get nodes", "desc": "Confirma que desaparece 'SchedulingDisabled'."},
                        {"title": "Limpieza del namespace", "code": "kubectl delete all --all -n modulo-scheduling && \\\n  kubectl delete quota,limitrange --all -n modulo-scheduling", "desc": "Limpia todos los recursos de prueba."}
                    ],
                    "gotcha": "Al hacer `uncordon`, los pods previamente desalojados no regresan automáticamente al nodo; solo los nuevos pods que se creen competirán por el nodo liberado."
                }
            }
        ]
    })

    return out
