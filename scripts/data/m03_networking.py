#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Data module for MÓDULO 03: Módulo 3: Redes Avanzadas y Exposición de Servicios"""

MODULE_INFO = {
    "id": "m03",
    "name": "MÓDULO 03",
    "title": "Módulo 3: Redes Avanzadas y Exposición de Servicios",
    "color": "#059669",
}

SLIDES_DATA = [
    {
        "slide_num": 27,
        "slide_title": "Redes Avanzadas y Servicios",
        "badge": "MÓDULO 03 • REDES Y EXPOSICIÓN",
        "module_name": "MÓDULO 03",
        "exercises": [
            {
                "id": "ex-027-1",
                "number": "27.1",
                "title": "Aprovisionamiento del espacio de nombres para redes",
                "objective": "Crear y etiquetar el namespace para aislar las prácticas de servicios e ingress.",
                "statement": "Cree el namespace `modulo-redes` con la etiqueta `módulo=redes-avanzadas` y configúrelo como contexto de trabajo.",
                "constraints": "Utilice `kubectl` para crear y configurar el namespace de forma idempotente.",
                "solution": {
                    "steps": [
                        {
                            "title": "Creación del namespace",
                            "code": "kubectl create namespace modulo-redes --dry-run=client -o yaml | \\\n  kubectl apply -f -",
                            "desc": "Crea el namespace.",
                        },
                        {
                            "title": "Configuración del contexto",
                            "code": "kubectl config set-context --current --namespace=modulo-redes",
                            "desc": "Fija el namespace activo.",
                        },
                    ],
                    "gotcha": "Configurar el contexto de antemano evita tener que añadir `-n modulo-redes` en cada comando de prueba.",
                }
            },
            {
                "id": "ex-027-2",
                "number": "27.2",
                "title": "Despliegue de un Pod cliente de utilidades de red",
                "objective": "Disponer de un pod interactivo con herramientas de red (curl, dig, nslookup) para tests L4 y L7.",
                "statement": "Despliegue un pod permanente llamado `net-tools` con imagen `curlimages/curl` ejecutando un bucle infinito en `modulo-redes`.",
                "constraints": "Debe permanecer en ejecución sin cerrarse.",
                "solution": {
                    "steps": [
                        {
                            "title": "Despliegue de pod de red",
                            "code": "kubectl run net-tools --image=curlimages/curl -n modulo-redes --command \\\n-- sh -c 'sleep 36000'",
                            "desc": "Lanza el contenedor con herramientas curl.",
                        },
                        {
                            "title": "Verificación de conectividad local",
                            "code": "kubectl exec -it net-tools -n modulo-redes -- curl --version | head -n 1",
                            "desc": "Confirma que el binario curl está operativo.",
                        },
                    ],
                    "gotcha": "Imágenes ligeras como `curlimages/curl` son ideales para depuración porque reducen la superficie de ataque y el tiempo de descarga.",
                }
            },
        ]
    },
    {
        "slide_num": 28,
        "slide_title": "La Necesidad del Service: Abstracción de IPs Efímeras",
        "badge": "MÓDULO 03 • SERVICIOS",
        "module_name": "MÓDULO 03",
        "exercises": [
            {
                "id": "ex-028-1",
                "number": "28.1",
                "title": "Demostración de la volatilidad de las IPs de Pod",
                "objective": "Comprobar que al destruir y recrear un pod su dirección IP cambia indefectiblemente.",
                "statement": "Despliegue un Deployment de 2 réplicas de Nginx llamado `backend-api`. Elimine uno de los pods y verifique que el pod sustituto recibe una IP distinta.",
                "constraints": "Anote las IPs antes y después del borrado.",
                "solution": {
                    "steps": [
                        {
                            "title": "Creación del backend",
                            "code": "kubectl create deployment backend-api --image=nginx:alpine --replicas=2 \\\n-n modulo-redes",
                            "desc": "Crea 2 réplicas.",
                        },
                        {
                            "title": "Registro de IPs iniciales",
                            "code": "COLS='NAME:.metadata.name,IP:.status.podIP'\nkubectl get pods -n modulo-redes -l app=backend-api -o \\\n  custom-columns=\"$COLS\"",
                            "desc": "Anota las IPs de los pods.",
                        },
                        {
                            "title": "Eliminación de un pod",
                            "code": "POD_TO_DELETE=$(kubectl get pods -n modulo-redes -l app=backend-api -o \\\n    jsonpath='{.items[0].metadata.name}') && \\\n  kubectl delete pod $POD_TO_DELETE -n modulo-redes",
                            "desc": "Elimina el primer pod.",
                        },
                        {
                            "title": "Comprobación de la nueva IP",
                            "code": "COLS='NAME:.metadata.name,IP:.status.podIP'\nkubectl get pods -n modulo-redes -l app=backend-api -o \\\n  custom-columns=\"$COLS\"",
                            "desc": "Demuestra que la nueva réplica tiene otra IP.",
                        },
                    ],
                    "gotcha": "Nunca configure aplicaciones cliente apuntando directamente a IPs de Pods; cualquier reinicio de nodo o escalado romperá la conectividad.",
                }
            },
            {
                "id": "ex-028-2",
                "number": "28.2",
                "title": "Creación de un Service ClusterIP como punto de entrada estable",
                "objective": "Asignar una IP virtual inmutable que balancee tráfico automáticamente entre las réplicas.",
                "statement": "Exponga el deployment `backend-api` creando un servicio de tipo ClusterIP llamado `svc-backend` en el puerto 80 con targetPort 80.",
                "constraints": "Utilice `kubectl expose` de forma imperativa.",
                "solution": {
                    "steps": [
                        {
                            "title": "Exposición del Deployment",
                            "code": "kubectl expose deployment backend-api --name=svc-backend --port=80 \\\n--target-port=80 -n modulo-redes",
                            "desc": "Crea el ClusterIP.",
                        },
                        {
                            "title": "Comprobación de IP virtual y Endpoints",
                            "code": "kubectl get svc svc-backend -n modulo-redes",
                            "desc": "Muestra la CLUSTER-IP fija asignada.",
                        },
                        {
                            "title": "Verificación de Endpoints asociados",
                            "code": "kubectl get endpoints svc-backend -n modulo-redes",
                            "desc": "Muestra las 2 IPs de los pods vinculadas al servicio.",
                        },
                    ],
                    "gotcha": "La IP de un ClusterIP se asigna desde el rango `service-cluster-ip-range` y no responde a paquetes ICMP (ping); solo responde a peticiones TCP/UDP en sus puertos configurados.",
                }
            },
        ]
    },
    {
        "slide_num": 29,
        "slide_title": "Modos de Operación de Kube-Proxy: iptables vs IPVS",
        "badge": "MÓDULO 03 • KUBE-PROXY",
        "module_name": "MÓDULO 03",
        "exercises": [
            {
                "id": "ex-029-1",
                "number": "29.1",
                "title": "Inspección de EndpointSlices generados automáticamente",
                "objective": "Examinar la evolución de escalabilidad sobre los antiguos objetos Endpoints monolíticos.",
                "statement": "Consulte los recursos `EndpointSlice` en `modulo-redes` y verifique cómo Kubernetes empaqueta las IPs, puertos y condiciones de disponibilidad.",
                "constraints": "Utilice `kubectl get endpointslices`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Listado de EndpointSlices",
                            "code": "kubectl get endpointslices -n modulo-redes -l \\\n  kubernetes.io/service-name=svc-backend",
                            "desc": "Localiza el slice del servicio backend.",
                        },
                        {
                            "title": "Inspección detallada de endpoints",
                            "code": "kubectl get endpointslices -n modulo-redes -l \\\nkubernetes.io/service-name=svc-backend -o yaml | \\\n  grep -A 4 -E 'addresses:|conditions:'",
                            "desc": "Muestra addresses y ready: true.",
                        },
                    ],
                    "gotcha": "EndpointSlices escala hasta miles de endpoints dividiéndolos en fragmentos de máximo 100 endpoints por slice, evitando escrituras masivas en etcd.",
                }
            },
            {
                "id": "ex-029-2",
                "number": "29.2",
                "title": "Verificación del modo de proxy en el clúster",
                "objective": "Identificar si kube-proxy opera en modo iptables o IPVS.",
                "statement": "Consulte los logs de uno de los pods de `kube-proxy` en `kube-system` para verificar la cadena de inicio del motor de proxy de red.",
                "constraints": "Filtre por la palabra clave `Using` en los logs.",
                "solution": {
                    "steps": [
                        {
                            "title": "Consulta de logs de kube-proxy",
                            "code": "kubectl logs -n kube-system -l k8s-app=kube-proxy --tail=50 | \\\n  grep -iE 'using iptables|using ipvs|proxy mode'",
                            "desc": "Muestra el modo de operación del proxy de red.",
                        },
                        {
                            "title": "Comprobación en el ConfigMap",
                            "code": "kubectl get cm kube-proxy -n kube-system -o yaml | grep 'mode:'",
                            "desc": "Muestra el valor fijado en la configuración declarativa.",
                        },
                    ],
                    "gotcha": "El modo IPVS ofrece una complejidad de enrutamiento O(1) basada en hash tables de Linux, ideal para clústeres con más de 1.000 servicios donde iptables (O(N)) degrada el kernel.",
                }
            },
        ]
    },
    {
        "slide_num": 30,
        "slide_title": "Topología de Red: De la Petición Externa al Pod",
        "badge": "MÓDULO 03 • ARQUITECTURA DE RED",
        "module_name": "MÓDULO 03",
        "exercises": [
            {
                "id": "ex-030-1",
                "number": "30.1",
                "title": "Validación de balanceo interno desde cliente a ClusterIP",
                "objective": "Verificar la distribución de peticiones L4 entre los pods backend.",
                "statement": "Ejecute 6 peticiones consecutivas con `curl` desde el pod `net-tools` hacia el servicio `http://svc-backend` comprobando que el tráfico alcanza a las réplicas.",
                "constraints": "Debe obtener respuestas HTTP 200.",
                "solution": {
                    "steps": [
                        {
                            "title": "Ejecución de peticiones en bucle",
                            "code": "kubectl exec -it net-tools -n modulo-redes -- sh -c 'for i in $(seq 1 \\\n6); do curl -s -o /dev/null -w \"HTTP %{http_code}\\n\" http://svc-backend; \\\n  done'",
                            "desc": "Envía 6 peticiones HTTP al servicio.",
                        },
                        {
                            "title": "Verificación de logs en las réplicas",
                            "code": "kubectl logs -l app=backend-api -n modulo-redes --tail=10 | grep 'GET /'",
                            "desc": "Muestra las líneas de acceso repartidas entre los pods backend.",
                        },
                    ],
                    "gotcha": "Kube-proxy en modo iptables realiza balanceo pseudoaleatorio probabilístico (módulo statistic con mode random).",
                }
            },
            {
                "id": "ex-030-2",
                "number": "30.2",
                "title": "Configuración de externalTrafficPolicy: Local para preservar la IP cliente",
                "objective": "Evitar el doble salto (SNAT) y conservar la dirección IP de origen de los clientes externos.",
                "statement": "Examine la diferencia teórica y configure un servicio de tipo NodePort con `externalTrafficPolicy: Local` en lugar de `Cluster`.",
                "constraints": "El campo `spec.externalTrafficPolicy` debe quedar fijado a `Local`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Creación de servicio con política Local",
                            "code": "cat << 'INNER_EOF' | kubectl apply -f -\napiVersion: v1\nkind: Service\nmetadata:\n  name: svc-local-traffic\n  namespace: modulo-redes\nspec:\n  type: NodePort\n  externalTrafficPolicy: Local\n  selector:\n    app: backend-api\n  ports:\n  - port: 80\n    targetPort: 80\n    nodePort: 30080\nINNER_EOF",
                            "desc": "Crea el servicio NodePort con externalTrafficPolicy: Local.",
                        },
                        {
                            "title": "Verificación de política",
                            "code": "JP='{.spec.externalTrafficPolicy}'\nkubectl get svc svc-local-traffic -n modulo-redes -o jsonpath=\"$JP\"",
                            "desc": "Debe devolver 'Local'.",
                        },
                    ],
                    "gotcha": "Con `externalTrafficPolicy: Local`, si un cliente externo envía tráfico a un nodo que no aloja ningún pod del servicio, el paquete es descartado (drop) en lugar de ser redirigido.",
                }
            },
        ]
    },
    {
        "slide_num": 31,
        "slide_title": "Tipos de Servicios en Kubernetes",
        "badge": "MÓDULO 03 • TIPOS DE SERVICIO",
        "module_name": "MÓDULO 03",
        "exercises": [
            {
                "id": "ex-031-1",
                "number": "31.1",
                "title": "Creación de un Servicio de tipo ExternalName para base de datos externa",
                "objective": "Encaminar tráfico interno de Kubernetes hacia un CNAME DNS externo sin usar proxys.",
                "statement": "Cree un Service de tipo `ExternalName` llamado `db-legacy` que redirija las consultas internas a `database.corporativa.internal`.",
                "constraints": "No debe tener selectores ni generar endpoints en el clúster.",
                "solution": {
                    "steps": [
                        {
                            "title": "Creación del ExternalName",
                            "code": "kubectl create service externalname db-legacy --external-name \\\ndatabase.corporativa.internal -n modulo-redes",
                            "desc": "Crea el servicio de redirección CNAME.",
                        },
                        {
                            "title": "Inspección de tipo y destino",
                            "code": "kubectl get svc db-legacy -n modulo-redes -o wide",
                            "desc": "Muestra TYPE=ExternalName y EXTERNAL-IP=database.corporativa.internal.",
                        },
                    ],
                    "gotcha": "ExternalName opera estrictamente a nivel de DNS CoreDNS devolviendo un registro CNAME; no interviene kube-proxy ni se reserva ninguna IP virtual.",
                }
            },
            {
                "id": "ex-031-2",
                "number": "31.2",
                "title": "Comparativa de rangos de puertos entre NodePort y ClusterIP",
                "objective": "Comprobar la reserva de puertos de nodo en el rango estándar 30000-32767.",
                "statement": "Intente crear un servicio de tipo `NodePort` forzando un puerto fuera de rango (ej. nodePort: 8080) y analice el error de validación del apiserver.",
                "constraints": "Compruebe el mensaje de error `provided port is not in the valid range`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Intento con puerto fuera de rango",
                            "code": "cat << 'INNER_EOF' | kubectl apply -f - 2>&1 | \\\n  grep -E 'provided port is not in the valid range|The Service'\napiVersion: v1\nkind: Service\nmetadata:\n  name: svc-invalid-port\n  namespace: modulo-redes\nspec:\n  type: NodePort\n  selector:\n    app: backend-api\n  ports:\n  - port: 80\n    nodePort: 8080\nINNER_EOF",
                            "desc": "Demuestra el rechazo por parte del Admission Controller del apiserver.",
                        },
                        {
                            "title": "Explicación del rango",
                            "code": "echo 'El rango por defecto fijado en --service-node-port-range es'\necho '  30000-32767'",
                            "desc": "Documenta la restricción de arquitectura.",
                        },
                    ],
                    "gotcha": "El rango 30000-32767 evita colisionar con los puertos efímeros de clientes de Linux ni con puertos de servicios estándar de sistema (como SSH o HTTP).",
                }
            },
        ]
    },
    {
        "slide_num": 32,
        "slide_title": "Service ClusterIP y NodePort en la Práctica",
        "badge": "MÓDULO 03 • MANIFIESTOS",
        "module_name": "MÓDULO 03",
        "exercises": [
            {
                "id": "ex-032-1",
                "number": "32.1",
                "title": "Conversión dinámica de un Service de ClusterIP a NodePort",
                "objective": "Modificar el tipo de servicio en caliente sin interrumpir las conexiones existentes.",
                "statement": "Convierta el servicio `svc-backend` de `ClusterIP` a `NodePort` mediante `kubectl patch` y compruebe el puerto asignado dinámicamente en el rango 30000-32767.",
                "constraints": "No elimine ni vuelva a crear el servicio.",
                "solution": {
                    "steps": [
                        {
                            "title": "Parcheo a tipo NodePort",
                            "code": "PATCH='{\"spec\":{\"type\":\"NodePort\"}}'\nkubectl patch svc svc-backend -n modulo-redes -p \"$PATCH\"",
                            "desc": "Actualiza el tipo de servicio en vivo.",
                        },
                        {
                            "title": "Obtención del NodePort asignado",
                            "code": "NODE_PORT=$(kubectl get svc svc-backend -n modulo-redes -o \\\n    jsonpath='{.spec.ports[0].nodePort}') && \\\n  echo \"NodePort asignado: $NODE_PORT\"",
                            "desc": "Muestra el puerto dinámico asignado.",
                        },
                    ],
                    "gotcha": "Al convertir un ClusterIP a NodePort, la IP virtual original de ClusterIP se mantiene intacta; simplemente se añade la escucha en todos los nodos en el puerto asignado.",
                }
            },
            {
                "id": "ex-032-2",
                "number": "32.2",
                "title": "Verificación del acceso externo mediante la IP del Nodo y NodePort",
                "objective": "Probar el acceso al servicio desde el exterior del clúster a través de cualquier nodo.",
                "statement": "Identifique la IP interna de uno de sus nodos worker y realice una petición HTTP al puerto `NodePort` verificado en el ejercicio anterior.",
                "constraints": "Debe recibir la página de bienvenida de Nginx.",
                "solution": {
                    "steps": [
                        {
                            "title": "Obtención de la IP del nodo",
                            "code": "JP='{.items[0].status.addresses[?(@.type==\"InternalIP\")].address}'\nNODE_IP=$(kubectl get nodes -o jsonpath=\"$JP\") && \\\n  echo \"Probando en http://$NODE_IP:$NODE_PORT\"",
                            "desc": "Obtiene la IP interna de un nodo del clúster.",
                        },
                        {
                            "title": "Petición HTTP a través del NodePort",
                            "code": "curl -s -I -m 5 http://$NODE_IP:$NODE_PORT | head -n 1",
                            "desc": "Debe responder 'HTTP/1.1 200 OK'.",
                        },
                    ],
                    "gotcha": "NodePort abre el puerto en TODOS los nodos del clúster (incluso en nodos donde no corre ningún pod del servicio), redirigiendo el tráfico internamente.",
                }
            },
        ]
    },
    {
        "slide_num": 33,
        "slide_title": "LoadBalancer en Cloud y On-Premise (MetalLB)",
        "badge": "MÓDULO 03 • LOAD BALANCER",
        "module_name": "MÓDULO 03",
        "exercises": [
            {
                "id": "ex-033-1",
                "number": "33.1",
                "title": "Observación del estado Pending en clústeres On-Premise sin Cloud Controller",
                "objective": "Comprender por qué un LoadBalancer queda en estado <pending> en entornos locales.",
                "statement": "Cree un servicio de tipo LoadBalancer llamado `svc-lb-test` en `modulo-redes` y verifique que la columna `EXTERNAL-IP` se queda permanentemente en `<pending>` si no hay un MetalLB o proveedor cloud configurado.",
                "constraints": "Analice los eventos del servicio con `kubectl describe svc`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Creación del servicio LoadBalancer",
                            "code": "kubectl expose deployment backend-api --name=svc-lb-test \\\n--type=LoadBalancer --port=80 -n modulo-redes",
                            "desc": "Crea el servicio.",
                        },
                        {
                            "title": "Inspección de EXTERNAL-IP",
                            "code": "kubectl get svc svc-lb-test -n modulo-redes",
                            "desc": "Muestra EXTERNAL-IP: <pending>.",
                        },
                        {
                            "title": "Limpieza",
                            "code": "kubectl delete svc svc-lb-test -n modulo-redes",
                            "desc": "Elimina el servicio de prueba.",
                        },
                    ],
                    "gotcha": "En bare-metal o VirtualBox se requiere instalar MetalLB (en modo Layer 2 ARP o BGP) para que asigne IPs externas reales desde un pool definido.",
                }
            },
            {
                "id": "ex-033-2",
                "number": "33.2",
                "title": "Simulación de IP Externa fija mediante externalIPs",
                "objective": "Aprender a vincular una IP estática de host a un servicio sin necesidad de proveedor cloud.",
                "statement": "Configure el servicio `svc-backend` para que escuche en una IP estática ficticia mediante el campo `spec.externalIPs`.",
                "constraints": "Compruebe que el servicio refleja dicha IP en la columna EXTERNAL-IP.",
                "solution": {
                    "steps": [
                        {
                            "title": "Asignación de externalIPs",
                            "code": "PATCH='{\"spec\":{\"externalIPs\":[\"192.168.1.250\"]}}'\nkubectl patch svc svc-backend -n modulo-redes -p \"$PATCH\"",
                            "desc": "Inyecta la IP externa en la tabla de rutas de kube-proxy.",
                        },
                        {
                            "title": "Comprobación de listado",
                            "code": "kubectl get svc svc-backend -n modulo-redes",
                            "desc": "EXTERNAL-IP muestra ahora 192.168.1.250.",
                        },
                    ],
                    "gotcha": "Cuidado con `externalIPs`: si no se restringe mediante admission controllers (como Gatekeeper), cualquier desarrollador podría interceptar tráfico hacia IPs de la red corporativa.",
                }
            },
        ]
    },
    {
        "slide_num": 34,
        "slide_title": "Ingress Controller: Enrutamiento L7 y Dominios",
        "badge": "MÓDULO 03 • INGRESS",
        "module_name": "MÓDULO 03",
        "exercises": [
            {
                "id": "ex-034-1",
                "number": "34.1",
                "title": "Verificación del controlador de Ingress instalado en el clúster",
                "objective": "Identificar qué controlador L7 gestiona las reglas de enrutamiento (ej. Ingress-NGINX o Traefik).",
                "statement": "Busque los pods del Ingress Controller en el clúster e inspeccione si existe alguna clase IngressClass configurada.",
                "constraints": "Revise namespaces comunes como `ingress-nginx` o `kube-system`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Localización del pod del ingress controller",
                            "code": "kubectl get pods -A | grep -iE 'ingress|traefik' || \\\n  echo 'Sin Ingress Controller instalado en el clúster'",
                            "desc": "Muestra si hay pods controladores activos o reporta su ausencia.",
                        },
                        {
                            "title": "Inspección de las clases de Ingress",
                            "code": "kubectl get ingressclass 2>/dev/null || \\\n  echo 'Sin IngressClass registrada en el clúster'",
                            "desc": "Lista las clases disponibles o informa de su inexistencia.",
                        },
                    ],
                    "gotcha": "Nota de entorno: Este clúster kubeadm de prácticas no incluye Ingress Controller preinstalado. Crear objetos Ingress persiste la configuración en etcd, pero las peticiones HTTP externas no se enrutarán hasta desplegar un ingress controller (como ingress-nginx).",
                }
            },
            {
                "id": "ex-034-2",
                "number": "34.2",
                "title": "Inspección del recurso IngressClass por defecto",
                "objective": "Asegurar que las reglas de Ingress se asocien al controlador correspondiente sin especificar anotaciones legadas.",
                "statement": "Examine la IngressClass predeterminada del clúster comprobando la anotación `ingressclass.kubernetes.io/is-default-class`.",
                "constraints": "Utilice `kubectl describe ingressclass`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Consulta de la clase",
                            "code": "ING_CLASS=$(kubectl get ingressclass -o \\\n  jsonpath='{.items[0].metadata.name}' 2>/dev/null)\n[ -n \"$ING_CLASS\" ] && kubectl describe ingressclass \"$ING_CLASS\" || \\\n  echo 'Sin IngressClass en el clúster (comportamiento esperado)'",
                            "desc": "Muestra CONTROLLER y PARAMS de la clase si existiera.",
                        },
                        {
                            "title": "Comprobación de anotación default",
                            "code": "kubectl get ingressclass -o yaml 2>/dev/null | \\\n  grep -E 'is-default-class|controller:' || \\\n  echo 'Sin clases de Ingress configuradas'",
                            "desc": "Verifica si existe anotación default.",
                        },
                    ],
                    "gotcha": "Sin un Ingress Controller instalado en el clúster, ninguna IngressClass estará registrada ni marcada como default. En versiones modernas (networking.k8s.io/v1), la directiva formal es `spec.ingressClassName`.",
                }
            },
        ]
    },
    {
        "slide_num": 35,
        "slide_title": "Manifiesto de Ingress: Enrutamiento por Host y Path",
        "badge": "MÓDULO 03 • INGRESS",
        "module_name": "MÓDULO 03",
        "exercises": [
            {
                "id": "ex-035-1",
                "number": "35.1",
                "title": "Creación de un recurso Ingress con enrutamiento por nombre de Host",
                "objective": "Exponer el servicio backend bajo el dominio virtual app.laboratorio.local.",
                "statement": "Cree un objeto Ingress llamado `ingress-app` en `modulo-redes` que enrute las peticiones con host `app.laboratorio.local` y path `/` de tipo `Prefix` hacia el servicio `svc-backend:80`.",
                "constraints": "Utilice la API `networking.k8s.io/v1`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Manifiesto de Ingress",
                            "code": "cat << 'INNER_EOF' | kubectl apply -f -\napiVersion: networking.k8s.io/v1\nkind: Ingress\nmetadata:\n  name: ingress-app\n  namespace: modulo-redes\nspec:\n  rules:\n  - host: app.laboratorio.local\n    http:\n      paths:\n      - path: /\n        pathType: Prefix\n        backend:\n          service:\n            name: svc-backend\n            port:\n              number: 80\nINNER_EOF",
                            "desc": "Aplica la regla de enrutamiento virtual por host.",
                        },
                        {
                            "title": "Verificación del recurso Ingress",
                            "code": "kubectl get ingress ingress-app -n modulo-redes",
                            "desc": "Muestra HOSTS=app.laboratorio.local, ADDRESS y PORTS=80.",
                        },
                    ],
                    "gotcha": "El `pathType: Prefix` enruta tanto `/` como cualquier sub-ruta (ej. `/api`, `/login`), mientras que `Exact` exige coincidencia idéntica de la cadena URL.",
                }
            },
            {
                "id": "ex-035-2",
                "number": "35.2",
                "title": "Prueba de resolución L7 simulando la cabecera HTTP Host",
                "objective": "Probar el Ingress mediante curl sin necesidad de modificar el servidor DNS real ni /etc/hosts.",
                "statement": "Ejecute una petición desde `net-tools` inyectando la cabecera `Host: app.laboratorio.local` para verificar que el Ingress despacha la petición al servicio correcto.",
                "constraints": "Debe devolver respuesta HTTP 200 de Nginx.",
                "solution": {
                    "steps": [
                        {
                            "title": "Petición HTTP con cabecera Host",
                            "code": "kubectl exec -it net-tools -n modulo-redes \\\n  -- curl -s -I -H 'Host: app.laboratorio.local' \\\n  http://svc-backend | \\\n  head -n 1",
                            "desc": "Simula la llegada de una petición del dominio configurado.",
                        },
                        {
                            "title": "Prueba con host no reconocido",
                            "code": "kubectl exec -it net-tools -n modulo-redes \\\n  -- curl -s -I -H 'Host: desconocido.local' http://svc-backend | \\\n  head -n 1",
                            "desc": "Demuestra la respuesta por defecto cuando no coincide el Host.",
                        },
                    ],
                    "gotcha": "Inyectar la cabecera con `curl -H 'Host: dominio'` es la técnica más rápida y profesional para validar reglas Ingress antes de publicar el registro DNS en producción.",
                }
            },
        ]
    },
    {
        "slide_num": 36,
        "slide_title": "Gestión de Certificados TLS/SSL con Cert-Manager",
        "badge": "MÓDULO 03 • TLS / SSL",
        "module_name": "MÓDULO 03",
        "exercises": [
            {
                "id": "ex-036-1",
                "number": "36.1",
                "title": "Generación de un Secret de tipo kubernetes.io/tls",
                "objective": "Crear un certificado TLS autofirmado y empaquetarlo como Secreto nativo de K8s.",
                "statement": "Genere un par de clave privada y certificado x509 con `openssl` para `app.laboratorio.local` y cree un Secret llamado `tls-app-cert` en `modulo-redes`.",
                "constraints": "El tipo de secreto debe ser estrictamente `kubernetes.io/tls`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Generación de certificado con openssl",
                            "code": "openssl req -x509 -nodes -days 365 -newkey rsa:2048 -keyout /tmp/tls.key \\\n-out /tmp/tls.crt -subj '/CN=app.laboratorio.local' 2>/dev/null",
                            "desc": "Genera el par de claves TLS.",
                        },
                        {
                            "title": "Creación del Secret en el clúster",
                            "code": "kubectl create secret tls tls-app-cert --cert=/tmp/tls.crt \\\n--key=/tmp/tls.key -n modulo-redes",
                            "desc": "Crea el secreto con tls.crt y tls.key.",
                        },
                        {
                            "title": "Comprobación del tipo de secreto",
                            "code": "kubectl get secret tls-app-cert -n modulo-redes",
                            "desc": "Muestra TYPE=kubernetes.io/tls y 2 DATA items.",
                        },
                    ],
                    "gotcha": "Si crea un Secret de tipo genérico `Opaque` en lugar de `kubernetes.io/tls`, el Ingress Controller fallará al cargar el certificado o lo ignorará en el handshake TLS.",
                }
            },
            {
                "id": "ex-036-2",
                "number": "36.2",
                "title": "Configuración de terminación TLS segura en el recurso Ingress",
                "objective": "Habilitar cifrado HTTPS en el puerto 443 vinculando el Secret TLS al Ingress.",
                "statement": "Modifique `ingress-app` añadiendo el bloque `spec.tls` con `secretName: tls-app-cert` para el host `app.laboratorio.local`.",
                "constraints": "Compruebe que la columna PORTS del Ingress muestra `80, 443`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Parcheo de TLS en el Ingress",
                            "code": "PATCH='{\"spec\":{\"tls\":[{\"hosts\":[\"app.laboratorio.local\"],'\nPATCH+='\"secretName\":\"tls-app-cert\"}]}}'\nkubectl patch ingress ingress-app -n modulo-redes --type=merge -p \"$PATCH\"",
                            "desc": "Añade la sección TLS.",
                        },
                        {
                            "title": "Comprobación de puertos de escucha",
                            "code": "kubectl get ingress ingress-app -n modulo-redes",
                            "desc": "La columna PORTS debe indicar ahora '80, 443'.",
                        },
                    ],
                    "gotcha": "El Ingress Controller realiza la 'terminación TLS' en el borde del clúster; el tráfico entre el Ingress Controller y los Pods backend viaja habitualmente en HTTP plano salvo que se configure re-encriptación.",
                }
            },
        ]
    },
    {
        "slide_num": 37,
        "slide_title": "DNS Interno con CoreDNS: Resolución de Nombres",
        "badge": "MÓDULO 03 • DNS INTERNO",
        "module_name": "MÓDULO 03",
        "exercises": [
            {
                "id": "ex-037-1",
                "number": "37.1",
                "title": "Resolución del nombre FQDN completo y nombres cortos de servicio",
                "objective": "Entender la jerarquía de resolución: <servicio>.<namespace>.svc.<cluster-domain>.",
                "statement": "Desde el pod `net-tools`, resuelva con `nslookup` tanto el nombre corto `svc-backend` como el nombre canónico completo `svc-backend.modulo-redes.svc.cluster.local`.",
                "constraints": "Ambas consultas deben devolver exactamente la misma dirección IP de ClusterIP.",
                "solution": {
                    "steps": [
                        {
                            "title": "Resolución de nombre corto",
                            "code": "kubectl exec -it net-tools -n modulo-redes -- nslookup svc-backend",
                            "desc": "Resuelve mediante la lista de búsqueda de resolv.conf.",
                        },
                        {
                            "title": "Resolución de FQDN completo",
                            "code": "kubectl exec -it net-tools -n modulo-redes -- nslookup \\\n  svc-backend.modulo-redes.svc.cluster.local",
                            "desc": "Resuelve de forma directa y absoluta en CoreDNS.",
                        },
                    ],
                    "gotcha": "Usar FQDNs completos en microservicios de producción ahorra hasta 4 consultas DNS redundantes por cada petición gracias a evitar el recorrido de los search domains.",
                }
            },
            {
                "id": "ex-037-2",
                "number": "37.2",
                "title": "Inspección del archivo /etc/resolv.conf inyectado por Kubelet",
                "objective": "Auditar la IP del nameserver interno y la directiva search de un Pod.",
                "statement": "Examine el contenido de `/etc/resolv.conf` dentro del pod `net-tools` e identifique a qué servicio apunta la dirección IP del `nameserver`.",
                "constraints": "Compare la IP con la del servicio `kube-dns` en `kube-system`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Lectura de resolv.conf",
                            "code": "kubectl exec -it net-tools -n modulo-redes -- cat /etc/resolv.conf",
                            "desc": "Muestra nameserver 10.96.0.10 (ejemplo), search domains y ndots:5.",
                        },
                        {
                            "title": "Verificación de la IP de CoreDNS",
                            "code": "kubectl get svc -n kube-system -l k8s-app=kube-dns",
                            "desc": "Comprueba que la IP del nameserver es exactamente la de kube-dns.",
                        },
                    ],
                    "gotcha": "Kubelet inyecta la IP del servicio kube-dns en cada contenedor basándose en el flag `--cluster-dns` configurado en el nodo.",
                }
            },
        ]
    },
    {
        "slide_num": 38,
        "slide_title": "El Problema Oculto de ndots:5 en resolv.conf",
        "badge": "MÓDULO 03 • DNS OPTIMIZACIÓN",
        "module_name": "MÓDULO 03",
        "exercises": [
            {
                "id": "ex-038-1",
                "number": "38.1",
                "title": "Personalización de dnsConfig en el Pod para reducir consultas DNS",
                "objective": "Mitigar la saturación de CoreDNS fijando un umbral ndots menor en cargas con alto tráfico externo.",
                "statement": "Despliegue un Pod llamado `dns-optimized` con `dnsConfig.options` fijando `ndots: 2` y verifique el contenido de su archivo `/etc/resolv.conf`.",
                "constraints": "El pod debe pertenecer a `modulo-redes` con imagen `busybox`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Manifiesto con dnsConfig personalizado",
                            "code": "cat << 'INNER_EOF' | kubectl apply -f -\napiVersion: v1\nkind: Pod\nmetadata:\n  name: dns-optimized\n  namespace: modulo-redes\nspec:\n  dnsConfig:\n    options:\n    - name: ndots\n      value: \"2\"\n  containers:\n  - name: test\n    image: busybox:1.36\n    command: ['sleep', '3600']\nINNER_EOF",
                            "desc": "Crea el pod con ndots:2.",
                        },
                        {
                            "title": "Verificación en /etc/resolv.conf",
                            "code": "kubectl exec -it dns-optimized -n modulo-redes -- cat /etc/resolv.conf | \\\n  grep ndots",
                            "desc": "Debe mostrar 'options ndots:2'.",
                        },
                    ],
                    "gotcha": "Con `ndots: 5` por defecto, cualquier consulta a un dominio externo como `api.github.com` (que tiene solo 2 puntos) genera primero 4 consultas fallidas contra los sufijos del clúster antes de consultar la IP real.",
                }
            },
            {
                "id": "ex-038-2",
                "number": "38.2",
                "title": "Limpieza general de recursos del módulo de redes",
                "objective": "Dejar el clúster limpio eliminando todos los servicios, deployments e ingress creados.",
                "statement": "Elimine todos los recursos creados en el namespace `modulo-redes` comprobando que no queden objetos huérfanos.",
                "constraints": "Ejecute `kubectl delete all --all` en el namespace.",
                "solution": {
                    "steps": [
                        {
                            "title": "Eliminación de recursos del namespace",
                            "code": "kubectl delete all --all -n modulo-redes && \\\n  kubectl delete ingress --all -n modulo-redes",
                            "desc": "Limpia pods, services, deployments e ingress.",
                        },
                        {
                            "title": "Comprobación de limpieza",
                            "code": "kubectl get all,ingress -n modulo-redes",
                            "desc": "Debe devolver 'No resources found in modulo-redes namespace.'",
                        },
                    ],
                    "gotcha": "`kubectl delete all` no borra recursos de tipo Ingress, Secrets o ConfigMaps; siempre debe eliminarlos explícitamente para una limpieza total.",
                }
            },
        ]
    },
]
