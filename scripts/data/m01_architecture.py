#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Data module for MÓDULO 01: Módulo 1: Arquitectura Profunda e Instalación"""

MODULE_INFO = {
    "id": "m01",
    "name": "MÓDULO 01",
    "title": "Módulo 1: Arquitectura Profunda e Instalación",
    "color": "#0d9488",
}

SLIDES_DATA = [
    {
        "slide_num": 5,
        "slide_title": "Arquitectura Profunda e Instalación",
        "badge": "MÓDULO 01 • FUNDAMENTOS DEL CLÚSTER",
        "module_name": "MÓDULO 01",
        "exercises": [
            {
                "id": "ex-005-1",
                "number": "5.1",
                "title": "Inspección de nodos y arquitectura del host",
                "objective": "Verificar las versiones del kubelet, sistema operativo y arquitectura de cómputo en todos los nodos.",
                "statement": "Ejecute una consulta ampliada de nodos que muestre la versión del kubelet, el runtime de contenedores y la imagen del sistema operativo de cada nodo del clúster.",
                "constraints": "Utilice la salida en formato tabular extendido.",
                "solution": {
                    "steps": [
                        {
                            "title": "Consulta de nodos ampliada",
                            "code": "kubectl get nodes -o wide",
                            "desc": "Muestra STATUS, ROLES, AGE, VERSION, INTERNAL-IP, OS-IMAGE, KERNEL-VERSION y CONTAINER-RUNTIME.",
                        },
                        {
                            "title": "Filtrado con jsonpath",
                            "code": "JP='{range .items[*]}{.metadata.name}{\"\\t\"}'\nJP+='{.status.nodeInfo.containerRuntimeVersion}{\"\\t\"}'\nJP+='{.status.nodeInfo.kubeletVersion}{\"\\n\"}{end}'\nkubectl get nodes -o jsonpath=\"$JP\"",
                            "desc": "Extrae de forma limpia las versiones del runtime y kubelet.",
                        },
                    ],
                    "gotcha": "En clústeres modernos v1.26+, el runtime debe ser compatible con CRI (como containerd://1.6+ o crio://1.25+), habiéndose eliminado dockershim por completo.",
                }
            },
            {
                "id": "ex-005-2",
                "number": "5.2",
                "title": "Comprobación de condiciones de presión del nodo",
                "objective": "Auditar si algún nodo del clúster presenta presión de memoria, disco o PID.",
                "statement": "Examine las condiciones de salud del primer nodo worker del clúster comprobando que `MemoryPressure`, `DiskPressure` y `PIDPressure` estén en valor `False`.",
                "constraints": "Utilice `kubectl describe node` o `jsonpath` filtrando el array `status.conditions`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Inspección de condiciones de nodo estructurada",
                            "code": "JP='{range .items[*]}{\"=== NODO: \"}{.metadata.name}{\" ===\\n\"}'\nJP+='{range .status.conditions[*]}{.type}{\"\\t\"}{.status}'\nJP+='{\"\\t\"}{.reason}{\"\\n\"}{end}'\nJP+='{\"\\n\"}{end}'\nkubectl get nodes -o jsonpath=\"$JP\"",
                            "desc": "Construye la plantilla en la variable JP en líneas compactas para evitar desbordamientos de página y muestra cada nodo con sus condiciones, estado y motivo.",
                        },
                        {
                            "title": "Validación de estado Ready por nodo",
                            "code": "JP='{range .items[*]}{.metadata.name}{\"\\t\"}'\nJP+='{.status.conditions[?(@.type==\"Ready\")].status}{\"\\n\"}{end}'\nkubectl get nodes -o jsonpath=\"$JP\"",
                            "desc": "Muestra de forma tabular el nombre de cada nodo y su estado Ready (debe devolver 'True' para todos los nodos activos).",
                        },
                    ],
                    "gotcha": "Si `DiskPressure` se pone en `True`, el kubelet iniciará inmediatamente la recolección de basura de imágenes y la expulsión de Pods con QoS BestEffort.",
                }
            },
        ]
    },
    {
        "slide_num": 6,
        "slide_title": "Visión Global: Control Plane vs Plano de Datos",
        "badge": "MÓDULO 01 • ARQUITECTURA",
        "module_name": "MÓDULO 01",
        "exercises": [
            {
                "id": "ex-006-1",
                "number": "6.1",
                "title": "Identificación de pods estáticos del Control Plane",
                "objective": "Reconocer los componentes fundamentales del plano de control desplegados en kube-system.",
                "statement": "Liste todos los pods en el namespace `kube-system` filtrando por la etiqueta `tier=control-plane` e identifique los cuatro componentes principales.",
                "constraints": "Compruebe que cada pod está en estado `Running`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Filtrado por selector de control plane",
                            "code": "kubectl get pods -n kube-system -l tier=control-plane -o wide",
                            "desc": "Muestra kube-apiserver, kube-controller-manager, kube-scheduler y etcd.",
                        },
                        {
                            "title": "Verificación de manifiestos estáticos",
                            "code": "ls -l /etc/kubernetes/manifests/ 2>/dev/null || \\\n  echo 'Revisar nodo master/control-plane'",
                            "desc": "En clústeres Kubeadm, los pods estáticos se definen en ficheros YAML en dicho directorio.",
                        },
                    ],
                    "gotcha": "Los pods del control plane gestionados como Static Pods son vigilados directamente por el kubelet local del master, no por un Deployment.",
                }
            },
            {
                "id": "ex-006-2",
                "number": "6.2",
                "title": "Verificación de la separación de cargas en nodos Worker",
                "objective": "Comprobar que las cargas de usuario no se programan por defecto en el nodo de control.",
                "statement": "Inspeccione los taints del nodo master/control-plane para verificar la existencia del taint `node-role.kubernetes.io/control-plane:NoSchedule`.",
                "constraints": "Utilice `kubectl get node` con formato jsonpath o describe.",
                "solution": {
                    "steps": [
                        {
                            "title": "Consulta de taints en nodos",
                            "code": "kubectl get nodes -o custom-columns=NODE:.metadata.name,TAINTS:.spec.taints",
                            "desc": "Muestra los taints aplicados a cada nodo.",
                        },
                        {
                            "title": "Filtrado del taint de control plane",
                            "code": "JP='{.items[*].spec.taints['\nJP+='?(@.key==\"node-role.kubernetes.io/control-plane\")].effect}'\nkubectl get nodes -o jsonpath=\"$JP\"",
                            "desc": "Devuelve 'NoSchedule' en el nodo master; el worker permanece sin taints.",
                        },
                    ],
                    "gotcha": "En un clúster de dos nodos desplegado con kubeadm, el nodo master/control-plane mantiene el taint `node-role.kubernetes.io/control-plane:NoSchedule` para evitar que cargas comunes compitan por recursos con los componentes críticos del plano de control.",
                }
            },
        ]
    },
    {
        "slide_num": 7,
        "slide_title": "Componentes del Control Plane en Detalle",
        "badge": "MÓDULO 01 • CONTROL PLANE",
        "module_name": "MÓDULO 01",
        "exercises": [
            {
                "id": "ex-007-1",
                "number": "7.1",
                "title": "Auditoría de eventos generados por el Controller Manager y Scheduler",
                "objective": "Observar la interacción asíncrona de los controladores a través de eventos en el API Server.",
                "statement": "Consulte los últimos 10 eventos ocurridos en el namespace `kube-system` ordenados cronológicamente por su marca de tiempo de creación.",
                "constraints": "Identifique eventos emitidos por `kubelet` y `default-scheduler`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Consulta y ordenación de eventos",
                            "code": "kubectl get events -n kube-system --sort-by='.metadata.creationTimestamp'",
                            "desc": "Lista cronológica de eventos del plano de control.",
                        },
                        {
                            "title": "Filtrado de emisores",
                            "code": "COLS='TIMESTAMP:.metadata.creationTimestamp,'\nCOLS+='SOURCE:.source.component,MESSAGE:.message'\nkubectl get events -n kube-system -o custom-columns=\"$COLS\" | tail -n 10",
                            "desc": "Muestra el componente que originó el evento.",
                        },
                    ],
                    "gotcha": "Los eventos de Kubernetes se almacenan en etcd con un TTL por defecto de solo 1 hora para evitar la saturación de la base de datos.",
                }
            },
            {
                "id": "ex-007-2",
                "number": "7.2",
                "title": "Inspección de Leases para latidos de nodos en kube-node-lease",
                "objective": "Entender cómo kubelet reporta su disponibilidad mediante el API de Coordinated Leases.",
                "statement": "Examine los objetos de tipo `Lease` en el namespace `kube-node-lease` y verifique la frecuencia de actualización del latido de cada nodo.",
                "constraints": "Debe existir un objeto Lease por cada nodo del clúster.",
                "solution": {
                    "steps": [
                        {
                            "title": "Listado de Leases de nodos",
                            "code": "kubectl get leases -n kube-node-lease",
                            "desc": "Muestra HOLDER, AGE y RENEW TIME de cada nodo.",
                        },
                        {
                            "title": "Detalle del Lease",
                            "code": "kubectl get lease -n kube-node-lease -o yaml | \\\n  grep -E 'renewTime|leaseDurationSeconds'",
                            "desc": "Muestra que el leaseDurationSeconds es habitualmente 40s y se renueva cada 10s.",
                        },
                    ],
                    "gotcha": "El uso de `kube-node-lease` redujo drásticamente la carga de escritura en etcd respecto a versiones antiguas donde se actualizaba el objeto Node completo.",
                }
            },
        ]
    },
    {
        "slide_num": 8,
        "slide_title": "etcd: Consenso Raft y Alta Disponibilidad",
        "badge": "MÓDULO 01 • CONTROL PLANE",
        "module_name": "MÓDULO 01",
        "exercises": [
            {
                "id": "ex-008-1",
                "number": "8.1",
                "title": "Inspección de flags y certificados mTLS de etcd",
                "objective": "Analizar la configuración de seguridad y almacenamiento del pod estático de etcd.",
                "statement": "Obtenga los argumentos de inicio del pod de etcd en `kube-system` y verifique las rutas del directorio de datos (`--data-dir`) y los certificados mTLS cliente/servidor.",
                "constraints": "Utilice `kubectl get pod -n kube-system` filtrando con `jsonpath` o `grep`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Consulta de argumentos del contenedor etcd",
                            "code": "JP='{.items[0].spec.containers[0].command}'\nkubectl get pod -n kube-system -l component=etcd -o jsonpath=\"$JP\"",
                            "desc": "Muestra todos los flags de ejecución de etcd.",
                        },
                        {
                            "title": "Extracción de rutas clave",
                            "code": "JP='{range .items[0].spec.containers[0].command[*]}{@}{\"\\n\"}{end}'\nkubectl get pod -n kube-system -l component=etcd -o jsonpath=\"$JP\" | \\\n  grep -E 'data-dir|cert-file|key-file'",
                            "desc": "Verifica data-dir=/var/lib/etcd y certificados TLS.",
                        },
                    ],
                    "gotcha": "etcd nunca debe comunicarse sin TLS mutual (mTLS); el kube-apiserver se autentica mediante certificados específicos para lectura y escritura.",
                }
            },
            {
                "id": "ex-008-2",
                "number": "8.2",
                "title": "Verificación del estado de salud del endpoint de etcd",
                "objective": "Comprobar la respuesta del health check de etcd a través de las sondas del pod.",
                "statement": "Examine la sonda de salud (`livenessProbe`) configurada en el pod de etcd para comprobar el endpoint HTTPS y puerto que utiliza para validar su supervivencia.",
                "constraints": "No requiere entrar al contenedor ni usar el binario etcdctl externo.",
                "solution": {
                    "steps": [
                        {
                            "title": "Consulta de la sonda de salud",
                            "code": "JP='{.items[0].spec.containers[0].livenessProbe}'\nkubectl get pod -n kube-system -l component=etcd -o jsonpath=\"$JP\"",
                            "desc": "Muestra la consulta HTTPGet al puerto 2381 en /health.",
                        },
                        {
                            "title": "Verificación de métricas en puerto 2381",
                            "code": "JP='{.items[0].spec.containers[0].ports}'\nkubectl get pod -n kube-system -l component=etcd -o jsonpath=\"$JP\"",
                            "desc": "El puerto 2381 está reservado para métricas y salud sin cifrar internamente.",
                        },
                    ],
                    "gotcha": "El puerto cliente de etcd para el apiserver es 2379 (con mTLS), mientras que el puerto 2380 es para la comunicación entre peers del cluster Raft.",
                }
            },
        ]
    },
    {
        "slide_num": 9,
        "slide_title": "Componentes del Worker Node",
        "badge": "MÓDULO 01 • PLANO DE DATOS",
        "module_name": "MÓDULO 01",
        "exercises": [
            {
                "id": "ex-009-1",
                "number": "9.1",
                "title": "Auditoría del DaemonSet de kube-proxy",
                "objective": "Verificar la presencia y modo de red del proxy de red en cada nodo worker.",
                "statement": "Compruebe el estado del DaemonSet `kube-proxy` en `kube-system` y verifique que el número de réplicas coincide con el número total de nodos.",
                "constraints": "Utilice `kubectl get daemonset -n kube-system`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Consulta de kube-proxy",
                            "code": "kubectl get ds kube-proxy -n kube-system",
                            "desc": "Comprueba DESIRED, CURRENT, READY, UP-TO-DATE y AVAILABLE.",
                        },
                        {
                            "title": "Inspección del ConfigMap de proxy",
                            "code": "kubectl get cm kube-proxy -n kube-system -o yaml | grep mode:",
                            "desc": "Muestra el modo configurado (habitualmente 'iptables' o 'ipvs').",
                        },
                    ],
                    "gotcha": "Si un nodo worker no tiene el pod de kube-proxy en estado Running, ese nodo no podrá encaminar peticiones a los Services ClusterIP del clúster.",
                }
            },
            {
                "id": "ex-009-2",
                "number": "9.2",
                "title": "Verificación de la comunicación del Kubelet con el API Server",
                "objective": "Comprobar que el kubelet puede autenticarse y renovar sus certificados de cliente.",
                "statement": "Inspeccione los certificados cliente de Kubelet ubicados en el nodo o revise el ConfigMap `kubelet-config` en `kube-system`.",
                "constraints": "Identifique la cadencia de rotación automática de certificados.",
                "solution": {
                    "steps": [
                        {
                            "title": "Consulta del ConfigMap de Kubelet",
                            "code": "kubectl get cm -n kube-system -o name | grep kubelet",
                            "desc": "Localiza el ConfigMap con la configuración de arranque de Kubelet.",
                        },
                        {
                            "title": "Extracción de configuración",
                            "code": "kubectl get cm kubelet-config -n kube-system -o yaml | \\\n  grep -E 'rotateCertificates|cgroupDriver'",
                            "desc": "Verifica que rotateCertificates es true y cgroupDriver es systemd.",
                        },
                    ],
                    "gotcha": "En Kubernetes moderno es obligatorio que containerd y kubelet utilicen el mismo gestor de cgroups (`systemd`), de lo contrario el nodo entrará en NotReady.",
                }
            },
        ]
    },
    {
        "slide_num": 10,
        "slide_title": "Flujo de una Petición: De kubectl al Pod en Ejecución",
        "badge": "MÓDULO 01 • FLUJO DE CONTROL",
        "module_name": "MÓDULO 01",
        "exercises": [
            {
                "id": "ex-010-1",
                "number": "10.1",
                "title": "Trazabilidad de peticiones HTTP con nivel de log v=8",
                "objective": "Observar el flujo HTTP REST real que envía kubectl al kube-apiserver.",
                "statement": "Ejecute un comando `kubectl run` en modo simulado en servidor (`--dry-run=server`) con nivel de detalle `-v=8` e inspeccione la cabecera HTTP de autorización y el payload JSON transmitido.",
                "constraints": "No debe persistir ningún recurso en el clúster.",
                "solution": {
                    "steps": [
                        {
                            "title": "Ejecución con traza HTTP en servidor",
                            "code": "kubectl run nginx-trace --image=nginx:alpine \\\n  --dry-run=server -v=8",
                            "desc": "Envía la petición HTTP POST real al apiserver sin persistirla en etcd, mostrando cabeceras y respuesta.",
                        },
                        {
                            "title": "Filtrado de la petición",
                            "code": "kubectl run nginx-trace --image=nginx:alpine \\\n  --dry-run=server -v=8 2>&1 | \\\n  grep -E 'Request Headers|Body:'",
                            "desc": "Aísla el payload JSON que viaja por TLS hacia el apiserver.",
                        },
                    ],
                    "gotcha": "`--dry-run=server` envía la petición HTTP real al kube-apiserver (autenticación, autorización y admission plugins) sin persistirla en etcd. El nivel `-v=8` expone tokens Bearer en claro en la terminal.",
                }
            },
            {
                "id": "ex-010-2",
                "number": "10.2",
                "title": "Observación de la asignación del Scheduler al nodo",
                "objective": "Verificar cómo el kube-scheduler rellena el campo spec.nodeName en el Pod.",
                "statement": "Lance un pod simple llamado `flow-test` con imagen `busybox` y comando `sleep 3600`. Compruebe los eventos del pod para identificar el momento exacto de la decisión del Scheduler.",
                "constraints": "Elimine el pod al finalizar la verificación.",
                "solution": {
                    "steps": [
                        {
                            "title": "Creación del pod",
                            "code": "kubectl run flow-test --image=busybox --restart=Never -- sleep 3600",
                            "desc": "Crea el pod y lo envía al apiserver.",
                        },
                        {
                            "title": "Inspección del evento Scheduled",
                            "code": "kubectl describe pod flow-test | grep -A 10 -E '^Events:'",
                            "desc": "Muestra 'Successfully assigned default/flow-test to <node>' firmado por default-scheduler.",
                        },
                        {
                            "title": "Limpieza del pod",
                            "code": "kubectl delete pod flow-test --now",
                            "desc": "Elimina el pod de prueba inmediatamente.",
                        },
                    ],
                    "gotcha": "Hasta que el scheduler no escribe el campo `nodeName` mediante una sub-recurso de binding, el kubelet del nodo ignora la existencia del pod.",
                }
            },
        ]
    },
    {
        "slide_num": 11,
        "slide_title": "Modelos de Red CNI (Container Network Interface)",
        "badge": "MÓDULO 01 • RED CNI",
        "module_name": "MÓDULO 01",
        "exercises": [
            {
                "id": "ex-011-1",
                "number": "11.1",
                "title": "Inspección de la configuración del plugin CNI en el host",
                "objective": "Verificar la presencia del archivo de configuración del CNI activo en /etc/cni/net.d/.",
                "statement": "Compruebe los archivos de configuración CNI en el sistema host o verifique qué plugin CNI está corriendo mediante los pods del DaemonSet de red.",
                "constraints": "Identifique el tipo de CNI instalado (ej. Calico, Flannel, Kindnet, Cilium).",
                "solution": {
                    "steps": [
                        {
                            "title": "Detección del DaemonSet de Flannel",
                            "code": "kubectl get ds -n kube-flannel",
                            "desc": "Muestra el DaemonSet kube-flannel-ds activo en los dos nodos del clúster.",
                        },
                        {
                            "title": "Inspección de configuración CNI",
                            "code": "kubectl get cm -n kube-flannel",
                            "desc": "Muestra el ConfigMap kube-flannel-cfg con los parámetros de red y subred.",
                        },
                    ],
                    "gotcha": "Flannel instala su DaemonSet en el namespace dedicado `kube-flannel` y escribe la configuración en `/etc/cni/net.d/10-flannel.conflist` en cada nodo Ubuntu 22.04 del clúster.",
                }
            },
            {
                "id": "ex-011-2",
                "number": "11.2",
                "title": "Validación de la conectividad plana Pod-to-Pod",
                "objective": "Comprobar el principio fundacional de K8s: todo Pod se comunica con cualquier otro Pod sin NAT.",
                "statement": "Despliegue un pod receptor `target-cni` con Nginx y un pod cliente `tester-cni` con Alpine. Realice un `curl` o `wget` desde el cliente hacia la IP directa del pod receptor.",
                "constraints": "La comunicación debe ser exitosa a nivel de capa 3.",
                "solution": {
                    "steps": [
                        {
                            "title": "Despliegue del pod receptor",
                            "code": "kubectl run target-cni --image=nginx:alpine --restart=Never",
                            "desc": "Crea el servidor web receptor.",
                        },
                        {
                            "title": "Obtención de IP del receptor",
                            "code": "TARGET_IP=$(kubectl get pod target-cni -o jsonpath='{.status.podIP}') && \\\n  echo $TARGET_IP",
                            "desc": "Extrae la IP asignada por el CNI.",
                        },
                        {
                            "title": "Test de conectividad directa",
                            "code": "kubectl run tester-cni --rm -it --image=curlimages/curl --restart=Never \\\n-- curl -s -m 5 http://$TARGET_IP",
                            "desc": "Verifica que el pod cliente puede alcanzar al receptor directamente.",
                        },
                        {
                            "title": "Limpieza",
                            "code": "kubectl delete pod target-cni --now",
                            "desc": "Elimina el pod receptor.",
                        },
                    ],
                    "gotcha": "Si la prueba falla entre nodos distintos pero funciona en el mismo nodo, verifique que los puertos de encapsulación VXLAN (puerto UDP 8472 o 4789) no estén bloqueados por el firewall.",
                }
            },
        ]
    },
    {
        "slide_num": 12,
        "slide_title": "Comparativa de CNI: Calico vs Flannel",
        "badge": "MÓDULO 01 • CNI",
        "module_name": "MÓDULO 01",
        "exercises": [
            {
                "id": "ex-012-1",
                "number": "12.1",
                "title": "Inspección del PodCIDR asignado por nodo",
                "objective": "Comprobar el rango de subred asignado a cada nodo worker para direccionamiento de pods.",
                "statement": "Consulte los rangos `podCIDR` asignados a cada nodo del clúster comprobando que pertenecen a la misma superred definida en `cluster-cidr`.",
                "constraints": "Utilice `kubectl get nodes` con salida personalizada o jsonpath.",
                "solution": {
                    "steps": [
                        {
                            "title": "Extracción de rangos PodCIDR",
                            "code": "COLS='NODE:.metadata.name,POD_CIDR:.spec.podCIDR,POD_CIDRS:.spec.podCIDRs'\nkubectl get nodes -o custom-columns=\"$COLS\"",
                            "desc": "Lista la subred (típicamente /24) entregada a cada nodo.",
                        },
                        {
                            "title": "Comprobación de solapamiento",
                            "code": "kubectl get nodes -o jsonpath='{.items[*].spec.podCIDR}'",
                            "desc": "Verifica que no existen subredes duplicadas entre nodos.",
                        },
                    ],
                    "gotcha": "Si dos nodos reciben el mismo podCIDR debido a un fallo en el controlador de nodos, se producirán caídas de red masivas por conflicto de IP.",
                }
            },
            {
                "id": "ex-012-2",
                "number": "12.2",
                "title": "Verificación de soporte para Network Policies",
                "objective": "Identificar si el CNI desplegado implementa el estándar de políticas de red de K8s.",
                "statement": "Compruebe si el CNI del clúster soporta `NetworkPolicy` inspeccionando las CRDs o componentes daemon (Calico soporta filtrado eBPF/iptables, mientras que Flannel puro requiere Canal).",
                "constraints": "Liste las definiciones de recursos personalizadas instaladas en el clúster.",
                "solution": {
                    "steps": [
                        {
                            "title": "Búsqueda de CRDs de políticas",
                            "code": "kubectl get crd | grep -E 'networkpolicies|calico|cilium' || \\\n  echo 'Sin CRDs de políticas avanzadas (esperado con Flannel)'",
                            "desc": "Muestra si hay controladores avanzados de políticas.",
                        },
                        {
                            "title": "Inspección de pods de Flannel",
                            "code": "kubectl get pods -n kube-flannel -o wide",
                            "desc": "Muestra los pods de Flannel activos en el nodo master y en el worker.",
                        },
                    ],
                    "gotcha": "Flannel proporciona conectividad overlay VXLAN básica pero no implementa filtrado de `NetworkPolicy`. Las NetworkPolicies creadas se persistirán en etcd pero no aislarán tráfico sin un controlador como Calico o Cilium.",
                }
            },
        ]
    },
    {
        "slide_num": 13,
        "slide_title": "Instalación con Kubeadm en VirtualBox: Prerrequisitos",
        "badge": "MÓDULO 01 • INSTALACIÓN",
        "module_name": "MÓDULO 01",
        "exercises": [
            {
                "id": "ex-013-1",
                "number": "13.1",
                "title": "Verificación de desactivación de memoria Swap",
                "objective": "Asegurar que la memoria de intercambio esté completamente inhabilitada en el host Linux.",
                "statement": "Compruebe mediante comandos de Linux que el swap tiene tamaño 0 tanto en memoria activa como en el fichero de montaje persistente `/etc/fstab`.",
                "constraints": "Kubelet fallará al arrancar si detecta swap habilitado sin flags especiales.",
                "solution": {
                    "steps": [
                        {
                            "title": "Comprobación en memoria activa",
                            "code": "free -m | grep -i swap",
                            "desc": "La columna Total, Used y Free debe mostrar '0'.",
                        },
                        {
                            "title": "Comprobación de persistencia en fstab",
                            "code": "grep -i swap /etc/fstab || echo 'Swap no configurado en /etc/fstab'",
                            "desc": "Cualquier entrada de swap debe estar comentada con #.",
                        },
                    ],
                    "gotcha": "A partir de Kubernetes v1.28 existe soporte experimental para swap (`failSwapOn: false`), pero para exámenes CKA y producción estándar debe permanecer desactivado.",
                }
            },
            {
                "id": "ex-013-2",
                "number": "13.2",
                "title": "Validación de módulos de kernel overlay y br_netfilter",
                "objective": "Comprobar que el kernel de Linux puede realizar bridging y filtrado iptables de paquetes de contenedores.",
                "statement": "Verifique que los módulos `overlay` y `br_netfilter` están cargados en el kernel y que los parámetros sysctl de reenvío IPv4 están fijados a 1.",
                "constraints": "Los valores de `net.bridge.bridge-nf-call-iptables` y `net.ipv4.ip_forward` deben ser 1.",
                "solution": {
                    "steps": [
                        {
                            "title": "Comprobación de módulos cargados",
                            "code": "lsmod | grep -E 'overlay|br_netfilter'",
                            "desc": "Confirma que ambos módulos están en el kernel de Linux.",
                        },
                        {
                            "title": "Validación de sysctl",
                            "code": "sysctl net.bridge.bridge-nf-call-iptables net.ipv4.ip_forward",
                            "desc": "Ambos parámetros deben devolver '= 1'.",
                        },
                    ],
                    "gotcha": "Si `net.bridge.bridge-nf-call-iptables` no es 1, los paquetes enrutados por puentes de red de contenedores no pasarán por las reglas iptables de los Services.",
                }
            },
        ]
    },
    {
        "slide_num": 14,
        "slide_title": "Inicialización del Clúster: kubeadm init y join",
        "badge": "MÓDULO 01 • INSTALACIÓN",
        "module_name": "MÓDULO 01",
        "exercises": [
            {
                "id": "ex-014-1",
                "number": "14.1",
                "title": "Inspección del ConfigMap de cluster-info y kubeadm-config",
                "objective": "Examinar los parámetros de configuración iniciales almacenados por kubeadm en el clúster.",
                "statement": "Extraiga la versión de Kubernetes y el rango de subred `podSubnet` configurados en el ConfigMap `kubeadm-config` del namespace `kube-system`.",
                "constraints": "Utilice `kubectl get cm` con formato YAML.",
                "solution": {
                    "steps": [
                        {
                            "title": "Lectura de kubeadm-config",
                            "code": "kubectl get cm kubeadm-config -n kube-system -o yaml | \\\n  grep -E 'podSubnet|kubernetesVersion|dns'",
                            "desc": "Muestra los parámetros declarativos de la instalación.",
                        },
                        {
                            "title": "Inspección de cluster-info público",
                            "code": "kubectl get cm cluster-info -n kube-public -o yaml",
                            "desc": "ConfigMap público que usan los nodos worker durante el join para obtener el CA cert hash.",
                        },
                    ],
                    "gotcha": "El ConfigMap en `kube-public` es uno de los pocos recursos accesibles por usuarios no autenticados para permitir el bootstrap inicial de nodos.",
                }
            },
            {
                "id": "ex-014-2",
                "number": "14.2",
                "title": "Gestión de tokens de bootstrap con kubeadm",
                "objective": "Aprender a listar y generar nuevos tokens de unión para incorporar nodos worker.",
                "statement": "Ejecute el comando para listar los tokens de unión activos en el nodo de control y genere un nuevo comando completo de `join` con su token y hash del certificado CA.",
                "constraints": "Requiere privilegios de root o sudo en el nodo de control.",
                "solution": {
                    "steps": [
                        {
                            "title": "Listado de tokens",
                            "code": "sudo kubeadm token list 2>/dev/null || echo 'Ejecutar en nodo con kubeadm'",
                            "desc": "Lista tokens activos con su TTL (típicamente 24h).",
                        },
                        {
                            "title": "Generación de nuevo comando de join",
                            "code": "sudo kubeadm token create --print-join-command 2>/dev/null || \\\n  echo 'kubeadm join <control-plane-ip>:6443 --token <token> ...'",
                            "desc": "Imprime el comando listo para pegar en el worker.",
                        },
                    ],
                    "gotcha": "Los tokens de kubeadm expiran a las 24 horas por seguridad. Si un worker se apaga y tarda días en arrancar, el token previo ya no servirá para nuevos uniones.",
                }
            },
        ]
    },
    {
        "slide_num": 15,
        "slide_title": "Gestión de Contextos y Accesos con Kubeconfig",
        "badge": "MÓDULO 01 • HERRAMIENTAS",
        "module_name": "MÓDULO 01",
        "exercises": [
            {
                "id": "ex-015-1",
                "number": "15.1",
                "title": "Visualización segura y desglosada de Kubeconfig",
                "objective": "Examinar la estructura de clusters, users y contexts sin exponer claves privadas.",
                "statement": "Visualice la configuración activa de Kubeconfig utilizando `--minify` y suprimiendo los datos binarios de certificados con el flag adecuado.",
                "constraints": "No debe imprimir certificados en base64 extensos.",
                "solution": {
                    "steps": [
                        {
                            "title": "Consulta minificada",
                            "code": "kubectl config view --minify",
                            "desc": "Reduce la salida únicamente al cluster, user y context activos.",
                        },
                        {
                            "title": "Ocultación de certificados",
                            "code": "kubectl config view --minify --raw=false",
                            "desc": "Reemplaza los certificados extensos con 'DATA+OMITTED'.",
                        },
                    ],
                    "gotcha": "El comando `kubectl config view --raw` muestra los certificados cliente decodificados; use este flag con precaución para evitar filtraciones.",
                }
            },
            {
                "id": "ex-015-2",
                "number": "15.2",
                "title": "Creación y conmutación de un nuevo Contexto de trabajo",
                "objective": "Dominar la alternancia ágil entre entornos y namespaces mediante contextos de kubectl.",
                "statement": "Cree un nuevo contexto llamado `ctx-admin-lab` reutilizando el cluster y usuario actuales pero fijando el namespace `kube-system`. Conmute a dicho contexto y verifíquelo.",
                "constraints": "Devuelva el contexto original al terminar.",
                "solution": {
                    "steps": [
                        {
                            "title": "Identificación de cluster y usuario activos",
                            "code": "CLUSTER=$(kubectl config view --minify -o \\\n    jsonpath='{.contexts[0].context.cluster}') && \\\n  USER=$(kubectl config view --minify -o \\\n      jsonpath='{.contexts[0].context.user}')",
                            "desc": "Obtiene los nombres identificadores actuales.",
                        },
                        {
                            "title": "Creación del nuevo contexto",
                            "code": "kubectl config set-context ctx-admin-lab --cluster=$CLUSTER --user=$USER \\\n  --namespace=kube-system",
                            "desc": "Registra el nuevo contexto apuntando a kube-system.",
                        },
                        {
                            "title": "Conmutación y verificación",
                            "code": "kubectl config use-context ctx-admin-lab && kubectl config current-context",
                            "desc": "Cambia el contexto activo.",
                        },
                        {
                            "title": "Restauración del contexto previo",
                            "code": "kubectl config use-context - 2>/dev/null || \\\n  kubectl config use-context $CLUSTER",
                            "desc": "Restaura el contexto de trabajo inicial.",
                        },
                    ],
                    "gotcha": "Herramientas de ecosistema como `kubectx` y `kubens` automatizan esta tarea, pero en el examen CKA oficial solo dispondrá de la CLI nativa de kubectl.",
                }
            },
        ]
    },
]
