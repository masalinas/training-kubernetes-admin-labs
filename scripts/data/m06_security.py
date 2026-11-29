#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Data module for MÓDULO 06: Módulo 6: Seguridad del Clúster (Hardening)"""

MODULE_INFO = {
    "id": "m06",
    "name": "MÓDULO 06",
    "title": "Módulo 6: Seguridad del Clúster (Hardening)",
    "color": "#dc2626",
}

SLIDES_DATA = [
    {
        "slide_num": 59,
        "slide_title": "Seguridad del Clúster (Hardening)",
        "badge": "MÓDULO 06 • SEGURIDAD Y HARDENING",
        "module_name": "MÓDULO 06",
        "exercises": [
            {
                "id": "ex-059-1",
                "number": "59.1",
                "title": "Aprovisionamiento del espacio de nombres para seguridad",
                "objective": "Aislar las prácticas de control de acceso y hardening en un namespace seguro.",
                "statement": "Cree el namespace `modulo-seguridad` con la etiqueta `security.zone=restricted` y fíjelo en el contexto de kubectl.",
                "constraints": "Debe operar de forma aislada de los namespaces de desarrollo.",
                "solution": {
                    "steps": [
                        {
                            "title": "Creación del namespace",
                            "code": "kubectl create namespace modulo-seguridad --dry-run=client -o yaml | \\\n  kubectl apply -f -",
                            "desc": "Crea el namespace.",
                        },
                        {
                            "title": "Fijación del contexto",
                            "code": "kubectl config set-context --current --namespace=modulo-seguridad",
                            "desc": "Fija el namespace activo.",
                        },
                    ],
                    "gotcha": "El aislamiento por namespaces es el primer anillo de defensa perimetral para separar equipos y proyectos en un mismo clúster.",
                }
            },
            {
                "id": "ex-059-2",
                "number": "59.2",
                "title": "Auditoría de admisión en el kube-apiserver",
                "objective": "Comprobar qué Admission Controllers están activos en el servidor de API.",
                "statement": "Inspeccione los argumentos del pod de `kube-apiserver` en `kube-system` para verificar los plugins de admisión activados con `--enable-admission-plugins`.",
                "constraints": "Compruebe que `NodeRestriction` está presente.",
                "solution": {
                    "steps": [
                        {
                            "title": "Consulta de plugins de admisión",
                            "code": "JP='{range .items[0].spec.containers[0].command[*]}{.}{\"\\n\"}{end}'\nkubectl get pod -n kube-system -l component=kube-apiserver \\\n-o jsonpath=\"$JP\" | \\\n  grep -E 'enable-admission-plugins|admission-control'",
                            "desc": "Muestra NodeRestriction, ServiceAccount, etc.",
                        },
                        {
                            "title": "Verificación de NodeRestriction",
                            "code": "kubectl get pod -n kube-system -l component=kube-apiserver -o yaml | \\\n  grep NodeRestriction",
                            "desc": "Confirma que los kubelets no pueden modificar objetos fuera de su nodo.",
                        },
                    ],
                    "gotcha": "`NodeRestriction` impide que un nodo comprometido pueda robar secretos o modificar etiquetas de otros nodos del clúster.",
                }
            },
        ]
    },
    {
        "slide_num": 60,
        "slide_title": "El Modelo de Defensa en Profundidad",
        "badge": "MÓDULO 06 • DEFENSE IN DEPTH",
        "module_name": "MÓDULO 06",
        "exercises": [
            {
                "id": "ex-060-1",
                "number": "60.1",
                "title": "Inspección de las cuatro capas de seguridad Cloud-Native (4C)",
                "objective": "Comprender la articulación de seguridad en Cloud, Cluster, Container y Code.",
                "statement": "Ejecute una auditoría rápida de permisos de sockets del host comprobando que `/var/run/docker.sock` o `/run/containerd/containerd.sock` no sean legibles por usuarios no privilegiados.",
                "constraints": "Verifique los permisos POSIX del socket del runtime.",
                "solution": {
                    "steps": [
                        {
                            "title": "Comprobación de permisos de socket",
                            "code": "ls -l /run/containerd/containerd.sock 2>/dev/null || \\\nls -l /var/run/docker.sock 2>/dev/null || \\\n  echo 'Socket no accesible directamente'",
                            "desc": "El socket debe pertenecer a root con permisos 660.",
                        },
                        {
                            "title": "Verificación de acceso sin root",
                            "code": "test -w /run/containerd/containerd.sock 2>/dev/null && \\\n  echo 'ALERTA: Socket con permisos excesivos' || \\\n    echo 'Seguridad de runtime correcta'",
                            "desc": "Confirma que un usuario estándar no puede comunicarse con el socket.",
                        },
                    ],
                    "gotcha": "Montar el socket del host dentro de un Pod (`/var/run/docker.sock`) equivale a otorgar permisos de root completos e inmediatos sobre el nodo.",
                }
            },
            {
                "id": "ex-060-2",
                "number": "60.2",
                "title": "Verificación del perfil AppArmor / Seccomp por defecto en Kubelet",
                "objective": "Asegurar que el motor de filtrado de llamadas al sistema (syscalls) está activo.",
                "statement": "Compruebe si el sistema operativo tiene cargados perfiles AppArmor y si Kubelet soporta perfiles de Seccomp mediante `RuntimeDefault`.",
                "constraints": "Utilice comandos de auditoría en la terminal de Linux.",
                "solution": {
                    "steps": [
                        {
                            "title": "Estado de AppArmor",
                            "code": "cat /sys/module/apparmor/parameters/enabled 2>/dev/null || \\\n  echo 'AppArmor no soportado en esta distribución'",
                            "desc": "Muestra 'Y' en distribuciones basadas en Debian/Ubuntu.",
                        },
                        {
                            "title": "Comprobación de Seccomp por defecto",
                            "code": "kubectl get cm -n kube-system kubelet-config -o yaml 2>/dev/null | \\\n  grep -i seccomp ||\n  echo 'Seccomp gestionado por flags del nodo'",
                            "desc": "A partir de v1.27 SeccompDefault es true por defecto.",
                        },
                    ],
                    "gotcha": "El perfil `RuntimeDefault` de Seccomp bloquea más de 40 llamadas al sistema obsoletas o peligrosas (como `reboot`, `swapon` o `kexec_load`).",
                }
            },
        ]
    },
    {
        "slide_num": 61,
        "slide_title": "Autenticación en Kubernetes: Usuarios y ServiceAccounts",
        "badge": "MÓDULO 06 • AUTENTICACIÓN",
        "module_name": "MÓDULO 06",
        "exercises": [
            {
                "id": "ex-061-1",
                "number": "61.1",
                "title": "Creación de una ServiceAccount y comprobación de tokens proyectados",
                "objective": "Aprender a gestionar identidades internas de aplicaciones con tokens JWT temporales.",
                "statement": "Cree una ServiceAccount llamada `sa-app-backend` en `modulo-seguridad` e inspeccione que en Kubernetes v1.24+ ya no se generan secretos de token permanentes por omisión.",
                "constraints": "Verifique que `secrets` está vacío en la ServiceAccount.",
                "solution": {
                    "steps": [
                        {
                            "title": "Creación de la ServiceAccount",
                            "code": "kubectl create serviceaccount sa-app-backend -n modulo-seguridad",
                            "desc": "Registra la identidad en el namespace.",
                        },
                        {
                            "title": "Comprobación de ausencia de secretos estáticos",
                            "code": "kubectl get serviceaccount sa-app-backend -n modulo-seguridad -o yaml | \\\n  grep secrets:",
                            "desc": "Demuestra que secrets es nulo (BoundServiceAccountTokenVolume activo).",
                        },
                    ],
                    "gotcha": "Antes de K8s 1.24, cada ServiceAccount creaba un Secret infinito en etcd con el token JWT; hoy en día se proyectan tokens efímeros que expiran en 1 hora.",
                }
            },
            {
                "id": "ex-061-2",
                "number": "61.2",
                "title": "Desactivación del montado automático del token de ServiceAccount",
                "objective": "Reducir la superficie de ataque en pods que no necesitan comunicarse con el API Server.",
                "statement": "Configure la ServiceAccount `sa-app-backend` con `automountServiceAccountToken: false` y verifique el campo en formato YAML.",
                "constraints": "Cualquier pod que use esta ServiceAccount no montará `/var/run/secrets/kubernetes.io/serviceaccount`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Parcheo de automount",
                            "code": "PATCH='{\"automountServiceAccountToken\":false}'\nkubectl patch serviceaccount sa-app-backend -n modulo-seguridad -p \"$PATCH\"",
                            "desc": "Inhabilita la inyección del token.",
                        },
                        {
                            "title": "Validación de la directiva",
                            "code": "JP='{.automountServiceAccountToken}'\nkubectl get serviceaccount sa-app-backend -n \\\nmodulo-seguridad -o jsonpath=\"$JP\"",
                            "desc": "Debe devolver 'false'.",
                        },
                    ],
                    "gotcha": "Si un pod es comprometido mediante una inyección de código y no tiene token de ServiceAccount montado, el atacante no puede moverse lateralmente contra el apiserver.",
                }
            },
        ]
    },
    {
        "slide_num": 62,
        "slide_title": "RBAC: Sujetos, Reglas y Vinculaciones",
        "badge": "MÓDULO 06 • RBAC",
        "module_name": "MÓDULO 06",
        "exercises": [
            {
                "id": "ex-062-1",
                "number": "62.1",
                "title": "Creación de un Role de solo lectura para recursos de Workloads",
                "objective": "Definir permisos de acceso estricto de lectura (get, list, watch) limitados a un namespace.",
                "statement": "Cree un Role llamado `role-workload-reader` en `modulo-seguridad` que permita los verbos `get`, `list` y `watch` sobre recursos `pods`, `deployments` y `services`.",
                "constraints": "Utilice `kubectl create role` de forma imperativa.",
                "solution": {
                    "steps": [
                        {
                            "title": "Creación imperativa del Role",
                            "code": "kubectl create role role-workload-reader --verb=get,list,watch \\\n--resource=pods,deployments,services -n modulo-seguridad",
                            "desc": "Crea la regla de acceso RBAC.",
                        },
                        {
                            "title": "Inspección de las reglas asignadas",
                            "code": "kubectl describe role role-workload-reader -n modulo-seguridad",
                            "desc": "Muestra RESOURCES, API GROUPS y VERBS asociados.",
                        },
                    ],
                    "gotcha": "`deployments` pertenece al API group `apps`, mientras que `pods` y `services` pertenecen al grupo core (vacío `''`); `kubectl create role` resuelve los grupos automáticamente.",
                }
            },
            {
                "id": "ex-062-2",
                "number": "62.2",
                "title": "Vinculación del Role mediante un RoleBinding a la ServiceAccount",
                "objective": "Unir al sujeto (ServiceAccount) con el permiso (Role) mediante un RoleBinding.",
                "statement": "Cree un RoleBinding llamado `rb-backend-reader` que vincule la ServiceAccount `sa-app-backend` con el Role `role-workload-reader` en `modulo-seguridad`.",
                "constraints": "Compruebe la vinculación con `kubectl describe rolebinding`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Creación del RoleBinding",
                            "code": "kubectl create rolebinding rb-backend-reader --role=role-workload-reader \\\n--serviceaccount=modulo-seguridad:sa-app-backend -n modulo-seguridad",
                            "desc": "Crea el vínculo de autorización.",
                        },
                        {
                            "title": "Inspección del binding",
                            "code": "kubectl describe rolebinding rb-backend-reader -n modulo-seguridad",
                            "desc": "Muestra Role: role-workload-reader y Subjects: sa-app-backend.",
                        },
                    ],
                    "gotcha": "Si se equivoca en el nombre de la ServiceAccount o en el namespace del subject en un RoleBinding, Kubernetes no arroja ningún error; simplemente el pod no tendrá permisos.",
                }
            },
        ]
    },
    {
        "slide_num": 63,
        "slide_title": "Roles vs ClusterRoles y sus Bindings",
        "badge": "MÓDULO 06 • CLUSTERROLES",
        "module_name": "MÓDULO 06",
        "exercises": [
            {
                "id": "ex-063-1",
                "number": "63.1",
                "title": "Creación de un ClusterRole para inspección de Nodos del clúster",
                "objective": "Definir permisos sobre recursos que no pertenecen a ningún namespace (recursos de cluster).",
                "statement": "Cree un ClusterRole llamado `cr-node-reader` que otorgue permisos `get`, `list` y `watch` sobre el recurso `nodes` a nivel global.",
                "constraints": "Los nodos no admiten Roles con namespace; requieren obligatoriamente un ClusterRole.",
                "solution": {
                    "steps": [
                        {
                            "title": "Creación del ClusterRole",
                            "code": "kubectl create clusterrole cr-node-reader --verb=get,list,watch \\\n  --resource=nodes",
                            "desc": "Crea la regla global.",
                        },
                        {
                            "title": "Verificación del recurso no-namespaced",
                            "code": "kubectl describe clusterrole cr-node-reader",
                            "desc": "Muestra Resources: nodes y Verbs: [get list watch].",
                        },
                    ],
                    "gotcha": "Un ClusterRole también puede usarse junto a un `RoleBinding` común para otorgar permisos idénticos dentro de un namespace sin tener que duplicar el Role en cada namespace.",
                }
            },
            {
                "id": "ex-063-2",
                "number": "63.2",
                "title": "Vinculación global con ClusterRoleBinding y riesgo de privilegios",
                "objective": "Aprender a vincular un ClusterRole a una ServiceAccount en todos los namespaces del clúster.",
                "statement": "Cree un ClusterRoleBinding llamado `crb-node-inspector` que asocie `cr-node-reader` a la ServiceAccount `sa-app-backend`. Verifique el alcance y elimínelo.",
                "constraints": "Limpie el ClusterRoleBinding tras comprobar su creación.",
                "solution": {
                    "steps": [
                        {
                            "title": "Creación del ClusterRoleBinding",
                            "code": "kubectl create clusterrolebinding crb-node-inspector \\\n  --clusterrole=cr-node-reader \\\n  --serviceaccount=modulo-seguridad:sa-app-backend",
                            "desc": "Aplica el permiso en todo el clúster.",
                        },
                        {
                            "title": "Verificación",
                            "code": "kubectl get clusterrolebinding crb-node-inspector",
                            "desc": "Confirma la existencia del enlace global.",
                        },
                        {
                            "title": "Limpieza",
                            "code": "kubectl delete clusterrolebinding crb-node-inspector && \\\n  kubectl delete clusterrole cr-node-reader",
                            "desc": "Elimina los recursos globales para evitar fugas de privilegios.",
                        },
                    ],
                    "gotcha": "Mucho cuidado con asignar el ClusterRole preexistente `cluster-admin` mediante un ClusterRoleBinding: equivale a otorgar privilegios de superusuario total sobre el clúster.",
                }
            },
        ]
    },
    {
        "slide_num": 64,
        "slide_title": "Manifiesto RBAC en la Práctica: De la Regla al Binding",
        "badge": "MÓDULO 06 • MANIFIESTOS RBAC",
        "module_name": "MÓDULO 06",
        "exercises": [
            {
                "id": "ex-064-1",
                "number": "64.1",
                "title": "Despliegue de un manifiesto RBAC completo y declarativo",
                "objective": "Articular en un único fichero YAML la ServiceAccount, el Role y el RoleBinding.",
                "statement": "Aplique un manifiesto YAML que declare simultáneamente una ServiceAccount `sa-deployer`, un Role `role-deployer` con permisos para escalar Deployments y su correspondiente RoleBinding.",
                "constraints": "Permita únicamente verbos `get`, `update`, `patch` sobre `deployments/scale`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Manifiesto RBAC consolidado",
                            "code": "cat << 'INNER_EOF' | kubectl apply -f -\napiVersion: v1\nkind: ServiceAccount\nmetadata:\n  name: sa-deployer\n  namespace: modulo-seguridad\n---\napiVersion: rbac.authorization.k8s.io/v1\nkind: Role\nmetadata:\n  name: role-deployer\n  namespace: modulo-seguridad\nrules:\n- apiGroups: [\"apps\"]\n  resources: [\"deployments/scale\", \"deployments\"]\n  verbs: [\"get\", \"patch\", \"update\"]\n---\napiVersion: rbac.authorization.k8s.io/v1\nkind: RoleBinding\nmetadata:\n  name: rb-deployer\n  namespace: modulo-seguridad\nsubjects:\n- kind: ServiceAccount\n  name: sa-deployer\n  namespace: modulo-seguridad\nroleRef:\n  kind: Role\n  name: role-deployer\n  apiGroup: rbac.authorization.k8s.io\nINNER_EOF",
                            "desc": "Despliega los 3 objetos de golpe.",
                        },
                        {
                            "title": "Comprobación de la terna RBAC",
                            "code": "kubectl get sa,role,rolebinding -n modulo-seguridad -l \\\n  app.kubernetes.io/managed-by!=helm",
                            "desc": "Muestra sa-deployer, role-deployer y rb-deployer activos.",
                        },
                    ],
                    "gotcha": "El sub-recurso `deployments/scale` permite a un operador o pipeline aumentar réplicas sin tener permiso para cambiar la imagen del contenedor ni borrar el deployment.",
                }
            },
            {
                "id": "ex-064-2",
                "number": "64.2",
                "title": "Restricción de acceso a un recurso por su nombre específico (resourceNames)",
                "objective": "Limitar el permiso del Role a un único pod o configmap específico.",
                "statement": "Cree un Role llamado `role-single-config` que solo permita leer el ConfigMap con nombre exacto `app-config-prod`.",
                "constraints": "Utilice el campo `resourceNames: ['app-config-prod']`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Manifiesto con resourceNames",
                            "code": "cat << 'INNER_EOF' | kubectl apply -f -\napiVersion: rbac.authorization.k8s.io/v1\nkind: Role\nmetadata:\n  name: role-single-config\n  namespace: modulo-seguridad\nrules:\n- apiGroups: [\"\"]\n  resources: [\"configmaps\"]\n  resourceNames: [\"app-config-prod\"]\n  verbs: [\"get\"]\nINNER_EOF",
                            "desc": "Crea el role de acceso nominal restringido.",
                        },
                        {
                            "title": "Inspección de resourceNames",
                            "code": "kubectl describe role role-single-config -n modulo-seguridad",
                            "desc": "Muestra RESOURCE NAMES: [app-config-prod].",
                        },
                    ],
                    "gotcha": "No se puede usar `resourceNames` con el verbo `list` ni `create`, porque en esas operaciones el nombre del recurso aún no existe o abarca la colección entera.",
                }
            },
        ]
    },
    {
        "slide_num": 65,
        "slide_title": "Auditoría de Permisos con kubectl auth can-i",
        "badge": "MÓDULO 06 • AUDITORÍA DE ACCESOS",
        "module_name": "MÓDULO 06",
        "exercises": [
            {
                "id": "ex-065-1",
                "number": "65.1",
                "title": "Simulación y prueba de permisos con kubectl auth can-i",
                "objective": "Verificar de forma determinista qué acciones puede o no ejecutar una ServiceAccount.",
                "statement": "Utilice `kubectl auth can-i` suplantando (`--as`) a la ServiceAccount `sa-app-backend` para comprobar si puede listar Pods en `modulo-seguridad` y si puede eliminar Pods.",
                "constraints": "Debe obtener 'yes' para get/list pods y 'no' para delete pods.",
                "solution": {
                    "steps": [
                        {
                            "title": "Comprobación de permiso de lectura",
                            "code": "kubectl auth can-i get pods -n modulo-seguridad \\\n  --as=system:serviceaccount:modulo-seguridad:sa-app-backend",
                            "desc": "Debe devolver 'yes'.",
                        },
                        {
                            "title": "Comprobación de permiso denegado",
                            "code": "kubectl auth can-i delete pods -n modulo-seguridad \\\n  --as=system:serviceaccount:modulo-seguridad:sa-app-backend",
                            "desc": "Debe devolver 'no'.",
                        },
                    ],
                    "gotcha": "`kubectl auth can-i` consulta al apiserver mediante el recurso `SelfSubjectAccessReview` o `SubjectAccessReview` evaluando el motor RBAC en tiempo real.",
                }
            },
            {
                "id": "ex-065-2",
                "number": "65.2",
                "title": "Generación de la matriz completa de permisos con --list",
                "objective": "Obtener la tabla exhaustiva de verbos y recursos permitidos para una cuenta de servicio.",
                "statement": "Genere la tabla completa de autorizaciones de la ServiceAccount `sa-deployer` en `modulo-seguridad` utilizando `kubectl auth can-i --list`.",
                "constraints": "Muestre los recursos agrupados en columnas.",
                "solution": {
                    "steps": [
                        {
                            "title": "Listado de matriz de permisos",
                            "code": "kubectl auth can-i --list -n modulo-seguridad \\\n  --as=system:serviceaccount:modulo-seguridad:sa-deployer",
                            "desc": "Muestra RESOURCES, NON-RESOURCE URLS, RESOURCE NAMES y VERBS.",
                        },
                        {
                            "title": "Filtrado de recursos específicos",
                            "code": "kubectl auth can-i --list -n modulo-seguridad \\\n--as=system:serviceaccount:modulo-seguridad:sa-deployer | \\\n  grep -E 'deployments'",
                            "desc": "Confirma la presencia de deployments/scale.",
                        },
                    ],
                    "gotcha": "`--list` es la herramienta de triage por excelencia cuando una aplicación devuelve errores HTTP 403 Forbidden al comunicarse con el API Server.",
                }
            },
        ]
    },
    {
        "slide_num": 66,
        "slide_title": "Network Policies: Implementación de Zero-Trust",
        "badge": "MÓDULO 06 • ZERO-TRUST",
        "module_name": "MÓDULO 06",
        "exercises": [
            {
                "id": "ex-066-1",
                "number": "66.1",
                "title": "Implementación de una política de aislamiento total Default-Deny",
                "objective": "Bloquear todo el tráfico de entrada entrante por defecto en el namespace.",
                "statement": "Aplique una NetworkPolicy llamada `default-deny-ingress` en `modulo-seguridad` con un `podSelector` vacío `{}` y `policyTypes: ['Ingress']` sin reglas de entrada.",
                "constraints": "Cualquier pod que no tenga una política explícita de apertura quedará incomunicado.",
                "solution": {
                    "steps": [
                        {
                            "title": "Manifiesto de Default Deny",
                            "code": "cat << 'INNER_EOF' | kubectl apply -f -\napiVersion: networking.k8s.io/v1\nkind: NetworkPolicy\nmetadata:\n  name: default-deny-ingress\n  namespace: modulo-seguridad\nspec:\n  podSelector: {}\n  policyTypes:\n  - Ingress\nINNER_EOF",
                            "desc": "Aplica la política de bloqueo por omisión.",
                        },
                        {
                            "title": "Inspección de la política",
                            "code": "kubectl describe netpol default-deny-ingress -n modulo-seguridad",
                            "desc": "Indica 'Selecting all pods' y 'Allowing incoming traffic: <none>'.",
                        },
                    ],
                    "gotcha": "Por defecto, la red en Kubernetes es 'Allow All'. En cuanto una NetworkPolicy selecciona a un Pod, el tráfico no autorizado expresamente pasa a estar denegado.",
                }
            },
            {
                "id": "ex-066-2",
                "number": "66.2",
                "title": "Verificación del bloqueo de tráfico entrante",
                "objective": "Comprobar el cese de conectividad en pods protegidos por el default deny.",
                "statement": "Despliegue un pod receptor `nginx-isolated` en `modulo-seguridad` e intente acceder a su puerto 80 con `curl` desde otro pod, verificando que la conexión expira por timeout.",
                "constraints": "Debe obtener 'Connection timed out'.",
                "solution": {
                    "steps": [
                        {
                            "title": "Despliegue del pod receptor",
                            "code": "kubectl run nginx-isolated --image=nginx:alpine -n modulo-seguridad -l \\\napp=isolated --restart=Never",
                            "desc": "Crea el pod.",
                        },
                        {
                            "title": "Obtención de IP",
                            "code": "IP=$(kubectl get pod nginx-isolated -n modulo-seguridad -o \\ \\\n    jsonpath='{.status.podIP}')",
                            "desc": "Guarda la IP del pod.",
                        },
                        {
                            "title": "Test de bloqueo (timeout esperado)",
                            "code": "kubectl run net-probe --rm -it -n modulo-seguridad \\\n--image=curlimages/curl --restart=Never \\\n  -- curl -m 3 http://$IP 2>&1 || \\\n  echo 'Tráfico bloqueado exitosamente por Default Deny'",
                            "desc": "Verifica el rechazo de paquetes por la NetworkPolicy.",
                        },
                    ],
                    "gotcha": "Si el tráfico sigue pasando a pesar de la NetworkPolicy, su clúster tiene un plugin CNI (como Flannel puro) que no soporta filtrado de NetworkPolicies.",
                }
            },
        ]
    },
    {
        "slide_num": 67,
        "slide_title": "Manifiesto de NetworkPolicy: Aislamiento de Base de Datos",
        "badge": "MÓDULO 06 • MANIFIESTOS DE RED",
        "module_name": "MÓDULO 06",
        "exercises": [
            {
                "id": "ex-067-1",
                "number": "67.1",
                "title": "Apertura selectiva de tráfico hacia base de datos en puerto 5432",
                "objective": "Permitir tráfico hacia pods de base de datos exclusivamente desde pods con etiqueta app=backend.",
                "statement": "Cree una NetworkPolicy llamada `allow-db-from-backend` que proteja a pods con `role=database`, admitiendo conexiones en el puerto TCP 5432 solo si provienen de pods con `app=backend`.",
                "constraints": "Cualquier otro pod que intente conectar al 5432 debe ser rechazado.",
                "solution": {
                    "steps": [
                        {
                            "title": "Manifiesto de apertura selectiva",
                            "code": "cat << 'INNER_EOF' | kubectl apply -f -\napiVersion: networking.k8s.io/v1\nkind: NetworkPolicy\nmetadata:\n  name: allow-db-from-backend\n  namespace: modulo-seguridad\nspec:\n  podSelector:\n    matchLabels:\n      role: database\n  policyTypes:\n  - Ingress\n  ingress:\n  - from:\n    - podSelector:\n        matchLabels:\n          app: backend\n    ports:\n    - protocol: TCP\n      port: 5432\nINNER_EOF",
                            "desc": "Regla granular para base de datos.",
                        },
                        {
                            "title": "Inspección de la regla",
                            "code": "kubectl describe netpol allow-db-from-backend -n modulo-seguridad",
                            "desc": "Muestra que solo los pods con app=backend pueden entrar al puerto 5432.",
                        },
                    ],
                    "gotcha": "Cuidado con la indentación de los guiones bajo `from:`. Si pone `- podSelector:` y `- namespaceSelector:` en guiones separados, actúa como un OR; si van en el mismo guion, actúa como un AND.",
                }
            },
            {
                "id": "ex-067-2",
                "number": "67.2",
                "title": "Habilitación de resolución DNS en políticas con Default Deny Egress",
                "objective": "Asegurar que los pods puedan consultar CoreDNS cuando se aplica aislamiento de salida (Egress).",
                "statement": "Examine cómo debe configurarse una regla de salida en una NetworkPolicy para permitir consultas DNS en el puerto UDP/TCP 53 hacia `kube-system`.",
                "constraints": "Documente la regla de egress para el servicio CoreDNS.",
                "solution": {
                    "steps": [
                        {
                            "title": "Visualización del snippet de egress DNS",
                            "code": "cat << 'INNER_EOF'\n  egress:\n  - to:\n    - namespaceSelector:\n        matchLabels:\n          kubernetes.io/metadata.name: kube-system\n      podSelector:\n        matchLabels:\n          k8s-app: kube-dns\n    ports:\n    - protocol: UDP\n      port: 53\n    - protocol: TCP\n      port: 53\nINNER_EOF",
                            "desc": "Snippet estándar de apertura DNS para NetworkPolicies.",
                        },
                        {
                            "title": "Verificación del label de kube-system",
                            "code": "kubectl get ns kube-system --show-labels",
                            "desc": "Confirma que el namespace tiene kubernetes.io/metadata.name=kube-system.",
                        },
                    ],
                    "gotcha": "Olvidar habilitar el puerto 53 en políticas con `policyTypes: [Egress]` es la causa número 1 de llamadas de emergencia en guardias tras desplegar NetworkPolicies.",
                }
            },
        ]
    },
    {
        "slide_num": 68,
        "slide_title": "Pod Security Standards (PSS) y Admission",
        "badge": "MÓDULO 06 • ESTÁNDARES PSS",
        "module_name": "MÓDULO 06",
        "exercises": [
            {
                "id": "ex-068-1",
                "number": "68.1",
                "title": "Configuración del estándar Pod Security Restricted en el namespace",
                "objective": "Aplicar el perfil de endurecimiento más estricto de Kubernetes mediante etiquetas de namespace.",
                "statement": "Etiquete el namespace `modulo-seguridad` para que aplique el estándar `restricted` en modo `enforce` y `warn` en su versión más reciente (`latest`).",
                "constraints": "Cualquier pod que no cumpla las mejores prácticas de hardening será rechazado en la admisión.",
                "solution": {
                    "steps": [
                        {
                            "title": "Etiquetado de admisión PSS",
                            "code": "kubectl label namespace modulo-seguridad \\\n  pod-security.kubernetes.io/enforce=restricted \\\n  pod-security.kubernetes.io/enforce-version=latest \\\npod-security.kubernetes.io/warn=restricted --overwrite",
                            "desc": "Aplica el perfil de seguridad Restricted.",
                        },
                        {
                            "title": "Comprobación de etiquetas",
                            "code": "kubectl get ns modulo-seguridad -o yaml | grep pod-security",
                            "desc": "Muestra enforce=restricted y warn=restricted.",
                        },
                    ],
                    "gotcha": "Pod Security Admission (PSA) reemplazó formalmente a las antiguas PodSecurityPolicies (PSP) eliminadas en Kubernetes v1.25.",
                }
            },
            {
                "id": "ex-068-2",
                "number": "68.2",
                "title": "Comprobación del rechazo de un Pod inseguro por el Admission Controller",
                "objective": "Verificar que un pod ejecutándose como root o con privilegios es bloqueado inmediatamente.",
                "statement": "Intente desplegar un pod simple sin endurecer `insecure-pod` en `modulo-seguridad` y verifique que el API Server bloquea su creación explicando las violaciones de seguridad.",
                "constraints": "Debe capturar el mensaje de error de validación de Pod Security.",
                "solution": {
                    "steps": [
                        {
                            "title": "Intento de despliegue no endurecido",
                            "code": "kubectl run insecure-pod --image=nginx:alpine -n \\\nmodulo-seguridad --restart=Never 2>&1 | \\\n  grep -E 'violates PodSecurity|allowPrivilegeEscalation|runAsNonRoot'",
                            "desc": "Muestra el rechazo inmediato por el Admission Controller.",
                        },
                        {
                            "title": "Análisis de requisitos",
                            "code": "echo 'Restricted exige: runAsNonRoot: true, false,'\necho '  allowPrivilegeEscalation:'\necho 'seccompProfile, drop ALL capabilities'",
                            "desc": "Resumen de requisitos exigidos.",
                        },
                    ],
                    "gotcha": "El modo `warn` permite auditar qué pods fallarían imprimiendo avisos en la terminal sin llegar a bloquear el despliegue; es ideal para fases de migración.",
                }
            },
        ]
    },
    {
        "slide_num": 69,
        "slide_title": "SecurityContext: Endurecimiento a Nivel de Contenedor",
        "badge": "MÓDULO 06 • SECURITY CONTEXT",
        "module_name": "MÓDULO 06",
        "exercises": [
            {
                "id": "ex-069-1",
                "number": "69.1",
                "title": "Despliegue de un Pod completamente endurecido según perfil Restricted",
                "objective": "Configurar un SecurityContext con UID no privilegiado, filesystem de solo lectura y drop de capacidades.",
                "statement": "Cree un Pod llamado `hardened-pod` en `modulo-seguridad` con `runAsNonRoot: true`, `runAsUser: 10001`, `readOnlyRootFilesystem: true`, `allowPrivilegeEscalation: false` y eliminando todas las capacidades (`capabilities.drop: ['ALL']`).",
                "constraints": "El pod debe superar la admisión Restricted y alcanzar estado Running.",
                "solution": {
                    "steps": [
                        {
                            "title": "Manifiesto con SecurityContext completo",
                            "code": "cat << 'INNER_EOF' | kubectl apply -f -\napiVersion: v1\nkind: Pod\nmetadata:\n  name: hardened-pod\n  namespace: modulo-seguridad\nspec:\n  securityContext:\n    runAsNonRoot: true\n    runAsUser: 10001\n    runAsGroup: 10001\n    seccompProfile:\n      type: RuntimeDefault\n  containers:\n  - name: app\n    image: busybox:1.36\n    command: ['sleep', '3600']\n    securityContext:\n      allowPrivilegeEscalation: false\n      readOnlyRootFilesystem: true\n      capabilities:\n        drop:\n        - ALL\nINNER_EOF",
                            "desc": "Despliega el pod cumpliendo el 100% de los requisitos Restricted.",
                        },
                        {
                            "title": "Comprobación de éxito",
                            "code": "kubectl get pod hardened-pod -n modulo-seguridad",
                            "desc": "Muestra STATUS Running.",
                        },
                    ],
                    "gotcha": "Con `readOnlyRootFilesystem: true`, si su aplicación necesita escribir en `/tmp` o en logs, debe montar un volumen `emptyDir` en ese directorio específico.",
                }
            },
            {
                "id": "ex-069-2",
                "number": "69.2",
                "title": "Verificación del usuario no root dentro del contenedor",
                "objective": "Comprobar que el proceso corre efectivamente bajo el UID asignado.",
                "statement": "Ejecute el comando `id` dentro de `hardened-pod` y verifique que el UID y GID coinciden con `10001` sin capacidades de superusuario.",
                "constraints": "Utilice `kubectl exec`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Inspección de UID dentro del contenedor",
                            "code": "kubectl exec -it hardened-pod -n modulo-seguridad -- id",
                            "desc": "Debe devolver 'uid=10001 gid=10001'.",
                        },
                        {
                            "title": "Prueba de escritura en filesystem de solo lectura",
                            "code": "kubectl exec -it hardened-pod -n modulo-seguridad \\\n  -- touch /test.txt 2>&1 || \\\n  echo 'Lectura exclusiva respetada: Read-only file system'",
                            "desc": "Demuestra la imposibilidad de escribir en el sistema de archivos base.",
                        },
                    ],
                    "gotcha": "Prevenir la ejecución de procesos como root en los contenedores mitiga la inmensa mayoría de ataques de escape de contenedor (container breakout).",
                }
            },
        ]
    },
    {
        "slide_num": 70,
        "slide_title": "Secretos Nativos de Kubernetes y sus Riesgos",
        "badge": "MÓDULO 06 • GESTIÓN DE SECRETOS",
        "module_name": "MÓDULO 06",
        "exercises": [
            {
                "id": "ex-070-1",
                "number": "70.1",
                "title": "Creación y decodificación de Secretos nativos codificados en Base64",
                "objective": "Desmitificar la seguridad de los Secretos nativos comprendiendo que Base64 no es cifrado.",
                "statement": "Cree un Secret llamado `db-credentials` con la contraseña `SuperClave2024!` y utilice la línea de comandos para extraer el valor decodificándolo con `base64 -d`.",
                "constraints": "Use `kubectl create secret generic`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Creación del secreto",
                            "code": "kubectl create secret generic db-credentials \\\n--from-literal=password='SuperClave2024!' -n modulo-seguridad",
                            "desc": "Crea el secreto en etcd.",
                        },
                        {
                            "title": "Extracción en base64",
                            "code": "B64_VAL=$(kubectl get secret db-credentials -n modulo-seguridad \\\n  -o jsonpath='{.data.password}') && \\\n  echo \"Base64: $B64_VAL\"",
                            "desc": "Muestra la cadena codificada.",
                        },
                        {
                            "title": "Decodificación inmediata",
                            "code": "echo $B64_VAL | base64 -d && echo ''",
                            "desc": "Imprime 'SuperClave2024!' en texto plano.",
                        },
                    ],
                    "gotcha": "Los Secretos de Kubernetes se almacenan en etcd en base64 salvo que se configure explícitamente un proveedor de EncryptionConfiguration (con AES-GCM o KMS).",
                }
            },
            {
                "id": "ex-070-2",
                "number": "70.2",
                "title": "Montado seguro de Secretos como volúmenes en memoria (tmpfs)",
                "objective": "Evitar la inyección de secretos en variables de entorno para no exponerlos en volcados de procesos.",
                "statement": "Despliegue un pod que monte el secreto `db-credentials` como un fichero en `/etc/secrets/password` y verifique los permisos restringidos del fichero montado.",
                "constraints": "Los permisos del archivo deben ser 0400.",
                "solution": {
                    "steps": [
                        {
                            "title": "Manifiesto con secreto montado",
                            "code": "cat << 'INNER_EOF' | kubectl apply -f -\napiVersion: v1\nkind: Pod\nmetadata:\n  name: secret-reader\n  namespace: modulo-seguridad\nspec:\n  volumes:\n  - name: secret-vol\n    secret:\n      secretName: db-credentials\n      defaultMode: 256 # 0400 en octal\n  containers:\n  - name: app\n    image: busybox:1.36\n    command: ['sleep', '3600']\n    volumeMounts:\n    - name: secret-vol\n      mountPath: /etc/secrets\n      readOnly: true\nINNER_EOF",
                            "desc": "Monta el secreto como volumen tmpfs.",
                        },
                        {
                            "title": "Comprobación de lectura y permisos",
                            "code": "kubectl exec -it secret-reader -n modulo-seguridad -- ls -l \\\n  /etc/secrets/password",
                            "desc": "Muestra permisos -r-------- (0400).",
                        },
                    ],
                    "gotcha": "Montar secretos como archivos permite a Kubernetes actualizarlos atómicamente cuando el Secret cambia; las variables de entorno nunca se actualizan sin reiniciar el pod.",
                }
            },
        ]
    },
    {
        "slide_num": 71,
        "slide_title": "Secretos Corporativos: External Secrets Operator (ESO)",
        "badge": "MÓDULO 06 • EXTERNAL SECRETS",
        "module_name": "MÓDULO 06",
        "exercises": [
            {
                "id": "ex-071-1",
                "number": "71.1",
                "title": "Inspección de las CRDs de External Secrets Operator en el clúster",
                "objective": "Verificar la arquitectura de sincronización de secretos desde Vault, AWS o Azure.",
                "statement": "Compruebe si el clúster dispone de las CRDs `SecretStore`, `ClusterSecretStore` y `ExternalSecret` del grupo `external-secrets.io`.",
                "constraints": "Liste las CRDs mediante `kubectl get crd`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Búsqueda de CRDs de ESO",
                            "code": "kubectl get crd | grep external-secrets.io || \\\n  echo 'CRDs de ESO no instaladas en este clúster'",
                            "desc": "Muestra los recursos de sincronización de secretos.",
                        },
                        {
                            "title": "Inspección de operadores de secretos",
                            "code": "kubectl get pods -A | grep -iE 'external-secrets|vault' || \\\n  echo 'Operador no activo en este clúster'",
                            "desc": "Localiza los controladores de gestión externa.",
                        },
                    ],
                    "gotcha": "External Secrets Operator permite mantener la fuente única de verdad en HashiCorp Vault o AWS Secrets Manager, sincronizando secretos hacia K8s solo bajo demanda.",
                }
            },
            {
                "id": "ex-071-2",
                "number": "71.2",
                "title": "Limpieza general de recursos del módulo de seguridad",
                "objective": "Eliminar de forma limpia los secretos, roles y pods creados en las prácticas.",
                "statement": "Elimine todos los recursos creados en `modulo-seguridad` y retire las etiquetas PSS del namespace.",
                "constraints": "Compruebe que no queden pods ni secretos residuales.",
                "solution": {
                    "steps": [
                        {
                            "title": "Eliminación de recursos del namespace",
                            "code": "kubectl delete all --all -n modulo-seguridad && \\\n  kubectl delete secret,role,rolebinding --all -n modulo-seguridad",
                            "desc": "Limpia los objetos creados.",
                        },
                        {
                            "title": "Restauración de etiquetas del namespace",
                            "code": "kubectl label ns modulo-seguridad pod-security.kubernetes.io/enforce- \\\n  pod-security.kubernetes.io/warn-",
                            "desc": "Elimina las etiquetas PSS restrictivas.",
                        },
                    ],
                    "gotcha": "Recuerde siempre eliminar secretos de prueba al finalizar una auditoría para evitar que queden huérfanos en la base de datos etcd.",
                }
            },
        ]
    },
]
