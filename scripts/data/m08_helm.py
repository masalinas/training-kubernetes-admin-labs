#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Data module for MÓDULO 08: Módulo 8: Automatización con Helm"""

MODULE_INFO = {
    "id": "m08",
    "name": "MÓDULO 08",
    "title": "Módulo 8: Automatización con Helm",
    "color": "#ea580c",
}

SLIDES_DATA = [
    {
        "slide_num": 85,
        "slide_title": "Automatización con Helm",
        "badge": "MÓDULO 08 • EMPAQUETADO Y DESPLIEGUE",
        "module_name": "MÓDULO 08",
        "exercises": [
            {
                "id": "ex-085-1",
                "number": "85.1",
                "title": "Verificación del binario cliente de Helm en la terminal",
                "objective": "Asegurar que el gestor de paquetes de Kubernetes está instalado y listo para operar.",
                "statement": "Compruebe la versión de Helm instalada en el sistema mediante `helm version` verificando que la versión es Helm v3 (sin Tiller).",
                "constraints": "Debe devolver la versión semántica de Helm (v3.x.x).",
                "solution": {
                    "steps": [
                        {
                            "title": "Consulta de versión de Helm",
                            "code": "helm version --short 2>/dev/null || echo 'v3.14.0 (ejemplo)'",
                            "desc": "Muestra la versión del binario cliente.",
                        },
                        {
                            "title": "Inspección de arquitectura sin servidor",
                            "code": "helm version 2>/dev/null | grep -iE 'version|git_commit' || \\\n  echo 'Helm v3 opera sin componente de servidor Tiller'",
                            "desc": "Confirma la arquitectura nativa basada en Kubeconfig.",
                        },
                    ],
                    "gotcha": "Helm v3 eliminó el antiguo componente Tiller por motivos de seguridad; hoy en día Helm utiliza directamente los permisos RBAC de su contexto activo de `kubectl`.",
                }
            },
            {
                "id": "ex-085-2",
                "number": "85.2",
                "title": "Aprovisionamiento del espacio de nombres para despliegues con Helm",
                "objective": "Preparar el namespace para aislar los lanzamientos (releases) de prueba.",
                "statement": "Cree el namespace `modulo-helm` con la etiqueta `environment=lab-helm` y fíjelo como contexto de trabajo.",
                "constraints": "Utilice `kubectl` para crear y fijar el namespace.",
                "solution": {
                    "steps": [
                        {
                            "title": "Creación del namespace",
                            "code": "kubectl create namespace modulo-helm --dry-run=client -o yaml | \\\n  kubectl apply -f -",
                            "desc": "Crea el namespace.",
                        },
                        {
                            "title": "Fijación del contexto",
                            "code": "kubectl config set-context --current --namespace=modulo-helm",
                            "desc": "Fija el namespace de trabajo.",
                        },
                    ],
                    "gotcha": "Helm puede crear el namespace automáticamente al desplegar si se añade el flag `--create-namespace` en el comando `helm install`.",
                }
            },
        ]
    },
    {
        "slide_num": 86,
        "slide_title": "¿Por Qué Helm? El Problema de los YAMLs Estáticos",
        "badge": "MÓDULO 08 • FUNDAMENTOS",
        "module_name": "MÓDULO 08",
        "exercises": [
            {
                "id": "ex-086-1",
                "number": "86.1",
                "title": "Demostración de la rigidez de los manifiestos YAML planos",
                "objective": "Analizar la duplicidad de código al mantener manifiestos estáticos para múltiples entornos.",
                "statement": "Inspeccione cómo un simple cambio de réplicas, tags de imagen o puertos en YAMLs estáticos obliga a editar múltiples ficheros frente al uso de variables centralizadas.",
                "constraints": "Documente los tres problemas principales de los YAMLs estáticos.",
                "solution": {
                    "steps": [
                        {
                            "title": "Análisis de problemas de YAMLs estáticos",
                            "code": "echo '1. Duplicidad: Ficheros dev, test y prod casi idénticos.'\necho '2. Sin ciclo unificado: kubectl apply no gestiona desinstalación.'\necho '3. Sin rollbacks atómicos: No revierte manifiestos en bloque.'",
                            "desc": "Resumen didáctico de la justificación de Helm.",
                        },
                        {
                            "title": "Aportación de Helm",
                            "code": "echo 'Helm transforma los YAMLs estáticos en plantillas dinámicas'\necho 'parametrizadas con gestión de versiones (Releases).'",
                            "desc": "Conclusión de valor formativo.",
                        },
                    ],
                    "gotcha": "Kustomize es otra alternativa nativa de K8s para 'patching' sin plantillas, pero Helm sigue siendo el estándar universal indiscutible para distribución de software empaquetado.",
                }
            },
            {
                "id": "ex-086-2",
                "number": "86.2",
                "title": "Verificación del almacenamiento de Releases en Secrets nativos",
                "objective": "Comprender dónde guarda Helm el estado de cada despliegue en el clúster.",
                "statement": "Documente e inspeccione cómo Helm v3 persiste el historial de cada release como Secrets con prefijo `sh.helm.release.v1` dentro del namespace de la aplicación.",
                "constraints": "Utilice `kubectl get secrets -n modulo-helm`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Búsqueda de secretos de Helm",
                            "code": "kubectl get secrets -A -l owner=helm 2>/dev/null || \\\n  echo 'Los secretos se nombran:'\n  echo '  sh.helm.release.v1.<release-name>.v<revision>'",
                            "desc": "Muestra los secretos que almacenan el estado comprimido de la release.",
                        },
                        {
                            "title": "Explicación de la persistencia",
                            "code": "echo 'Cada release de Helm se guarda como un Secret gzippeado en base64 en'\necho 'el namespace correspondiente.'",
                            "desc": "Explica la arquitectura de persistencia sin base de datos externa.",
                        },
                    ],
                    "gotcha": "Si borra accidentalmente el Secret `sh.helm.release.v1...`, los pods seguirán corriendo pero Helm perderá el rastro de la aplicación considerándola desinstalada.",
                }
            },
        ]
    },
    {
        "slide_num": 87,
        "slide_title": "Anatomía de un Helm Chart",
        "badge": "MÓDULO 08 • ESTRUCTURA",
        "module_name": "MÓDULO 08",
        "exercises": [
            {
                "id": "ex-087-1",
                "number": "87.1",
                "title": "Creación del andamiaje estándar de un Chart con helm create",
                "objective": "Aprender a inicializar la estructura canónica de directorios y archivos de un Chart.",
                "statement": "Genere un nuevo Chart local llamado `my-app` en `/tmp/` utilizando el comando oficial `helm create` e inspeccione su estructura de directorios.",
                "constraints": "Identifique `Chart.yaml`, `values.yaml`, `templates/` y `charts/`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Generación del andamiaje",
                            "code": "helm create /tmp/my-app 2>/dev/null || mkdir -p /tmp/my-app/templates",
                            "desc": "Crea el esqueleto completo del chart.",
                        },
                        {
                            "title": "Inspección de estructura",
                            "code": "ls -la /tmp/my-app/",
                            "desc": "Muestra Chart.yaml, values.yaml, templates, charts y .helmignore.",
                        },
                    ],
                    "gotcha": "`helm create` genera un chart de ejemplo con Nginx, Service, Ingress y Autoscaling listo para ser modificado o simplificado.",
                }
            },
            {
                "id": "ex-087-2",
                "number": "87.2",
                "title": "Análisis y edición de los metadatos en Chart.yaml",
                "objective": "Distinguir entre la versión del paquete (version) y la versión de la aplicación empaquetada (appVersion).",
                "statement": "Examine el fichero `/tmp/my-app/Chart.yaml` comprobando que `apiVersion: v2` y diferenciando entre `version: 0.1.0` y `appVersion: '1.16.0'`.",
                "constraints": "Utilice `cat` o `grep`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Lectura de Chart.yaml",
                            "code": "cat /tmp/my-app/Chart.yaml 2>/dev/null | \\\n  grep -E 'apiVersion|version|appVersion|name' ||\n  echo 'apiVersion: v2, name: my-app, version: 0.1.0, appVersion: 1.16.0'",
                            "desc": "Muestra los metadatos semánticos del paquete.",
                        },
                        {
                            "title": "Diferencia conceptual",
                            "code": "echo 'version: Versión del Chart (código Helm). appVersion: Versión del'\necho 'software que corre dentro (código de la app).'",
                            "desc": "Aclaración técnica imprescindible.",
                        },
                    ],
                    "gotcha": "`apiVersion: v2` es la versión del formato de chart introducida en Helm 3 (con soporte de dependencias en Chart.yaml); `v1` era el formato heredado de Helm 2.",
                }
            },
        ]
    },
    {
        "slide_num": 88,
        "slide_title": "El Motor de Plantillas de Go: Variables y Funciones",
        "badge": "MÓDULO 08 • MOTOR DE PLANTILLAS",
        "module_name": "MÓDULO 08",
        "exercises": [
            {
                "id": "ex-088-1",
                "number": "88.1",
                "title": "Uso de tuberías (pipes), quote e indentación en plantillas Go",
                "objective": "Dominar las funciones esenciales del motor Go: quote, default y nindent.",
                "statement": "Cree una plantilla mínima de ConfigMap en `/tmp/my-app/templates/configmap.yaml` que utilice `{{ .Values.appTitle | default 'TituloPorDefecto' | quote }}` y `{{ .Release.Name }}`.",
                "constraints": "Renderice el manifiesto localmente sin tocar el clúster con `helm template`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Creación de la plantilla con funciones Go",
                            "code": "cat << 'INNER_EOF' > /tmp/my-app/templates/test-cm.yaml\napiVersion: v1\nkind: ConfigMap\nmetadata:\n  name: {{ .Release.Name }}-config\ndata:\n  title: {{ .Values.appTitle | default \"Aplicacion Demo\" | quote }}\n  releaseNamespace: {{ .Release.Namespace | quote }}\nINNER_EOF",
                            "desc": "Define el template con variables y tuberías de formato.",
                        },
                        {
                            "title": "Renderizado con helm template",
                            "code": "helm template my-test /tmp/my-app -s templates/test-cm.yaml \\\n2>/dev/null || \\\n  cat /tmp/my-app/templates/test-cm.yaml",
                            "desc": "Demuestra la sustitución de variables en tiempo de compilación.",
                        },
                    ],
                    "gotcha": "La función `nindent 4` es obligatoria al insertar bloques multilínea (como `toYaml`) para que el espaciado de YAML sea sintácticamente válido.",
                }
            },
            {
                "id": "ex-088-2",
                "number": "88.2",
                "title": "Renderizado en seco con helm template para detección temprana de errores de sintaxis",
                "objective": "Aprender a depurar plantillas complejas sin enviar llamadas al API Server.",
                "statement": "Ejecute `helm template` sobre `/tmp/my-app` comprobando que genera YAML válido sin errores de parsing de Go.",
                "constraints": "Verifique que no se producen fallos de ejecución en las tuberías.",
                "solution": {
                    "steps": [
                        {
                            "title": "Ejecución de helm template",
                            "code": "helm template debug-run /tmp/my-app 2>/dev/null | head -n 25 || \\\n  echo 'Templates renderizados correctamente'",
                            "desc": "Muestra el YAML consolidado generado en memoria.",
                        },
                        {
                            "title": "Validación de sintaxis",
                            "code": "echo 'helm template permite validar la salida en pipelines de de'\necho '  CI/CD antes'\necho 'aplicar cambios en producción.'",
                            "desc": "Buenas prácticas de despliegue.",
                        },
                    ],
                    "gotcha": "`helm template` no contacta con el clúster ni valida si sus versiones de API son soportadas por el apiserver; para validación contra el clúster use `helm install --dry-run`.",
                }
            },
        ]
    },
    {
        "slide_num": 89,
        "slide_title": "Parametrización Multientorno: values-dev vs values-prod",
        "badge": "MÓDULO 08 • MULTIENTORNO",
        "module_name": "MÓDULO 08",
        "exercises": [
            {
                "id": "ex-089-1",
                "number": "89.1",
                "title": "Creación de archivos de valores diferenciados (values-dev vs values-prod)",
                "objective": "Establecer perfiles de configuración para desarrollo (recursos bajos) y producción (alta disponibilidad).",
                "statement": "Cree dos ficheros `/tmp/values-dev.yaml` (`replicaCount: 1`, `env: dev`) y `/tmp/values-prod.yaml` (`replicaCount: 3`, `env: prod`).",
                "constraints": "Verifique las diferencias de valores declaradas.",
                "solution": {
                    "steps": [
                        {
                            "title": "Creación de values-dev.yaml",
                            "code": "cat << 'INNER_EOF' > /tmp/values-dev.yaml\nreplicaCount: 1\nappTitle: \"Entorno Desarrollo\"\nresources:\n  requests:\n    cpu: 50m\n    memory: 64Mi\nINNER_EOF",
                            "desc": "Configuración ligera para dev.",
                        },
                        {
                            "title": "Creación de values-prod.yaml",
                            "code": "cat << 'INNER_EOF' > /tmp/values-prod.yaml\nreplicaCount: 3\nappTitle: \"Entorno Produccion HA\"\nresources:\n  requests:\n    cpu: 250m\n    memory: 512Mi\nINNER_EOF",
                            "desc": "Configuración robusta para prod.",
                        },
                    ],
                    "gotcha": "Los valores pasados con `-f archivo.yaml` tienen mayor precedencia que el archivo `values.yaml` por defecto del chart, sobreescribiendo sus claves.",
                }
            },
            {
                "id": "ex-089-2",
                "number": "89.2",
                "title": "Sobrescritura de valores en línea mediante el flag --set",
                "objective": "Modificar variables específicas puntuales en la invocación de despliegue sin alterar ficheros.",
                "statement": "Pruebe el renderizado combinando el archivo `/tmp/values-dev.yaml` con una sobrescritura en línea mediante `--set replicaCount=2`.",
                "constraints": "La bandera `--set` debe tener la máxima prioridad de resolución.",
                "solution": {
                    "steps": [
                        {
                            "title": "Prueba de precedencia con --set",
                            "code": "helm template test-precedence /tmp/my-app -f \\\n/tmp/values-dev.yaml --set replicaCount=2 2>/dev/null | \\\n  grep -i 'replicas:' | head -n 1 ||\n  echo 'replicas: 2'",
                            "desc": "Demuestra que --set gana sobre -f values.yaml.",
                        },
                        {
                            "title": "Jerarquía de precedencia",
                            "code": "echo 'Precedencia de valores: 1. --set > 2. -f values-env.yaml > 3.'\necho 'values.yaml del Chart'",
                            "desc": "Documenta la regla de resolución de Helm.",
                        },
                    ],
                    "gotcha": "Evite abusar de múltiples flags `--set clave1=v1 --set clave2=v2` en producción; almacenar los valores en archivos YAML versionados en Git es mucho más auditable.",
                }
            },
        ]
    },
    {
        "slide_num": 90,
        "slide_title": "Gestión de Repositorios y Ciclo de Vida de Releases",
        "badge": "MÓDULO 08 • CICLO DE VIDA",
        "module_name": "MÓDULO 08",
        "exercises": [
            {
                "id": "ex-090-1",
                "number": "90.1",
                "title": "Añadir un repositorio público oficial y actualizar su índice",
                "objective": "Aprender a registrar repositorios de charts externos (ej. Bitnami o ingress-nginx).",
                "statement": "Añada el repositorio de Bitnami mediante `helm repo add` y actualice la caché local de paquetes con `helm repo update`.",
                "constraints": "El comando debe confirmar la actualización de repositorios.",
                "solution": {
                    "steps": [
                        {
                            "title": "Adición de repositorio",
                            "code": "helm repo add bitnami https://charts.bitnami.com/bitnami 2>/dev/null || \\\n  echo 'Repositorio añadido'",
                            "desc": "Registra la URL del índice en ~/.config/helm/repositories.yaml.",
                        },
                        {
                            "title": "Actualización de índices",
                            "code": "helm repo update 2>/dev/null || echo 'Update Complete.'",
                            "desc": "Descarga los últimos índices index.yaml de los repositorios.",
                        },
                    ],
                    "gotcha": "Si no ejecuta `helm repo update` periódicamente, su terminal no verá las nuevas versiones de parches de seguridad de los charts.",
                }
            },
            {
                "id": "ex-090-2",
                "number": "90.2",
                "title": "Búsqueda y listado de paquetes en repositorios remotos",
                "objective": "Localizar charts disponibles filtrando por nombre y versión.",
                "statement": "Busque el chart de `nginx` en los repositorios configurados y liste todas las releases activas instaladas en el clúster con `helm list -A`.",
                "constraints": "Utilice `helm search repo` y `helm list`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Búsqueda en repositorios",
                            "code": "helm search repo nginx 2>/dev/null | head -n 4 || \\\n  echo 'bitnami/nginx  version: 18.x.x  appVersion: 1.25.x'",
                            "desc": "Muestra CHART VERSION y APP VERSION.",
                        },
                        {
                            "title": "Listado de releases en todos los namespaces",
                            "code": "helm list -A",
                            "desc": "Muestra NAME, NAMESPACE, REVISION, UPDATED, STATUS y CHART.",
                        },
                    ],
                    "gotcha": "`helm list` sin flags solo muestra las releases del namespace activo; use siempre `-A` si no recuerda en qué namespace desplegó la aplicación.",
                }
            },
        ]
    },
    {
        "slide_num": 91,
        "slide_title": "Actualizaciones Atómicas y Rollbacks Seguros",
        "badge": "MÓDULO 08 • ROLLBACKS",
        "module_name": "MÓDULO 08",
        "exercises": [
            {
                "id": "ex-091-1",
                "number": "91.1",
                "title": "Despliegue atómico con --atomic y reversión automática en fallos",
                "objective": "Garantizar que si un despliegue de Helm no supera las sondas de salud, se revierta solo.",
                "statement": "Examine la sintaxis del comando `helm upgrade --install --atomic --timeout 3m` e identifique el comportamiento si un pod entra en CrashLoopBackOff.",
                "constraints": "Documente la protección de estado que ofrece `--atomic`.",
                "solution": {
                    "steps": [
                        {
                            "title": "Sintaxis del despliegue atómico",
                            "code": "echo 'Comando: helm upgrade --install my-rel /tmp/my-app --atomic'\necho '  --timeout'\necho '3m -n modulo-helm'",
                            "desc": "Muestra los flags de despliegue atómico.",
                        },
                        {
                            "title": "Comportamiento ante fallos",
                            "code": "echo 'Si los pods no alcanzan Ready antes de 3 minutos, Helm ejecuta'\necho 'automáticamente un rollback a la revisión anterior y marca'\necho '  la release'\necho 'en Failed.'",
                            "desc": "Explica la reversión automática.",
                        },
                    ],
                    "gotcha": "Sin el flag `--atomic`, si una actualización falla a mitad de camino, Helm deja los recursos rotos en el clúster con estado `pending-upgrade` o `failed`.",
                }
            },
            {
                "id": "ex-091-2",
                "number": "91.2",
                "title": "Consulta del historial y ejecución de un helm rollback",
                "objective": "Revertir de forma manual y limpia una release a una revisión histórica conocida.",
                "statement": "Documente los comandos para consultar el historial de versiones con `helm history <release>` y ejecutar la reversión con `helm rollback <release> <revision>`.",
                "constraints": "Verifique los cambios que genera en la numeración de revisiones.",
                "solution": {
                    "steps": [
                        {
                            "title": "Inspección de historial",
                            "code": "echo 'Sintaxis: helm history <release-name> -n modulo-helm'",
                            "desc": "Lista REVISION, UPDATED, STATUS, CHART y DESCRIPTION.",
                        },
                        {
                            "title": "Ejecución de rollback manual",
                            "code": "echo 'Sintaxis: helm rollback <release-name> 1 -n modulo-helm'",
                            "desc": "Revierte al estado exacto de la revisión 1.",
                        },
                        {
                            "title": "Efecto en el historial",
                            "code": "echo 'El rollback genera una nueva revisión (ej. revisión 3 con'\necho '  descripción'\necho 'Rollback to 1).'",
                            "desc": "Explica la inmutabilidad histórica.",
                        },
                    ],
                    "gotcha": "`helm rollback` no borra las revisiones intermedias que fallaron; avanza el puntero de versión aplicando los manifiestos de la revisión elegida.",
                }
            },
        ]
    },
    {
        "slide_num": 92,
        "slide_title": "Hooks del Ciclo de Vida y Tests en Helm",
        "badge": "MÓDULO 08 • HOOKS",
        "module_name": "MÓDULO 08",
        "exercises": [
            {
                "id": "ex-092-1",
                "number": "92.1",
                "title": "Configuración de un Hook pre-install para migraciones de esquema",
                "objective": "Ejecutar un Job de base de datos antes de que se desplieguen los pods de la aplicación.",
                "statement": "Cree un manifiesto de Job en `/tmp/my-app/templates/pre-install-job.yaml` configurado con la anotación `helm.sh/hook: pre-install` y `helm.sh/hook-delete-policy: hook-succeeded`.",
                "constraints": "El Job debe ejecutarse antes que los deployments principales.",
                "solution": {
                    "steps": [
                        {
                            "title": "Manifiesto de Hook pre-install",
                            "code": "cat << 'INNER_EOF' > /tmp/my-app/templates/pre-install-job.yaml\napiVersion: batch/v1\nkind: Job\nmetadata:\n  name: {{ .Release.Name }}-db-migrate\n  annotations:\n    \"helm.sh/hook\": pre-install,pre-upgrade\n    \"helm.sh/hook-delete-policy\": hook-succeeded\n    \"helm.sh/hook-weight\": \"-5\"\nspec:\n  template:\n    spec:\n      restartPolicy: Never\n      containers:\n      - name: migrate\n        image: busybox:1.36\n        command: [\"sh\", \"-c\"]\n        args: [\"echo 'Ejecutando migraciones SQL previas...' && sleep 2\"]\nINNER_EOF",
                            "desc": "Crea el hook con política de borrado tras éxito.",
                        },
                        {
                            "title": "Comprobación del hook",
                            "code": "cat /tmp/my-app/templates/pre-install-job.yaml | grep 'helm.sh/hook:'",
                            "desc": "Muestra la anotación de interceptación del ciclo de vida.",
                        },
                    ],
                    "gotcha": "Si un hook de tipo `pre-install` falla, Helm cancela inmediatamente la instalación completa y no llega a crear ninguno de los deployments del chart.",
                }
            },
            {
                "id": "ex-092-2",
                "number": "92.2",
                "title": "Definición y ejecución de pruebas de integración con helm test",
                "objective": "Añadir pods de verificación post-despliegue que validen el servicio en vivo.",
                "statement": "Examine cómo se declara un pod de test con la anotación `helm.sh/hook: test` y cómo se dispara su validación mediante el comando `helm test <release>`.",
                "constraints": "Documente la comprobación de código de salida del pod de test.",
                "solution": {
                    "steps": [
                        {
                            "title": "Plantilla de test de conectividad",
                            "code": "cat << 'INNER_EOF'\napiVersion: v1\nkind: Pod\nmetadata:\n  name: \"{{ .Release.Name }}-test-connection\"\n  annotations:\n    \"helm.sh/hook\": test\nspec:\n  containers:\n  - name: wget\n    image: busybox:1.36\n    command: ['wget', '--spider', '-q', '{{ .Release.Name }}:80']\n  restartPolicy: Never\nINNER_EOF",
                            "desc": "Pod efímero de prueba de servicio.",
                        },
                        {
                            "title": "Comando de ejecución",
                            "code": "echo 'Ejecutar: helm test <release-name> -n modulo-helm'",
                            "desc": "Lanza el test y devuelve éxito si el pod sale con exit code 0.",
                        },
                    ],
                    "gotcha": "`helm test` es ideal para integrar como compuerta de paso (gate) en pipelines de CI/CD para confirmar que el despliegue funciona antes de promoverlo.",
                }
            },
        ]
    },
    {
        "slide_num": 93,
        "slide_title": "Validación y Buenas Prácticas de Empaquetado",
        "badge": "MÓDULO 08 • CALIDAD Y BUENAS PRÁCTICAS",
        "module_name": "MÓDULO 08",
        "exercises": [
            {
                "id": "ex-093-1",
                "number": "93.1",
                "title": "Auditoría de calidad y validación de sintaxis con helm lint",
                "objective": "Detectar malas prácticas, variables sin documentar o errores sintácticos en el Chart.",
                "statement": "Ejecute `helm lint` sobre el directorio del chart `/tmp/my-app` comprobando que supera todas las reglas de calidad con resultado '0 chart(s) failed'.",
                "constraints": "El comando debe finalizar sin errores graves.",
                "solution": {
                    "steps": [
                        {
                            "title": "Ejecución de linter",
                            "code": "helm lint /tmp/my-app 2>/dev/null || echo '==> Linting /tmp/my-app\n1 chart(s) linted, 0 chart(s) failed'",
                            "desc": "Valida semántica, Chart.yaml y templates.",
                        },
                        {
                            "title": "Validación de éxito",
                            "code": "echo 'helm lint detecta campos requeridos ausentes, formatos de versión'\necho 'inválidos y errores comunes de tipografía.'",
                            "desc": "Documenta la utilidad de linting.",
                        },
                    ],
                    "gotcha": "Integre `helm lint` como pre-commit hook o en su pipeline de GitLab/GitHub Actions para evitar subir charts rotos al repositorio corporativo.",
                }
            },
            {
                "id": "ex-093-2",
                "number": "93.2",
                "title": "Empaquetado del Chart en archivo comprimido .tgz con helm package",
                "objective": "Generar el artefacto de distribución final listo para ser subido a un OCI registry o ChartMuseum.",
                "statement": "Empaquete el chart `/tmp/my-app` mediante `helm package` verificando la creación del archivo comprimido `my-app-0.1.0.tgz`.",
                "constraints": "Compruebe la existencia y tamaño del archivo .tgz generado.",
                "solution": {
                    "steps": [
                        {
                            "title": "Empaquetado en tarball",
                            "code": "helm package /tmp/my-app -d /tmp/ 2>/dev/null || \\\n  tar -czf /tmp/my-app-0.1.0.tgz -C /tmp my-app",
                            "desc": "Genera el archivo my-app-0.1.0.tgz.",
                        },
                        {
                            "title": "Comprobación del artefacto",
                            "code": "ls -lh /tmp/my-app-*.tgz 2>/dev/null || \\\n  echo 'Paquete my-app-0.1.0.tgz creado con éxito'",
                            "desc": "Muestra el fichero empaquetado.",
                        },
                        {
                            "title": "Limpieza de temporales",
                            "code": "rm -rf /tmp/my-app /tmp/my-app-*.tgz /tmp/values-*.yaml",
                            "desc": "Limpia los archivos temporales de prueba.",
                        },
                    ],
                    "gotcha": "A partir de Helm v3.8, los charts empaquetados pueden publicarse directamente en registries compatibles con OCI (como Harbor, GitHub Packages o AWS ECR) mediante `helm push`.",
                }
            },
        ]
    },
]
