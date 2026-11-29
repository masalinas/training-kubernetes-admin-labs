#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Data module for MÓDULO 04: Módulo 4: Administración de Almacenamiento y Persistencia"""

MODULE_INFO = {
    "id": "m04",
    "name": "MÓDULO 04",
    "title": "Módulo 4: Administración de Almacenamiento y Persistencia",
    "color": "#7c3aed",
}

SLIDES_DATA = [
    {
        "slide_num": 39,
        "slide_title": "Almacenamiento y Persistencia",
        "badge": "MÓDULO 04 • PERSISTENCIA DE DATOS",
        "module_name": "MÓDULO 04",
        "exercises": [
            {
                "id": "ex-039-1",
                "number": "39.1",
                "title": "Aprovisionamiento del espacio de nombres para almacenamiento",
                "objective": "Aislar las pruebas de almacenamiento persistente en un namespace dedicado.",
                "statement": "Cree el namespace `modulo-storage` con la etiqueta `módulo=almacenamiento` y fíjelo como contexto activo.",
                "constraints": "Compruebe que no existen PVCs huérfanos.",
                "solution": {
                    "steps": [
                        {
                            "title": "Creación del namespace",
                            "code": "kubectl create namespace modulo-storage --dry-run=client -o yaml | \\\n  kubectl apply -f -",
                            "desc": "Crea el namespace.",
                        },
                        {
                            "title": "Fijación del contexto",
                            "code": "kubectl config set-context --current --namespace=modulo-storage",
                            "desc": "Fija el namespace activo.",
                        },
                    ],
                    "gotcha": "Los PersistentVolumes (PV) son recursos a nivel de clúster (no tienen namespace), pero los PVCs y los Pods sí son dependientes de namespace.",
                }
            },
            {
                "id": "ex-039-2",
                "number": "39.2",
                "title": "Auditoría de plugins CSI registrados en el clúster",
                "objective": "Comprobar qué controladores de almacenamiento Container Storage Interface están disponibles.",
                "statement": "Liste todos los drivers CSI registrados en el clúster comprobando sus modos de soporte de volumen efímero y persistente.",
                "constraints": "Utilice `kubectl get csidrivers`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Consulta de drivers CSI",
                            "code": "kubectl get csidrivers",
                            "desc": "Lista drivers instalados (ej. hostpath.csi.k8s.io, ebs.csi.aws.com, etc.).",
                        },
                        {
                            "title": "Inspección de capacidades CSI",
                            "code": "kubectl get csidrivers -o yaml | \\\n  grep -E 'attachRequired|volumeLifecycleModes'",
                            "desc": "Muestra modos persistentes y efímeros soportados.",
                        },
                    ],
                    "gotcha": "CSI estandarizó la interoperabilidad de almacenamiento en Kubernetes, eliminando los antiguos drivers 'in-tree' compilados en el propio binario de kubelet.",
                }
            },
        ]
    },
    {
        "slide_num": 40,
        "slide_title": "El Reto del Almacenamiento en Contenedores",
        "badge": "MÓDULO 04 • FUNDAMENTOS DE STORAGE",
        "module_name": "MÓDULO 04",
        "exercises": [
            {
                "id": "ex-040-1",
                "number": "40.1",
                "title": "Demostración de la pérdida de datos en el sistema de archivos efímero",
                "objective": "Comprobar que los datos escritos en la capa de contenedor se pierden al reiniciar.",
                "statement": "Despliegue un pod llamado `ephemeral-test` con imagen `busybox` que escriba un fichero en `/tmp/datos.txt` y fuerce el fallo del contenedor para observar la pérdida del fichero.",
                "constraints": "Utilice `kubectl exec` para escribir y reiniciar el proceso.",
                "solution": {
                    "steps": [
                        {
                            "title": "Creación del pod",
                            "code": "kubectl run ephemeral-test --image=busybox:1.36 -n modulo-storage \\\n--restart=Always -- sh -c 'sleep 3600'",
                            "desc": "Lanza el pod de prueba.",
                        },
                        {
                            "title": "Escritura de fichero efímero",
                            "code": "kubectl exec -it ephemeral-test -n modulo-storage \\\n  -- sh -c 'echo \"Dato sensible\" > /tmp/datos.txt && \\\n  cat /tmp/datos.txt'",
                            "desc": "Escribe en la capa COW del contenedor.",
                        },
                        {
                            "title": "Forzar reinicio del proceso",
                            "code": "kubectl exec -it ephemeral-test -n modulo-storage -- kill 1",
                            "desc": "Mata el PID 1 provocando que kubelet reinicie el contenedor.",
                        },
                        {
                            "title": "Comprobación de pérdida de datos",
                            "code": "sleep 3 && \\\n  kubectl exec -it ephemeral-test -n modulo-storage -- \\\n    ls -l /tmp/datos.txt 2>&1 || \\\n    echo 'Fichero desaparecido como se esperaba'",
                            "desc": "Demuestra la necesidad de persistencia externa.",
                        },
                    ],
                    "gotcha": "La capa de escritura de un contenedor Docker/containerd (overlayFS) se descarta por completo cada vez que el contenedor se reinicia o se recrea el Pod.",
                }
            },
            {
                "id": "ex-040-2",
                "number": "40.2",
                "title": "Uso de volumen emptyDir en memoria RAM (medium: Memory)",
                "objective": "Crear un volumen de intercambio ultrarrápido respaldado por tmpfs.",
                "statement": "Cree un Pod llamado `ram-volume-pod` que monte un volumen `emptyDir` configurado con `medium: Memory` en `/cache`.",
                "constraints": "Verifique mediante el comando `df -h` dentro del contenedor que el punto de montaje es de tipo `tmpfs`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Manifiesto con emptyDir en RAM",
                            "code": "cat << 'INNER_EOF' | kubectl apply -f -\napiVersion: v1\nkind: Pod\nmetadata:\n  name: ram-volume-pod\n  namespace: modulo-storage\nspec:\n  volumes:\n  - name: cache-vol\n    emptyDir:\n      medium: Memory\n      sizeLimit: 64Mi\n  containers:\n  - name: app\n    image: busybox:1.36\n    command: ['sleep', '3600']\n    volumeMounts:\n    - name: cache-vol\n      mountPath: /cache\nINNER_EOF",
                            "desc": "Despliega el pod con volumen tmpfs en RAM.",
                        },
                        {
                            "title": "Comprobación del tipo de sistema de ficheros",
                            "code": "kubectl exec -it ram-volume-pod -n modulo-storage -- df -h /cache",
                            "desc": "Muestra Filesystem 'tmpfs' montado en /cache.",
                        },
                        {
                            "title": "Limpieza",
                            "code": "kubectl delete pod ephemeral-test ram-volume-pod -n modulo-storage --now",
                            "desc": "Limpia los pods temporales.",
                        },
                    ],
                    "gotcha": "Los volúmenes `emptyDir` con `medium: Memory` consumen la cuota de memoria RAM del Pod; si excede el `sizeLimit`, el pod puede ser expulsado por OOMKilled.",
                }
            },
        ]
    },
    {
        "slide_num": 41,
        "slide_title": "Arquitectura CSI (Container Storage Interface)",
        "badge": "MÓDULO 04 • ARQUITECTURA CSI",
        "module_name": "MÓDULO 04",
        "exercises": [
            {
                "id": "ex-041-1",
                "number": "41.1",
                "title": "Inspección de objetos CSINode y topología de almacenamiento",
                "objective": "Examinar los identificadores de nodo asignados por los drivers CSI en cada host.",
                "statement": "Consulte los objetos `csinode` del clúster y verifique si existen drivers CSI registrados en cada nodo.",
                "constraints": "Utilice `kubectl get csinode`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Listado de objetos CSINode",
                            "code": "kubectl get csinodes",
                            "desc": "Lista los nodos registrados en la API de CSINode.",
                        },
                        {
                            "title": "Detalle de límites por nodo",
                            "code": "kubectl get csinode -o yaml 2>/dev/null | \\\n  grep -A 4 -E 'drivers:|allocatable:' || \\\n  echo 'Sin drivers CSI externos registrados'",
                            "desc": "Muestra drivers o informa de su ausencia.",
                        },
                    ],
                    "gotcha": "Nota de entorno: Este clúster no dispone de drivers CSI externos (como EBS, Ceph o hostpath-csi). El almacenamiento dinámico lo gestiona `rancher/local-path-provisioner/v0.0.37` mediante montajes locales directos en los nodos Ubuntu 22.04.",
                }
            },
            {
                "id": "ex-041-2",
                "number": "41.2",
                "title": "Auditoría del aprovisionador dinámico: Rancher Local Path Provisioner",
                "objective": "Identificar el controlador de almacenamiento local instalado en el clúster.",
                "statement": "Compruebe los drivers CSI con `kubectl get csidrivers` y verifique la presencia del pod de `rancher/local-path-provisioner` en `local-path-storage`.",
                "constraints": "Filtre por el namespace del aprovisionador local.",
                "solution": {
                    "steps": [
                        {
                            "title": "Búsqueda de drivers CSI",
                            "code": "kubectl get csidrivers 2>/dev/null || \\\n  echo 'No resources found (sin drivers CSI externos instalados)'",
                            "desc": "Verifica que no hay drivers CSI registrados en el clúster.",
                        },
                        {
                            "title": "Inspección del pod del Local Path Provisioner",
                            "code": "kubectl get pods -n local-path-storage -o wide",
                            "desc": "Muestra el pod local-path-provisioner/v0.0.37 en ejecución.",
                        },
                    ],
                    "gotcha": "Nota de entorno: En este clúster no hay drivers CSI instalados (`kubectl get csidrivers` devuelve vacío). El aprovisionamiento dinámico de volúmenes lo realiza el controlador `local-path-provisioner` de Rancher montando directorios locales en los nodos.",
                }
            },
        ]
    },
    {
        "slide_num": 42,
        "slide_title": "Modos de Acceso a Volúmenes (AccessModes)",
        "badge": "MÓDULO 04 • ACCESS MODES",
        "module_name": "MÓDULO 04",
        "exercises": [
            {
                "id": "ex-042-1",
                "number": "42.1",
                "title": "Creación de un PersistentVolume con modo ReadWriteOnce (RWO)",
                "objective": "Configurar un volumen exclusivo para montaje de lectura y escritura en un único nodo a la vez.",
                "statement": "Cree un PersistentVolume manual llamado `pv-manual-rwo` de 1Gi con modo de acceso `ReadWriteOnce`, `persistentVolumeReclaimPolicy: Retain` y tipo `hostPath` en `/mnt/data-rwo`.",
                "constraints": "El recurso debe alcanzar el estado `Available`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Manifiesto del PV RWO",
                            "code": "cat << 'INNER_EOF' | kubectl apply -f -\napiVersion: v1\nkind: PersistentVolume\nmetadata:\n  name: pv-manual-rwo\nspec:\n  capacity:\n    storage: 1Gi\n  accessModes:\n  - ReadWriteOnce\n  persistentVolumeReclaimPolicy: Retain\n  storageClassName: manual-storage\n  hostPath:\n    path: /tmp/data-rwo\nINNER_EOF",
                            "desc": "Crea el PV estático.",
                        },
                        {
                            "title": "Comprobación de estado Available",
                            "code": "kubectl get pv pv-manual-rwo",
                            "desc": "STATUS debe ser 'Available' esperando un claim.",
                        },
                    ],
                    "gotcha": "`ReadWriteOnce` (RWO) significa montable por un ÚNICO nodo a la vez. Múltiples pods en el MISMO nodo pueden montarlo, pero ningún pod en otro nodo podrá acceder.",
                }
            },
            {
                "id": "ex-042-2",
                "number": "42.2",
                "title": "Comprensión de los modos RWX y ReadWriteOncePod (RWOP)",
                "objective": "Distinguir entre almacenamiento en bloque (RWO), sistemas distribuidos compartidos (RWX) y bloqueo a nivel de pod.",
                "statement": "Consulte la documentación de los 4 modos de acceso soportados en K8s mediante `kubectl explain pv.spec.accessModes` e identifique la versión mínima requerida para `ReadWriteOncePod`.",
                "constraints": "Documente la diferencia entre RWO y RWOP.",
                "solution": {
                    "steps": [
                        {
                            "title": "Consulta del esquema de accessModes",
                            "code": "kubectl explain pv.spec.accessModes",
                            "desc": "Explica ReadWriteOnce, ReadOnlyMany, ReadWriteMany y ReadWriteOncePod.",
                        },
                        {
                            "title": "Validación de diferencias",
                            "code": "echo 'RWO: Montable por 1 solo nodo. RWX: Montable por N nodos'\necho 'simultáneamente (NFS/Ceph). RWOP: Montable por 1 único Pod'\necho '  en todo el'\necho 'clúster (v1.27+)'",
                            "desc": "Resumen técnico de diseño.",
                        },
                    ],
                    "gotcha": "EBS de AWS o Persistent Disk de GCP no soportan `ReadWriteMany` de forma nativa por ser discos en bloque; para RWX se requiere EFS, Filestore o un servidor NFS.",
                }
            },
        ]
    },
    {
        "slide_num": 43,
        "slide_title": "PV y PVC: La Abstracción del Almacenamiento",
        "badge": "MÓDULO 04 • PV & PVC",
        "module_name": "MÓDULO 04",
        "exercises": [
            {
                "id": "ex-043-1",
                "number": "43.1",
                "title": "Aprovisionamiento de un PVC y vinculación con PV estático",
                "objective": "Comprobar el algoritmo de emparejamiento entre un claim y un volumen disponible.",
                "statement": "Cree un PersistentVolumeClaim llamado `pvc-manual` en `modulo-storage` solicitando 500Mi con `storageClassName: manual-storage` y modo `ReadWriteOnce`.",
                "constraints": "Debe enlazarse automáticamente al `pv-manual-rwo` pasando a estado `Bound`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Manifiesto del PVC",
                            "code": "cat << 'INNER_EOF' | kubectl apply -f -\napiVersion: v1\nkind: PersistentVolumeClaim\nmetadata:\n  name: pvc-manual\n  namespace: modulo-storage\nspec:\n  accessModes:\n  - ReadWriteOnce\n  storageClassName: manual-storage\n  resources:\n    requests:\n      storage: 500Mi\nINNER_EOF",
                            "desc": "Aplica la solicitud de volumen.",
                        },
                        {
                            "title": "Verificación del enlace Bound",
                            "code": "kubectl get pvc pvc-manual -n modulo-storage",
                            "desc": "STATUS debe cambiar a 'Bound' y VOLUME a 'pv-manual-rwo'.",
                        },
                        {
                            "title": "Verificación del estado del PV",
                            "code": "kubectl get pv pv-manual-rwo",
                            "desc": "El PV pasa de Available a Bound y refleja el CLAIM asignado.",
                        },
                    ],
                    "gotcha": "Aunque el PVC solicite 500Mi, se le asigna el PV completo de 1Gi; no existe particionado de PersistentVolumes en Kubernetes.",
                }
            },
            {
                "id": "ex-043-2",
                "number": "43.2",
                "title": "Consumo del PVC en un Pod de base de datos simulada",
                "objective": "Montar el PVC en el sistema de archivos de un pod y verificar la persistencia.",
                "statement": "Despliegue un Pod llamado `storage-consumer` que monte el PVC `pvc-manual` en `/var/lib/data` y escriba una marca temporal.",
                "constraints": "Verifique que el fichero se genera con éxito en el volumen montado.",
                "solution": {
                    "steps": [
                        {
                            "title": "Manifiesto del Pod con volumen PVC",
                            "code": "cat << 'INNER_EOF' | kubectl apply -f -\napiVersion: v1\nkind: Pod\nmetadata:\n  name: storage-consumer\n  namespace: modulo-storage\nspec:\n  volumes:\n  - name: persistent-storage\n    persistentVolumeClaim:\n      claimName: pvc-manual\n  containers:\n  - name: db\n    image: busybox:1.36\n    command: [\"sh\", \"-c\"]\n    args:\n    - \"echo 'Datos guardados' > /var/lib/data/db.dump; sleep 3600\"\n    volumeMounts:\n    - name: persistent-storage\n      mountPath: /var/lib/data\nINNER_EOF",
                            "desc": "Monta el PVC en /var/lib/data.",
                        },
                        {
                            "title": "Lectura del fichero generado",
                            "code": "sleep 2 && \\\n  kubectl exec -it storage-consumer -n modulo-storage -- \\\n    cat /var/lib/data/db.dump",
                            "desc": "Muestra el contenido persistido en el volumen.",
                        },
                    ],
                    "gotcha": "Si el PV y el Pod están en nodos distintos y el volumen es un hostPath local, el pod fallará al arrancar por no encontrar el directorio.",
                }
            },
        ]
    },
    {
        "slide_num": 44,
        "slide_title": "Políticas de Retención de Volúmenes",
        "badge": "MÓDULO 04 • POLÍTICAS DE RETENCIÓN",
        "module_name": "MÓDULO 04",
        "exercises": [
            {
                "id": "ex-044-1",
                "number": "44.1",
                "title": "Comprobación del ciclo de vida con política Retain (estado Released)",
                "objective": "Asegurar que al eliminar un PVC los datos del PV se conservan intactos.",
                "statement": "Elimine el pod `storage-consumer` y el PVC `pvc-manual`. Compruebe que el PV `pv-manual-rwo` no se borra y pasa a estado `Released`.",
                "constraints": "El PV no debe ser reutilizable automáticamente por otro claim hasta que se limpie su claimRef.",
                "solution": {
                    "steps": [
                        {
                            "title": "Eliminación del Pod y PVC",
                            "code": "kubectl delete pod storage-consumer -n modulo-storage --now && \\\n  kubectl delete pvc pvc-manual -n modulo-storage",
                            "desc": "Elimina el consumidor y su reclamo.",
                        },
                        {
                            "title": "Comprobación del estado Released del PV",
                            "code": "kubectl get pv pv-manual-rwo",
                            "desc": "STATUS debe ser 'Released' conservando sus datos intactos.",
                        },
                        {
                            "title": "Inspección de claimRef residual",
                            "code": "kubectl get pv pv-manual-rwo -o jsonpath='{.spec.claimRef.name}'",
                            "desc": "Muestra que sigue apuntando al claim eliminado impidiendo reasignación.",
                        },
                    ],
                    "gotcha": "Un PV en estado `Released` no puede ser vinculado por un nuevo PVC hasta que un administrador elimine manualmente el campo `spec.claimRef` o limpie los datos.",
                }
            },
            {
                "id": "ex-044-2",
                "number": "44.2",
                "title": "Recuperación y reciclaje manual de un PV en estado Released",
                "objective": "Rehabilitar un volumen liberado para devolverlo al estado Available.",
                "statement": "Modifique el PV `pv-manual-rwo` mediante `kubectl patch` para eliminar la referencia `spec.claimRef` y verificar que vuelve a estar `Available`.",
                "constraints": "Debe poder ser consumido por un nuevo PVC.",
                "solution": {
                    "steps": [
                        {
                            "title": "Eliminación de la referencia claimRef",
                            "code": "kubectl patch pv pv-manual-rwo -p '{\"spec\":{\"claimRef\":null}}'",
                            "desc": "Libera el candado de asignación.",
                        },
                        {
                            "title": "Verificación de estado Available",
                            "code": "kubectl get pv pv-manual-rwo",
                            "desc": "El STATUS regresa a 'Available' listo para ser reutilizado.",
                        },
                    ],
                    "gotcha": "Con la política `Delete` (habitual en cloud), al borrar el PVC el disco subyacente de AWS/GCP se destruye automáticamente junto con todos sus datos.",
                }
            },
        ]
    },
    {
        "slide_num": 45,
        "slide_title": "StorageClass: El Motor de Aprovisionamiento Dinámico",
        "badge": "MÓDULO 04 • STORAGECLASS",
        "module_name": "MÓDULO 04",
        "exercises": [
            {
                "id": "ex-045-1",
                "number": "45.1",
                "title": "Identificación de la StorageClass predeterminada del clúster",
                "objective": "Auditar qué clase de almacenamiento gestiona las peticiones de PVC que no especifican clase.",
                "statement": "Consulte todas las StorageClasses instaladas e identifique cuál contiene la anotación `storageclass.kubernetes.io/is-default-class: 'true'`.",
                "constraints": "Utilice `kubectl get sc`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Listado de StorageClasses",
                            "code": "kubectl get sc",
                            "desc": "Muestra las clases disponibles y marca con (default) la predeterminada.",
                        },
                        {
                            "title": "Extracción del provisioner por defecto",
                            "code": "JP='{.items[?(@.metadata.annotations.'\nJP+='storageclass\\.kubernetes\\.io/is-default-class==\"true\")].provisioner}'\nkubectl get sc -o jsonpath=\"$JP\"",
                            "desc": "Muestra rancher.io/local-path como provisioner automático.",
                        },
                    ],
                    "gotcha": "La StorageClass predeterminada del clúster es `local-path` con provisioner `rancher.io/local-path` gestionado por `rancher/local-path-provisioner/v0.0.37`.",
                }
            },
            {
                "id": "ex-045-2",
                "number": "45.2",
                "title": "Aprovisionamiento dinámico de un volumen mediante PVC sin clase explícita",
                "objective": "Observar cómo el storage provisioner crea el PV y el directorio en el nodo automáticamente.",
                "statement": "Cree un PVC llamado `pvc-dynamic-test` de 250Mi en `modulo-storage` y despliegue un pod consumidor para activar el enlazado (`WaitForFirstConsumer`).",
                "constraints": "El PVC debe alcanzar el estado `Bound`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Manifiesto de PVC dinámico",
                            "code": "cat << 'INNER_EOF' | kubectl apply -f -\napiVersion: v1\nkind: PersistentVolumeClaim\nmetadata:\n  name: pvc-dynamic-test\n  namespace: modulo-storage\nspec:\n  accessModes:\n  - ReadWriteOnce\n  resources:\n    requests:\n      storage: 250Mi\nINNER_EOF",
                            "desc": "Solicita volumen apoyándose en la clase local-path por defecto.",
                        },
                        {
                            "title": "Despliegue del pod consumidor",
                            "code": "cat << 'INNER_EOF' | kubectl apply -f -\napiVersion: v1\nkind: Pod\nmetadata:\n  name: test-consumer\n  namespace: modulo-storage\nspec:\n  volumes:\n  - name: d-vol\n    persistentVolumeClaim:\n      claimName: pvc-dynamic-test\n  containers:\n  - name: app\n    image: busybox:1.36\n    command: [\"sleep\", \"3600\"]\n    volumeMounts:\n    - name: d-vol\n      mountPath: /data\nINNER_EOF",
                            "desc": "El pod activa el aprovisionamiento dinámico en el nodo asignado.",
                        },
                        {
                            "title": "Comprobación de PV autogenerado",
                            "code": "kubectl get pvc pvc-dynamic-test -n modulo-storage",
                            "desc": "Muestra STATUS Bound con un volumen local-path enlazado.",
                        },
                        {
                            "title": "Limpieza",
                            "code": "kubectl delete pod test-consumer -n modulo-storage --now && \\\n  kubectl delete pvc pvc-dynamic-test -n modulo-storage",
                            "desc": "Elimina el consumidor y destruye el PVC.",
                        },
                    ],
                    "gotcha": "El provisioner `rancher.io/local-path` utiliza `volumeBindingMode: WaitForFirstConsumer`. El PVC permanece en `Pending` hasta que un Pod lo solicita; en ese instante se crea el directorio local en el nodo asignado y el PVC pasa a `Bound`.",
                }
            },
        ]
    },
    {
        "slide_num": 46,
        "slide_title": "StorageClass en Cloud y On-Premise con NFS",
        "badge": "MÓDULO 04 • STORAGECLASS",
        "module_name": "MÓDULO 04",
        "exercises": [
            {
                "id": "ex-046-1",
                "number": "46.1",
                "title": "Creación de una StorageClass con modo WaitForFirstConsumer",
                "objective": "Retrasar el aprovisionamiento del volumen hasta que el Pod sea asignado a un nodo específico.",
                "statement": "Cree una StorageClass llamada `sc-delayed-binding` con `volumeBindingMode: WaitForFirstConsumer` y `reclaimPolicy: Delete`.",
                "constraints": "Compruebe los parámetros con `kubectl get sc`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Manifiesto de StorageClass personalizada",
                            "code": "cat << 'INNER_EOF' | kubectl apply -f -\napiVersion: storage.k8s.io/v1\nkind: StorageClass\nmetadata:\n  name: sc-delayed-binding\nprovisioner: rancher.io/local-path # provisioner de Rancher\nvolumeBindingMode: WaitForFirstConsumer\nreclaimPolicy: Delete\nINNER_EOF",
                            "desc": "Crea la clase con binding retardado.",
                        },
                        {
                            "title": "Inspección de modo de binding",
                            "code": "kubectl get sc sc-delayed-binding",
                            "desc": "Muestra VOLUMEBINDINGMODE: WaitForFirstConsumer.",
                        },
                    ],
                    "gotcha": "`WaitForFirstConsumer` es crítico en entornos multizona (AWS AZs); evita que se cree un disco en us-east-1a cuando el scheduler decide colocar el Pod en us-east-1b.",
                }
            },
            {
                "id": "ex-046-2",
                "number": "46.2",
                "title": "Demostración del estado Pending del PVC hasta la llegada del Pod",
                "objective": "Verificar que el PVC no se aprovisiona inmediatamente en modo WaitForFirstConsumer.",
                "statement": "Cree un PVC llamado `pvc-delayed` solicitando 100Mi con `storageClassName: sc-delayed-binding` y verifique que permanece en estado `Pending`.",
                "constraints": "Analice los eventos del PVC con `kubectl describe`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Creación de PVC con binding retardado",
                            "code": "cat << 'INNER_EOF' | kubectl apply -f -\napiVersion: v1\nkind: PersistentVolumeClaim\nmetadata:\n  name: pvc-delayed\n  namespace: modulo-storage\nspec:\n  accessModes:\n  - ReadWriteOnce\n  storageClassName: sc-delayed-binding\n  resources:\n    requests:\n      storage: 100Mi\nINNER_EOF",
                            "desc": "Crea el PVC.",
                        },
                        {
                            "title": "Comprobación de estado Pending",
                            "code": "kubectl get pvc pvc-delayed -n modulo-storage",
                            "desc": "Muestra STATUS Pending.",
                        },
                        {
                            "title": "Inspección del evento de espera",
                            "code": "kubectl describe pvc pvc-delayed -n modulo-storage | \\\n  grep 'WaitForFirstConsumer'",
                            "desc": "Informa 'waiting for first consumer to be created before binding'.",
                        },
                        {
                            "title": "Limpieza",
                            "code": "kubectl delete pvc pvc-delayed -n modulo-storage && \\\n  kubectl delete sc sc-delayed-binding",
                            "desc": "Limpia los recursos de prueba.",
                        },
                    ],
                    "gotcha": "Si ve un PVC en estado Pending con WaitForFirstConsumer, no es un error; simplemente está esperando a que un Pod lo monte en su sección `volumes`.",
                }
            },
        ]
    },
    {
        "slide_num": 47,
        "slide_title": "Manifiesto de PVC y Consumo en el Pod",
        "badge": "MÓDULO 04 • PERSISTENCIA",
        "module_name": "MÓDULO 04",
        "exercises": [
            {
                "id": "ex-047-1",
                "number": "47.1",
                "title": "Uso de subPath para montar directorios aislados desde un mismo volumen",
                "objective": "Permitir que dos contenedores compartan un único PVC montando subdirectorios independientes.",
                "statement": "Despliegue un Pod llamado `subpath-demo` que monte el volumen `pv-manual-rwo` en dos rutas distintas (`/data/mysql` y `/data/logs`) utilizando la directiva `subPath`.",
                "constraints": "Utilice `volumeMounts[].subPath`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Recreación del PVC para el ejercicio",
                            "code": "cat << 'INNER_EOF' | kubectl apply -f -\napiVersion: v1\nkind: PersistentVolumeClaim\nmetadata:\n  name: pvc-subpath\n  namespace: modulo-storage\nspec:\n  accessModes:\n  - ReadWriteOnce\n  storageClassName: manual-storage\n  resources:\n    requests:\n      storage: 500Mi\nINNER_EOF",
                            "desc": "Crea el PVC.",
                        },
                        {
                            "title": "Manifiesto del Pod con subPath",
                            "code": "cat << 'INNER_EOF' | kubectl apply -f -\napiVersion: v1\nkind: Pod\nmetadata:\n  name: subpath-demo\n  namespace: modulo-storage\nspec:\n  volumes:\n  - name: shared-vol\n    persistentVolumeClaim:\n      claimName: pvc-subpath\n  containers:\n  - name: app\n    image: busybox:1.36\n    command: [\"sh\", \"-c\"]\n    args:\n    - |\n      echo \"Logs\" > /var/logs/app.log\n      echo \"DB data\" > /var/mysql/data.db\n      sleep 3600\n    volumeMounts:\n    - name: shared-vol\n      mountPath: /var/mysql\n      subPath: mysql-directory\n    - name: shared-vol\n      mountPath: /var/logs\n      subPath: logs-directory\nINNER_EOF",
                            "desc": "Aplica el pod con subPath.",
                        },
                        {
                            "title": "Comprobación de subdirectorios",
                            "code": "sleep 2 && \\\nkubectl exec -it subpath-demo -n modulo-storage \\\n  -- ls -la /var/mysql /var/logs",
                            "desc": "Verifica los dos puntos de montaje aislados.",
                        },
                    ],
                    "gotcha": "`subPath` evita que el montaje de un volumen sobrescriba ficheros existentes en la imagen del contenedor (como `/etc/nginx` o ficheros de configuración preinstalados).",
                }
            },
            {
                "id": "ex-047-2",
                "number": "47.2",
                "title": "Verificación de persistencia tras la destrucción completa del Pod",
                "objective": "Demostrar que los datos sobreviven a la muerte del pod y son legibles por un pod sucesor.",
                "statement": "Elimine el pod `subpath-demo` y levante un nuevo pod `reader-pod` montando el mismo PVC en `/recuperado`. Compruebe que los datos de `mysql-directory` siguen ahí.",
                "constraints": "El contenido del fichero `data.db` debe coincidir exactamente.",
                "solution": {
                    "steps": [
                        {
                            "title": "Destrucción del pod escritor",
                            "code": "kubectl delete pod subpath-demo -n modulo-storage --now",
                            "desc": "Elimina el contenedor.",
                        },
                        {
                            "title": "Despliegue del pod lector",
                            "code": "cat << 'INNER_EOF' | kubectl apply -f -\napiVersion: v1\nkind: Pod\nmetadata:\n  name: reader-pod\n  namespace: modulo-storage\nspec:\n  volumes:\n  - name: shared-vol\n    persistentVolumeClaim:\n      claimName: pvc-subpath\n  containers:\n  - name: reader\n    image: busybox:1.36\n    command: ['sh', '-c', 'cat /recuperado/data.db; sleep 3600']\n    volumeMounts:\n    - name: shared-vol\n      mountPath: /recuperado\n      subPath: mysql-directory\nINNER_EOF",
                            "desc": "Monta el mismo subPath.",
                        },
                        {
                            "title": "Validación de persistencia",
                            "code": "sleep 2 && kubectl logs reader-pod -n modulo-storage | grep 'DB data'",
                            "desc": "Confirma que los datos siguen existiendo intactos.",
                        },
                    ],
                    "gotcha": "Este principio garantiza que StatefulSets y bases de datos puedan actualizar sus pods sin riesgo de corrupción o pérdida de datos históricos.",
                }
            },
        ]
    },
    {
        "slide_num": 48,
        "slide_title": "Expansión Dinámica y VolumeSnapshots",
        "badge": "MÓDULO 04 • EXPANSION & SNAPSHOTS",
        "module_name": "MÓDULO 04",
        "exercises": [
            {
                "id": "ex-048-1",
                "number": "48.1",
                "title": "Verificación de la directiva allowVolumeExpansion en StorageClasses",
                "objective": "Comprobar si la clase de almacenamiento permite aumentar el tamaño de disco en caliente.",
                "statement": "Examine si la StorageClass predeterminada tiene habilitado el campo `allowVolumeExpansion: true` e intente parchearlo en caso de estar desactivado.",
                "constraints": "Utilice `kubectl get sc` o `kubectl patch`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Inspección de soporte de expansión",
                            "code": "COLS='NAME:.metadata.name,ALLOW_EXPANSION:.allowVolumeExpansion'\nkubectl get sc -o custom-columns=\"$COLS\"",
                            "desc": "Muestra true o false para cada clase.",
                        },
                        {
                            "title": "Habilitación de expansión en caliente",
                            "code": "SC_NAME=$(kubectl get sc -o jsonpath='{.items[0].metadata.name}') && \\\n  kubectl patch sc $SC_NAME -p '{\"allowVolumeExpansion\":true}'",
                            "desc": "Habilita la expansión dinámica en la StorageClass.",
                        },
                    ],
                    "gotcha": "Nota de entorno: El provisioner `rancher.io/local-path` no admite la expansión dinámica de volúmenes (`allowVolumeExpansion: true`). El tamaño queda delimitado a nivel de sistema de archivos del nodo sin capacidad de redimensionado en caliente.",
                }
            },
            {
                "id": "ex-048-2",
                "number": "48.2",
                "title": "Inspección de las CRDs de VolumeSnapshot en el clúster",
                "objective": "Comprobar la disponibilidad del stack de copias instantáneas de almacenamiento de Kubernetes.",
                "statement": "Compruebe si el clúster tiene instaladas las Custom Resource Definitions oficiales de `VolumeSnapshot`, `VolumeSnapshotContent` y `VolumeSnapshotClass`.",
                "constraints": "Liste las CRDs del grupo `snapshot.storage.k8s.io`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Consulta de CRDs de Snapshot",
                            "code": "kubectl get crd 2>/dev/null | grep 'snapshot.storage.k8s.io' || \\\n  echo 'CRDs de VolumeSnapshot no instaladas en este clúster'",
                            "desc": "Verifica volumesnapshots, volumesnapshotcontents y classes.",
                        },
                        {
                            "title": "Inspección de clases de snapshot",
                            "code": "kubectl get volumesnapshotclass 2>/dev/null || \\\n  echo 'VolumeSnapshotClasses no configuradas (sin snapshot-controller)'",
                            "desc": "Muestra los drivers capaces de generar snapshots instantáneos.",
                        },
                    ],
                    "gotcha": "Nota de entorno: Este clúster de prácticas no tiene instalado el controlador de instantáneas ni las CRDs de `VolumeSnapshot`. En entornos de producción se requiere desplegar el External Snapshotter de Kubernetes junto a un driver CSI compatible (como Ceph RBD, AWS EBS CSI o GCP PD CSI).",
                }
            },
        ]
    },
]
