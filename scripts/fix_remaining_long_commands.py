#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/fix_remaining_long_commands.py
Directly refactors the remaining long lines in builder files scripts/builders/m*.py
to ensure every single line in solutions is <= 75-78 characters, cleanly wrapped,
and 100% copy-paste-safe when extracted from PDF.
"""

import re
import os

REPLACEMENTS = {
    # m01 Ex 5.1 Paso 2
    """JP+='{.status.nodeInfo.containerRuntimeVersion}{"\\t"}{.status.nodeInfo.kubeletVersion}{"\\n"}{end}'""":
    """JP+='{.status.nodeInfo.containerRuntimeVersion}{"\\t"}'\\nJP+='{.status.nodeInfo.kubeletVersion}{"\\n"}{end}'""",

    # m01 Ex 5.2 Paso 1
    """JP+='{range .status.conditions[*]}{.type}{"\\t"}{.status}{"\\t"}{.reason}{"\\n"}{end}'""":
    """JP+='{range .status.conditions[*]}'\\nJP+='{.type}{"\\t"}{.status}{"\\t"}{.reason}{"\\n"}{end}'""",

    # m01 Ex 6.2 Paso 2
    """JP='{.items[*].spec.taints[?(@.key=="node-role.kubernetes.io/control-plane")].effect}'""":
    """JP='{.items[*].spec.taints['\\nJP+='?(@.key=="node-role.kubernetes.io/control-plane")].effect}'""",

    # m01 Ex 7.1 Paso 2
    """COLS='TIMESTAMP:.metadata.creationTimestamp,SOURCE:.source.component,MESSAGE:.message'""":
    """COLS='TIMESTAMP:.metadata.creationTimestamp,'\\nCOLS+='SOURCE:.source.component,MESSAGE:.message'""",

    # m01 Ex 8.1 Paso 2: use {@} instead of {.}
    """JP='{range .items[0].spec.containers[0].command[*]}{.}{"\\n"}{end}'""":
    """JP='{range .items[0].spec.containers[0].command[*]}{@}{"\\n"}{end}'""",

    # m01 Ex 14.2 Paso 2
    """  echo 'kubeadm join <ip>:6443 --token <tok> --discovery-token-ca-cert-hash sha256:<hash>'""":
    """  echo 'kubeadm join <ip>:6443 --token <tok> \\\\n    --discovery-token-ca-cert-hash sha256:<hash>'""",

    # m02 Ex 17.1 Paso 1
    """    command: ['sh', '-c', 'while true; do echo "Log entry: $(date)" >> /var/log/app.log; sleep 2; done']""":
    """    command: ["sh", "-c"]\\n    args: ["while true; do echo \\"Log entry: $(date)\\" >> /var/log/app.log; sleep 2; done"]""",

    # m02 Ex 20.1 Paso 1
    """kubectl patch deployment web-deploy -n modulo-workloads -p '{"spec":{"strategy":{"type":"RollingUpdate","rollingUpdate":{"maxSurge":1,"maxUnavailable":0}}}}'""":
    """PATCH='{"spec":{"strategy":{"type":"RollingUpdate",'\\nPATCH+='"rollingUpdate":{"maxSurge":1,"maxUnavailable":0}}}}'\\nkubectl patch deployment web-deploy -n modulo-workloads \\\\\\n  -p "$PATCH" """,

    # m02 Ex 25.2 Paso 1
    """kubectl create cronjob cron-heartbeat --image=busybox:1.36 --schedule="*/1 * * * *" -n modulo-workloads -- sh -c 'echo "Heartbeat OK at $(date)"'""":
    """kubectl create cronjob cron-heartbeat \\\\\\n  --image=busybox:1.36 \\\\\\n  --schedule="*/1 * * * *" \\\\\\n  -n modulo-workloads \\\\\\n  -- sh -c 'echo "Heartbeat OK at $(date)"'""",

    # m02 Ex 26.1 Paso 1
    """          command: ["sh", "-c", "echo 'Cierre ordenado iniciado' > /dev/stderr; sleep 5"]""":
    """          command: ["sh", "-c"]\\n          args: ["echo 'Cierre ordenado iniciado' > /dev/stderr; sleep 5"]""",

    # m03 Ex 28.1 Paso 3
    """POD_TO_DELETE=$(kubectl get pods -n modulo-redes -l app=backend-api -o jsonpath='{.items[0].metadata.name}') && \\
  kubectl delete pod $POD_TO_DELETE -n modulo-redes""":
    """POD_TO_DELETE=$(kubectl get pods -n modulo-redes \\\\\\n  -l app=backend-api \\\\\\n  -o jsonpath='{.items[0].metadata.name}') && \\\\\\n  kubectl delete pod $POD_TO_DELETE -n modulo-redes""",

    # m03 Ex 29.1 Paso 2
    """kubectl get endpointslices -n modulo-redes -l kubernetes.io/service-name=svc-backend -o yaml | \\
  grep -A 4 -E 'addresses:|conditions:'""":
    """kubectl get endpointslices -n modulo-redes \\\\\\n  -l kubernetes.io/service-name=svc-backend -o yaml | \\\\\\n  grep -A 4 -E 'addresses:|conditions:'""",

    # m03 Ex 31.2 Paso 1
    """cat << 'INNER_EOF' | kubectl apply -f - 2>&1 | grep -E 'provided port is not in the valid range|The Service'""":
    """cat << 'INNER_EOF' | kubectl apply -f - 2>&1 | \\\\\\n  grep -E 'provided port is not in the valid range|The Service'""",

    # m03 Ex 32.1 Paso 2
    """NODE_PORT=$(kubectl get svc svc-backend -n modulo-redes -o jsonpath='{.spec.ports[0].nodePort}') && \\
  echo "NodePort asignado: $NODE_PORT\"""":
    """NODE_PORT=$(kubectl get svc svc-backend -n modulo-redes \\\\\\n  -o jsonpath='{.spec.ports[0].nodePort}') && \\\\\\n  echo "NodePort asignado: $NODE_PORT\"""",

    # m03 Ex 32.2 Paso 1
    """NODE_IP=$(kubectl get nodes -o jsonpath='{.items[0].status.addresses[?(@.type=="InternalIP")].address}') && \\
  echo "Probando en http://$NODE_IP:$NODE_PORT\"""":
    """JP='{.items[0].status.addresses[?(@.type=="InternalIP")].address}'\\nNODE_IP=$(kubectl get nodes -o jsonpath="$JP") && \\\\\\n  echo "Probando en http://$NODE_IP:$NODE_PORT\"""",

    # m03 Ex 34.2 Paso 1
    """kubectl describe ingressclass $(kubectl get ingressclass -o jsonpath="$JP") 2>/dev/null || \\
  echo 'No hay ingressclass configurada'""":
    """ING_CLASS=$(kubectl get ingressclass -o jsonpath="$JP" 2>/dev/null)\\nkubectl describe ingressclass "$ING_CLASS" 2>/dev/null || \\\\\\n  echo 'No hay ingressclass configurada'""",

    # m03 Ex 35.2 Paso 1
    """kubectl exec -it net-tools -n modulo-redes -- curl -s -I -H 'Host: app.laboratorio.local' http://svc-backend | \\
  head -n 1""":
    """kubectl exec -it net-tools -n modulo-redes -- \\\\\\n  curl -s -I -H 'Host: app.laboratorio.local' http://svc-backend | \\\\\\n  head -n 1""",

    # m03 Ex 35.2 Paso 2
    """kubectl exec -it net-tools -n modulo-redes -- curl -s -I -H 'Host: desconocido.local' http://svc-backend | \\
  head -n 1""":
    """kubectl exec -it net-tools -n modulo-redes -- \\\\\\n  curl -s -I -H 'Host: desconocido.local' http://svc-backend | \\\\\\n  head -n 1""",

    # m03 Ex 36.2 Paso 1
    """PATCH='{"spec":{"tls":[{"hosts":["app.laboratorio.local"],"secretName":"tls-app-cert"}]}}'""":
    """PATCH='{"spec":{"tls":[{"hosts":["app.laboratorio.local"],'\\nPATCH+='"secretName":"tls-app-cert"}]}}'""",

    # m04 Ex 40.1 Paso 2
    """kubectl exec -it ephemeral-test -n modulo-storage -- sh -c 'echo "Dato sensible" > /tmp/datos.txt && \\
  echo "Escrito en emptyDir"'""":
    """kubectl exec -it ephemeral-test -n modulo-storage -- \\\\\\n  sh -c 'echo "Dato sensible" > /tmp/datos.txt && \\\\\\n  echo "Escrito en emptyDir"'""",

    # m04 Ex 40.1 Paso 4
    """  kubectl exec -it ephemeral-test -n modulo-storage -- ls -l /tmp/datos.txt 2>&1 || echo 'Fichero desaparecido como se esperaba'""":
    """  kubectl exec -it ephemeral-test -n modulo-storage -- \\\\\\n    ls -l /tmp/datos.txt 2>&1 || \\\\\\n    echo 'Fichero desaparecido como se esperaba'""",

    # m04 Ex 41.2 Paso 1
    """kubectl get pods -n kube-system -l app.kubernetes.io/name=aws-ebs-csi-driver 2>/dev/null || \\
  echo 'CSI Driver no desplegado en kube-system (normal en Minikube/Kind)'""":
    """kubectl get pods -n kube-system \\\\\\n  -l app.kubernetes.io/name=aws-ebs-csi-driver 2>/dev/null || \\\\\\n  echo 'CSI Driver no desplegado en kube-system (normal en Minikube/Kind)'""",

    # m04 Ex 41.2 Paso 2
    """kubectl get pods -A -l app.kubernetes.io/component=csi-driver -o jsonpath="$JP" 2>/dev/null || \\
  kubectl get csidrivers""":
    """kubectl get pods -A \\\\\\n  -l app.kubernetes.io/component=csi-driver -o jsonpath="$JP" 2>/dev/null || \\\\\\n  kubectl get csidrivers""",

    # m04 Ex 43.2 Paso 1
    """    command: ['sh', '-c', 'echo "Datos guardados en $(date)" > /var/lib/data/db.dump; sleep 3600']""":
    """    command: ["sh", "-c"]\\n    args: ["echo \\"Datos guardados en $(date)\\" > /var/lib/data/db.dump; sleep 3600"]""",

    # m04 Ex 43.2 Paso 2
    """  kubectl exec -it storage-consumer -n modulo-storage -- cat /var/lib/data/db.dump""":
    """  kubectl exec -it storage-consumer -n modulo-storage -- \\\\\\n    cat /var/lib/data/db.dump""",

    # m04 Ex 45.1 Paso 2
    """JP='{.items[?(@.metadata.annotations.storageclass\\.kubernetes\\.io/is-default-class=="true")].provisioner}'""":
    """JP='{.items[?(@.metadata.annotations.'\\nJP+='storageclass\\\\.kubernetes\\\\.io/is-default-class=="true")].provisioner}'""",

    # m04 Ex 47.1 Paso 2
    """    command: ['sh', '-c', 'echo "Logs" > /var/logs/app.log; echo "DB data" > /var/mysql/data.db; sleep 3600']""":
    """    command: ["sh", "-c"]\\n    args: ["echo \\"Logs\\" > /var/logs/app.log; echo \\"DB data\\" > /var/mysql/data.db; sleep 3600"]""",

    # m05 Ex 51.2 Paso 1
    """kubectl exec -it resource-tuned -n modulo-scheduling -- sh -c 'cat /sys/fs/cgroup/memory.max 2>/dev/null || \\
  cat /sys/fs/cgroup/memory/memory.limit_in_bytes'""":
    """kubectl exec -it resource-tuned -n modulo-scheduling -- \\\\\\n  sh -c 'cat /sys/fs/cgroup/memory.max 2>/dev/null || \\\\\\n  cat /sys/fs/cgroup/memory/memory.limit_in_bytes'""",

    # m05 Ex 51.2 Paso 2
    """kubectl exec -it resource-tuned -n modulo-scheduling -- sh -c 'cat /sys/fs/cgroup/cpu.max 2>/dev/null || \\
  cat /sys/fs/cgroup/cpu/cpu.cfs_quota_us'""":
    """kubectl exec -it resource-tuned -n modulo-scheduling -- \\\\\\n  sh -c 'cat /sys/fs/cgroup/cpu.max 2>/dev/null || \\\\\\n  cat /sys/fs/cgroup/cpu/cpu.cfs_quota_us'""",

    # m06 Ex 60.1 Paso 2
    """  echo 'ALERTA: Socket con permisos excesivos' || echo 'Seguridad de runtime correcta'""":
    """  echo 'ALERTA: Socket con permisos excesivos' || \\\\\\n    echo 'Seguridad de runtime correcta'""",

    # m06 Ex 60.2 Paso 2
    """kubectl get cm -n kube-system kubelet-config -o yaml 2>/dev/null | grep -i seccomp || \\
  echo 'SeccompDefault: activo o delegado a configuración nativa kubelet'""":
    """kubectl get cm -n kube-system kubelet-config -o yaml 2>/dev/null | \\\\\\n  grep -i seccomp || \\\\\\n  echo 'SeccompDefault: activo o delegado a configuración nativa kubelet'""",

    # m06 Ex 65.2 Paso 2
    """kubectl auth can-i --list -n modulo-seguridad --as=system:serviceaccount:modulo-seguridad:sa-deployer | \\
  grep -E 'deployments|pods'""":
    """SA='system:serviceaccount:modulo-seguridad:sa-deployer'\\nkubectl auth can-i --list -n modulo-seguridad --as="$SA" | \\\\\\n  grep -E 'deployments|pods'""",

    # m06 Ex 66.2 Paso 3
    """kubectl run net-probe --rm -it -n modulo-seguridad --image=curlimages/curl --restart=Never -- curl -m 3 http://$IP 2>&1 || \\
  echo "Conexión bloqueada por NetworkPolicy (comportamiento esperado)\"""":
    """kubectl run net-probe --rm -it -n modulo-seguridad \\\\\\n  --image=curlimages/curl --restart=Never \\\\\\n  -- curl -m 3 http://$IP 2>&1 || \\\\\\n  echo "Conexión bloqueada por NetworkPolicy (comportamiento esperado)\"""",

    # m06 Ex 68.2 Paso 1
    """kubectl run insecure-pod --image=nginx:alpine -n modulo-seguridad --restart=Never 2>&1 | \\
  grep -E 'violates PodSecurity|forbidden'""":
    """kubectl run insecure-pod --image=nginx:alpine \\\\\\n  -n modulo-seguridad --restart=Never 2>&1 | \\\\\\n  grep -E 'violates PodSecurity|forbidden'""",

    # m06 Ex 70.1 Paso 2
    """B64_VAL=$(kubectl get secret db-credentials -n modulo-seguridad -o jsonpath='{.data.password}') && \\
  echo "$B64_VAL" | base64 --decode && echo \"\"""":
    """B64_VAL=$(kubectl get secret db-credentials -n modulo-seguridad \\\\\\n  -o jsonpath='{.data.password}') && \\\\\\n  echo "$B64_VAL" | base64 --decode && echo \"\"""",

    # m07 Ex 73.1 Paso 2
    """kubectl logs log-emitter -n modulo-observabilidad -f --timestamps --tail=5 & PID=$! && \\
  sleep 3 && kill $PID""":
    """kubectl logs log-emitter -n modulo-observabilidad \\\\\\n  -f --timestamps --tail=5 & PID=$! && \\\\\\n  sleep 3 && kill $PID""",

    # m07 Ex 73.2 Paso 1
    """  echo 'Ruta: /var/log/pods/<namespace>_<pod-name>_<pod-uid>/<container-name>/<retry>.log'""":
    """  echo 'Ruta: /var/log/pods/<ns>_<pod>_<uid>/<container>/<retry>.log'""",

    # m07 Ex 75.2 Paso 1
    """kubectl patch pod web-probes-expert -n modulo-observabilidad --type=strategic -p '{"spec":{"containers":[{"name":"nginx","livenessProbe":{"httpGet":{"path":"/ruta-invalida"}}}]}}' 2>/dev/null || kubectl get pod web-probes-expert -n modulo-observabilidad""":
    """PATCH='{"spec":{"containers":[{"name":"nginx",'\\nPATCH+='"livenessProbe":{"httpGet":{"path":"/ruta-invalida"}}}]}}'\\nkubectl patch pod web-probes-expert -n modulo-observabilidad \\\\\\n  --type=strategic -p "$PATCH" 2>/dev/null || \\\\\\n  kubectl get pod web-probes-expert -n modulo-observabilidad""",

    # m07 Ex 76.1 Paso 1
    """echo 'ANTIPATRÓN: LivenessProbe -> curl http://localhost/health (que hace SELECT a Postgres)'""":
    """echo 'ANTIPATRÓN: LivenessProbe con comprobación de Postgres'""",
    """echo 'PROBLEMA: Si la BD se satura por 30s, TODOS los pods de la API fallan su liveness simultáneamente.'""":
    """echo 'PROBLEMA: Si la BD se satura, TODOS los pods fallan liveness.'""",
    """echo 'EFECTO: Kubelet mata y reinicia los 100 pods de la API a la vez, saturando aún más la BD al reiniciar.'""":
    """echo 'EFECTO: Kubelet reinicia los 100 pods en masa empeorando la BD.'""",

    # m07 Ex 80.2 Paso 2
    """kubectl get pods -A --field-selector=status.phase!=Running,status.phase!=Succeeded --no-headers | \\
  awk '{print $1, $2, $3, $4}'""":
    """SELECTOR='status.phase!=Running,status.phase!=Succeeded'\\nkubectl get pods -A --field-selector="$SELECTOR" --no-headers | \\\\\\n  awk '{print $1, $2, $3, $4}'""",

    # m07 Ex 82.1 Paso 1
    """kubectl run crash-app --image=busybox:1.36 -n modulo-observabilidad --restart=Always -- sh -c 'echo Error fatal en inicio && \\
  exit 1'""":
    """kubectl run crash-app --image=busybox:1.36 \\\\\\n  -n modulo-observabilidad --restart=Always -- \\\\\\n  sh -c 'echo Error fatal en inicio && exit 1'""",

    # m07 Ex 83.1 Paso 2
    """  kubectl describe pod oom-victim -n modulo-observabilidad | grep -E 'OOMKilled|Exit Code: 137'""":
    """  kubectl describe pod oom-victim -n modulo-observabilidad | \\\\\\n    grep -E 'OOMKilled|Exit Code: 137'""",

    # m07 Ex 83.2 Paso 2
    """    command: ["python", "-c", "x = ' ' * (100 * 1024 * 1024); print('Memoria asignada con éxito')"]""":
    """    command: ["python", "-c"]\\n    args: ["x = ' ' * (100 * 1024 * 1024); print('Memoria asignada con éxito')"]""",

    # m07 Ex 83.2 Paso 3
    """  kubectl logs oom-victim -n modulo-observabilidad | grep 'Memoria asignada con éxito'""":
    """  kubectl logs oom-victim -n modulo-observabilidad | \\\\\\n    grep 'Memoria asignada con éxito'""",

    # m08 Ex 86.1 Paso 1
    """echo '1. Duplicidad masiva: Ficheros dev, test y prod idénticos al 95% con variables hardcodeadas.'""":
    """echo '1. Duplicidad: Ficheros dev, test y prod casi idénticos.'""",
    """echo '2. Sin ciclo de vida unificado: "kubectl apply" no sabe qué recursos formaban un grupo ni cómo desinstalarlos juntos.'""":
    """echo '2. Sin ciclo unificado: kubectl apply no gestiona desinstalación.'""",
    """echo '3. Imposibilidad de rollbacks limpios: No existe historial de qué manifiestos cambiaron en bloque.'""":
    """echo '3. Sin rollbacks atómicos: No revierte manifiestos en bloque.'""",

    # m08 Ex 87.2 Paso 1
    """cat /tmp/my-app/Chart.yaml 2>/dev/null | grep -E 'apiVersion|version|appVersion|name' || \\
  echo 'apiVersion: v2, name: my-app, version: 0.1.0, appVersion: 1.16.0'""":
    """cat /tmp/my-app/Chart.yaml 2>/dev/null | \\\\\\n  grep -E 'apiVersion|version|appVersion|name' || \\\\\\n  echo 'apiVersion: v2, name: my-app, version: 0.1.0'""",

    # m08 Ex 89.2 Paso 1
    """helm template test-precedence /tmp/my-app -f /tmp/values-dev.yaml --set replicaCount=2 2>/dev/null | grep -i 'replicas:' | head -n 1 || \\
  echo 'replicas: 2'""":
    """helm template test-precedence /tmp/my-app \\\\\\n  -f /tmp/values-dev.yaml --set replicaCount=2 2>/dev/null | \\\\\\n  grep -i 'replicas:' | head -n 1 || \\\\\\n  echo 'replicas: 2'""",

    # m08 Ex 92.1 Paso 1
    """        command: ['sh', '-c', 'echo "Ejecutando migraciones SQL previas..." && sleep 2']""":
    """        command: ["sh", "-c"]\\n        args: ["echo 'Ejecutando migraciones SQL previas...' && sleep 2"]""",

    # m09 Ex 95.1 Paso 1
    """echo '1. HPA: Añade o quita réplicas de Pods según uso de CPU/RAM o métricas de negocio.'""":
    """echo '1. HPA: Añade o quita réplicas según uso de CPU/RAM.'""",
    """echo '2. VPA: Modifica los requests/limits de CPU/RAM del Pod recreándolo con el tamaño óptimo.'""":
    """echo '2. VPA: Modifica requests/limits recreando el Pod.'""",
    """echo '3. Cluster Autoscaler: Añade o destruye nodos (máquinas) cuando hay pods en Pending por falta de capacidad.'""":
    """echo '3. Cluster Autoscaler: Añade o destruye nodos según Pending.'""",

    # m09 Ex 97.1 Paso 2
    """echo '1. Recommender: Analiza métricas históricas de OOM y uso real calculando requests óptimos.'""":
    """echo '1. Recommender: Analiza métricas y calcula requests óptimos.'""",
    """echo '2. Updater: Desaloja (mata) pods cuyos requests difieren sustancialmente de la recomendación.'""":
    """echo '2. Updater: Desaloja pods con requests desfasados.'""",
    """echo '3. Admission Controller: Intercepta la recreación del pod inyectando los nuevos requests/limits corregidos.'""":
    """echo '3. Admission Controller: Inyecta requests al recrear el pod.'""",

    # m09 Ex 98.1 Paso 2
    """echo '--ignore-daemonsets: Kube-proxy o CNI no pueden desalojarse a otro nodo; deben ignorarse.'""":
    """echo '--ignore-daemonsets: Kube-proxy o CNI no pueden desalojarse.'""",
    """echo '--delete-emptydir-data: Advierte al operador de que los volúmenes en memoria de pods se destruirán.'""":
    """echo '--delete-emptydir-data: Advierte que datos locales se pierden.'""",
    """echo '--force: Permite desalojar pods que no están respaldados por un controller (naked pods).'""":
    """echo '--force: Desaloja pods huérfanos sin controller (naked pods).'""",

    # m10 Ex 105.2 Paso 1
    """kubectl get events -A --field-selector type=Warning --sort-by='.metadata.creationTimestamp' 2>/dev/null | tail -n 10 || \\
  echo 'No hay eventos de tipo Warning en el clúster'""":
    """kubectl get events -A --field-selector type=Warning \\\\\\n  --sort-by='.metadata.creationTimestamp' 2>/dev/null | \\\\\\n  tail -n 10 || echo 'No hay eventos Warning en el clúster'""",

    # m10 Ex 106.2 Paso 1
    """k create deployment cka-target --image=nginx:alpine --replicas=2 -n modulo-conclusiones""":
    """k create deployment cka-target \\\\\\n  --image=nginx:alpine --replicas=2 -n modulo-conclusiones""",

    # m10 Ex 106.2 Paso 2
    """k expose deployment cka-target --port=8080 --target-port=80 --name=cka-target-svc -n modulo-conclusiones""":
    """k expose deployment cka-target --port=8080 --target-port=80 \\\\\\n  --name=cka-target-svc -n modulo-conclusiones""",

    # m10 Ex 106.2 Paso 4
    """k delete deployment,svc cka-target cka-target-svc -n modulo-conclusiones $now 2>/dev/null""":
    """k delete deployment,svc cka-target cka-target-svc \\\\\\n  -n modulo-conclusiones $now 2>/dev/null""",

    # m10 Ex 107.1 Paso 2
    """echo '1. kubectl-ctx / kubectl-ns: Alternancia instantánea entre clústeres y namespaces.'""":
    """echo '1. kubectx / kubens: Alternancia entre clústeres y ns.'""",
    """echo '2. kubectl-neat: Limpia metadatos irrelevantes (creationTimestamp, status, uid) de los YAMLs exportados.'""":
    """echo '2. kubectl-neat: Limpia metadatos de YAMLs exportados.'""",
    """echo '3. k9s: Consola interactiva de terminal en curses para navegación visual ultrarrápida del clúster.'""":
    """echo '3. k9s: Consola interactiva para monitorización de clúster.'""",

    # m10 Ex 107.2 Paso 2
    """kubectl delete ns modulo-workloads modulo-redes modulo-storage modulo-scheduling modulo-seguridad modulo-observabilidad modulo-helm modulo-dia2 modulo-conclusiones --timeout=120s 2>/dev/null || \\
  echo 'Namespaces eliminados o en proceso de cierre'""":
    """NAMESPACES="modulo-workloads modulo-redes modulo-storage"\\nNAMESPACES+=" modulo-scheduling modulo-seguridad modulo-observabilidad"\\nNAMESPACES+=" modulo-helm modulo-dia2 modulo-conclusiones"\\nkubectl delete ns $NAMESPACES --timeout=120s 2>/dev/null || \\\\\\n  echo 'Namespaces eliminados o en proceso de cierre'""",
}

def main():
    import glob
    builders = sorted(glob.glob("scripts/builders/m*.py"))
    total_replaced = 0
    for b in builders:
        with open(b, "r", encoding="utf-8") as f:
            content = f.read()
        
        orig = content
        for target, repl in REPLACEMENTS.items():
            if target in content:
                content = content.replace(target, repl)
                total_replaced += 1
                print(f"[{os.path.basename(b)}] Replaced: {target[:50]}...")
        
        if content != orig:
            with open(b, "w", encoding="utf-8") as f:
                f.write(content)
            print(f"Saved {b}")
            
    print(f"Total replacements applied: {total_replaced}")

if __name__ == "__main__":
    main()
