#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/generate_lab_pdf.py
Compiles 214 slide-aligned Kubernetes administration exercises and solutions
into a publication-grade PDF manual with hierarchical bookmarks and cross-links.
"""

import os
import sys
import shutil
import subprocess
import html
import re

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
WORKSPACE_DIR = os.path.abspath(os.path.join(BASE_DIR, ".."))
DOCS_DIR = os.path.join(WORKSPACE_DIR, "docs")
DIST_DIR = os.path.join(WORKSPACE_DIR, "dist")
HTML_OUTPUT_PATH = os.path.join(DOCS_DIR, "kubernetes-administracion-laboratorios.html")
PDF_OUTPUT_PATH = os.path.join(DIST_DIR, "kubernetes-administracion-laboratorios.pdf")

sys.path.insert(0, BASE_DIR)
from styles import CSS_STYLES
from data.registry import ALL_MODULES, validate_catalog

def format_code(text):
    """Formats code blocks safely."""
    return html.escape(text.strip())

def generate_unified_html():
    """Generates the full HTML for both Enunciados and Soluciones."""
    h = []
    h.append("<!DOCTYPE html>")
    h.append("<html lang='es'>")
    h.append("<head><meta charset='UTF-8'><title>Kubernetes Administración - Cuaderno de Laboratorio & Solucionario</title>")
    h.append(f"<style>{CSS_STYLES}</style></head><body>")

    # =========================================================================
    # 1. Portada del Cuaderno
    # =========================================================================
    h.append("<div class='cover' id='cover'>")
    h.append("<span class='badge-k8s'>Programa Oficial de Capacitación Práctica</span>")
    h.append("<h1>KUBERNETES<br><span>ADMINISTRACIÓN</span></h1>")
    h.append("<div class='subtitle'>Cuaderno Práctico de Laboratorio • 214 Micro-Ejercicios y Solucionario Técnico Paso a Paso</div>")
    h.append("<div class='cover-meta'>")
    h.append("<div class='meta-item'><div class='meta-label'>Versión Target</div><div class='meta-val'>Kubernetes v1.28 - v1.31 (Kubeadm)</div></div>")
    h.append("<div class='meta-item'><div class='meta-label'>Estructura Dual</div><div class='meta-val'>Parte I: Enunciados • Parte II: Soluciones</div></div>")
    h.append("<div class='meta-item'><div class='meta-label'>Total Ejercicios</div><div class='meta-val'>214 Tareas Guiadas (2 por Diapositiva)</div></div>")
    h.append("<div class='meta-item'><div class='meta-label'>Entornos de Práctica</div><div class='meta-val'>Kubeadm 2 Nodos (Ubuntu 22.04 LTS)</div></div>")
    h.append("</div>")
    h.append("<div style='margin-top: 30px; display: flex; gap: 12px;'>")
    h.append("<a href='#lab-environment' class='link-btn' style='font-size: 8.5pt; padding: 6px 12px;'>Entorno Requerido &rarr;</a>")
    h.append("<a href='#student-guide' class='link-btn' style='font-size: 8.5pt; padding: 6px 12px;'>Guía del Alumno &rarr;</a>")
    h.append("<a href='#toc' class='link-btn' style='font-size: 8.5pt; padding: 6px 12px;'>Índice General &rarr;</a>")
    h.append("<a href='#divider-solutions' class='link-btn link-btn-sol' style='font-size: 8.5pt; padding: 6px 12px;'>Ir al Solucionario &rarr;</a>")
    h.append("</div>")
    h.append("</div>")

    # =========================================================================
    # 2. Entorno de Laboratorio Requerido (Kubeadm 2 Nodos)
    # =========================================================================
    h.append("<div class='page-break' id='lab-environment'>")
    h.append("<div class='section-banner'><h2>Entorno de Laboratorio Requerido</h2><p>Clúster Kubeadm de Dos Nodos (Ubuntu 22.04 LTS), CNI Flannel, Local Path Provisioner y Addons</p></div>")

    h.append("<div class='card-exercise'>")
    h.append("<h3>Topología de Nodos y Dimensionamiento del Clúster</h3>")
    h.append("<div class='exercise-body'>")
    h.append("<p>Todos los ejercicios y soluciones de este manual han sido adaptados y validados para su ejecución en un clúster <strong>Kubernetes desplegado con Kubeadm</strong> formado por <strong>dos nodos físicos o virtuales</strong> sobre <strong>Ubuntu 22.04 LTS</strong>:</p>")
    h.append("</div>")

    h.append("<table class='toc-table' style='margin-bottom: 14px;'>")
    h.append("<thead><tr><th style='width: 18%;'>Rol del Nodo</th><th style='width: 22%;'>Sistema Operativo</th><th style='width: 14%;'>Cómputo</th><th style='width: 16%;'>Memoria RAM</th><th style='width: 14%;'>Disco</th><th>Taints / Restricciones</th></tr></thead>")
    h.append("<tbody>")
    h.append("<tr><td><strong>Master</strong> (Control Plane)</td><td>Ubuntu 22.04 LTS</td><td>2 vCPU</td><td><strong>3.0 GB</strong></td><td>25.0 GB</td><td><code>node-role.kubernetes.io/control-plane:NoSchedule</code></td></tr>")
    h.append("<tr><td><strong>Worker</strong> (Cargas de trabajo)</td><td>Ubuntu 22.04 LTS</td><td>2 vCPU</td><td><strong>2.0 GB</strong></td><td>20.0 GB</td><td><em>&lt;none&gt;</em> (adjudicación normal de pods)</td></tr>")
    h.append("</tbody></table>")
    h.append("</div>")

    h.append("<div class='card-exercise'>")
    h.append("<h3>Pila Tecnológica y Addons Instalados</h3>")
    h.append("<div class='exercise-body'>")
    h.append("<p>El clúster cuenta con la siguiente configuración de red, almacenamiento y utilidades de gestión:</p>")
    h.append("</div>")

    h.append("<table class='toc-table' style='margin-bottom: 12px;'>")
    h.append("<thead><tr><th style='width: 22%;'>Componente</th><th style='width: 18%;'>Namespace</th><th style='width: 18%;'>Versión / Driver</th><th>Función y Comportamiento en los Laboratorios</th></tr></thead>")
    h.append("<tbody>")
    h.append("<tr><td><strong>CNI Network Plugin</strong></td><td><code>kube-flannel</code></td><td>Flannel (DaemonSet)</td><td>Overlay de red plano L3 mediante encapsulación VXLAN. Interconecta pods entre el nodo master y el worker (Módulo 01).</td></tr>")
    h.append("<tr><td><strong>Dynamic Storage</strong></td><td><code>local-path-storage</code></td><td><code>rancher/local-path-provisioner/v0.0.37</code></td><td>Aprovisionador dinámico de almacenamiento local con StorageClass <code>local-path (default)</code> y modo <code>WaitForFirstConsumer</code> (Módulo 04).</td></tr>")
    h.append("<tr><td><strong>Panel Gráfico Web</strong></td><td><code>kubernetes-dashboard</code></td><td>Kubernetes Dashboard</td><td>Interfaz gráfica oficial para inspección visual y monitorización de recursos del clúster.</td></tr>")
    h.append("</tbody></table>")
    h.append("</div>")

    h.append("<div class='card-exercise'>")
    h.append("<h3>Recursos No Instalados y Tratamiento Didáctico en los Laboratorios</h3>")
    h.append("<div class='exercise-body'>")
    h.append("<p>En clústeres educativos y entornos on-premise acotados, ciertos componentes avanzados no se encuentran instalados de serie. El manual incluye notas explícitas y diagnósticos para cada caso:</p>")
    h.append("<ul>")
    h.append("<li><strong>Sin drivers CSI externos (Diapositivas 41 y 48):</strong> No se dispone de drivers CSI complejos (como AWS EBS, Ceph RBD o hostpath-csi). <code>kubectl get csidrivers</code> devuelve vacío; el almacenamiento dinámico se resuelve directamente a través de <code>rancher.io/local-path</code>. No se dispone de expansión en caliente ni de CRDs de <code>VolumeSnapshot</code>.</li>")
    h.append("<li><strong>Sin Metrics Server (Diapositivas 50, 71 y 96):</strong> El clúster no tiene instalado <code>metrics-server</code>. Al ejecutar <code>kubectl top nodes</code> o <code>kubectl top pods</code> la API devolverá que el servicio no está disponible, y los objetos HPA mostrarán <code>TARGETS: &lt;unknown&gt;/50%</code> reportando <code>unable to get metrics</code>.</li>")
    h.append("<li><strong>Sin Ingress Controller preinstalado (Diapositivas 34 y 35):</strong> <code>kubectl get ingressclass</code> devuelve vacío. Los objetos Ingress se almacenan en etcd pero no enrutan tráfico web real hasta desplegar un controlador (como Ingress-NGINX).</li>")
    h.append("<li><strong>Sin MetalLB / Cloud Provider (Diapositiva 33):</strong> Los servicios de tipo <code>LoadBalancer</code> permanecen permanentemente con <code>EXTERNAL-IP: &lt;pending&gt;</code>, comportamiento nativo en clústeres bare-metal.</li>")
    h.append("<li><strong>Topología de 2 Nodos con Taint en Master (Diapositivas 56, 57 y 58):</strong> Las cargas de usuario van al worker por defecto. En el ejercicio 56.1 (Anti-Afinidad HA), se incluye una toleration para que las 2 réplicas se repartan exactamente entre el worker y el master.</li>")
    h.append("</ul>")
    h.append("</div>")

    h.append("<div class='sol-step-title'>Comandos de Verificación del Entorno</div>")
    h.append("<pre><code># 1. Comprobar nodos y taints\nkubectl get nodes -o wide\nkubectl describe node -l node-role.kubernetes.io/control-plane | grep -i taints\n\n# 2. Verificar CNI Flannel\nkubectl get ds -n kube-flannel && kubectl get pods -n kube-flannel -o wide\n\n# 3. Comprobar Local Path Provisioner y StorageClass\nkubectl get pods -n local-path-storage && kubectl get sc\n\n# 4. Verificar Kubernetes Dashboard\nkubectl get pods -n kubernetes-dashboard</code></pre>")
    h.append("</div>")
    h.append("</div>") # Fin lab-environment

    # =========================================================================
    # 2.5 Guía del Alumno y Metodología de Prácticas
    # =========================================================================
    h.append("<div class='page-break' id='student-guide'>")
    h.append("<div class='section-banner'><h2>Guía del Alumno y Metodología de Prácticas</h2><p>Instrucciones de trabajo, atajos de terminal y recomendaciones didácticas</p></div>")
    h.append("<div class='card-exercise'>")
    h.append("<h3>Cómo utilizar este cuaderno de laboratorio</h3>")
    h.append("<div class='exercise-body'>")
    h.append("<p>Este manual está concebido como el complemento práctico indispensable de las 107 diapositivas del curso <strong>Kubernetes Administración</strong>. Para cada diapositiva se plantean <strong>dos ejercicios sencillos y directos</strong>:</p>")
    h.append("<ul>")
    h.append("<li><strong>Ejercicio A.1 (Diagnóstico o comando imperativo rápido):</strong> Diseñado para afianzar el concepto nuclear mediante una consulta directa con <code>kubectl</code>.</li>")
    h.append("<li><strong>Ejercicio A.2 (Escenario declarativo o prueba en caliente):</strong> Despliegue de un manifiesto YAML o verificación de resiliencia del clúster.</li>")
    h.append("</ul>")
    h.append("<p><strong>Estrategia pedagógica:</strong> Intente resolver cada ejercicio de forma autónoma en su clúster antes de consultar la solución. Al final del cuaderno dispone del <em>Solucionario Técnico</em> con los comandos exactos, manifiestos YAML y comprobaciones de éxito. Cada ejercicio contiene un botón de acceso directo a su solución correspondiente.</p>")
    h.append("</div></div>")

    h.append("<div class='callout-warning'>")
    h.append("<strong>Atajos recomendados para su terminal de prácticas:</strong><br>")
    h.append("<code>alias k=kubectl</code><br>")
    h.append("<code>source &lt;(kubectl completion bash) && complete -F __start_kubectl k</code><br>")
    h.append("<code>export do='--dry-run=client -o yaml'</code> (Genera manifiestos YAML limpios al instante)")
    h.append("</div>")
    h.append("</div>") # Fin student guide

    # =========================================================================
    # 2.5 Índice General y Mapa de Contenidos
    # =========================================================================
    h.append("<div class='page-break' id='toc'>")
    h.append("<div class='section-banner'><h2>Índice General y Mapa de Contenidos</h2><p>Distribución de los 11 Módulos del Curso, 107 Diapositivas y 214 Ejercicios Prácticos</p></div>")
    h.append("<table class='toc-table'>")
    h.append("<thead><tr><th>Módulo</th><th>Diapositivas</th><th>Ejercicios</th><th style='text-align:right;'>Acceso Directo</th></tr></thead>")
    h.append("<tbody>")
    for mod in ALL_MODULES:
        info = mod.MODULE_INFO
        mod_id = info['id']
        mod_name = info['name']
        mod_title = info['title']
        slides = mod.SLIDES_DATA
        s_start = slides[0]['slide_num']
        s_end = slides[-1]['slide_num']
        h.append("<tr>")
        h.append(f"<td><strong>{mod_name}:</strong> {html.escape(mod_title)}</td>")
        h.append(f"<td>Slides #{s_start:02d} - #{s_end:02d} ({len(slides)} slides)</td>")
        h.append(f"<td>{len(slides)*2} ejercicios</td>")
        h.append(f"<td style='text-align:right;'><a href='#mod-{mod_id}-exercises' class='link-btn'>Enunciados &rarr;</a> <a href='#mod-{mod_id}-solutions' class='link-btn link-btn-sol'>Soluciones &rarr;</a></td>")
        h.append("</tr>")
    h.append("</tbody></table>")
    h.append("</div>") # Fin toc

    # =========================================================================
    # 3. PARTE I: Cuaderno de Ejercicios (Enunciados)
    # =========================================================================
    h.append("<div id='exercises-part'>")
    h.append("<div class='section-banner'><h2>PARTE I: Cuaderno de Ejercicios de Laboratorio</h2><p>214 Enunciados estructurados correlativamente por Módulos y Diapositivas (#1 a #107)</p></div>")

    for mod in ALL_MODULES:
        info = mod.MODULE_INFO
        mod_id = info['id']
        mod_name = info['name']
        mod_title = info['title']
        slides = mod.SLIDES_DATA

        h.append(f"<div id='mod-{mod_id}-exercises' class='page-break'>")
        h.append(f"<div class='section-banner' style='background: linear-gradient(135deg, #0f172a 0%, {info['color']} 100%);'>")
        h.append(f"<h2>{mod_name}: {mod_title}</h2><p>Ejercicios Prácticos de Laboratorio ({len(slides)*2} ejercicios)</p></div>")

        for s in slides:
            s_num = s['slide_num']
            s_title = s['slide_title']
            badge = s['badge']
            exs = s['exercises']

            h.append(f"<div class='slide-group' id='slide-{s_num:03d}'>")
            h.append(f"<div class='slide-title-bar'>")
            h.append(f"<h3>Diapositiva #{s_num:02d}: {html.escape(s_title)}</h3>")
            h.append(f"<span class='slide-badge'>{html.escape(badge)}</span>")
            h.append(f"</div>")

            for ex in exs:
                ex_id = ex['id']
                ex_num = ex['number']
                ex_title = ex['title']
                ex_obj = ex['objective']
                ex_stmt = ex['statement']
                ex_const = ex.get('constraints', '')

                h.append(f"<div class='card-exercise' id='{ex_id}'>")
                h.append(f"<div class='card-header'>")
                h.append(f"<span class='card-title'>Ejercicio {ex_num}: {html.escape(ex_title)}</span>")
                h.append(f"<a href='#sol-{ex_id}' class='link-btn link-btn-sol'>Ver solución &rarr;</a>")
                h.append(f"</div>")
                h.append(f"<div class='exercise-objective'><strong>Objetivo didáctico:</strong> {html.escape(ex_obj)}</div>")
                h.append(f"<div class='exercise-body'><p>{html.escape(ex_stmt)}</p></div>")
                if ex_const:
                    h.append(f"<div class='callout-warning'><strong>Requisitos / Condiciones:</strong> {html.escape(ex_const)}</div>")
                h.append(f"</div>") # fin card-exercise

            h.append("</div>") # fin slide-group

        h.append("</div>") # fin modulo page-break

    h.append("</div>") # fin exercises-part

    # =========================================================================
    # 4. PÁGINA SEPARADORA DE SECCIÓN: SOLUCIONARIO
    # =========================================================================
    h.append("<div class='divider-page' id='divider-solutions'>")
    h.append("<span class='badge-k8s badge-sol'>Resolución Exhaustiva y Verificación</span>")
    h.append("<h1>PARTE II:<br><span>SOLUCIONARIO TÉCNICO</span></h1>")
    h.append("<p>Resolución detallada de los 214 ejercicios: sintaxis exacta de comandos <code>kubectl</code>, manifiestos declarativos en YAML, comandos de comprobación y gotchas de producción.</p>")
    h.append("</div>")

    # =========================================================================
    # 5. PARTE II: Solucionario Técnico Paso a Paso
    # =========================================================================
    h.append("<div id='solutions-part'>")

    for mod in ALL_MODULES:
        info = mod.MODULE_INFO
        mod_id = info['id']
        mod_name = info['name']
        mod_title = info['title']
        slides = mod.SLIDES_DATA

        h.append(f"<div id='mod-{mod_id}-solutions' class='page-break'>")
        h.append(f"<div class='section-banner' style='background: linear-gradient(135deg, #064e3b 0%, #047857 100%);'>")
        h.append(f"<h2>Solucionario • {mod_name}: {mod_title}</h2><p>Resoluciones Técnicas y Verificaciones ({len(slides)*2} soluciones)</p></div>")

        for s in slides:
            s_num = s['slide_num']
            s_title = s['slide_title']
            badge = s['badge']
            exs = s['exercises']

            h.append(f"<div class='slide-group' id='sol-slide-{s_num:03d}'>")
            h.append(f"<div class='slide-title-bar' style='border-left-color: #10b981;'>")
            h.append(f"<h3>Soluciones Diapositiva #{s_num:02d}: {html.escape(s_title)}</h3>")
            h.append(f"<span class='slide-badge'>{html.escape(badge)}</span>")
            h.append(f"</div>")

            for ex in exs:
                ex_id = ex['id']
                ex_num = ex['number']
                ex_title = ex['title']
                sol = ex['solution']
                steps = sol.get('steps', [])
                gotcha = sol.get('gotcha', '')

                h.append(f"<div class='card-solution' id='sol-{ex_id}'>")
                h.append(f"<div class='card-header'>")
                h.append(f"<span class='card-title' style='color: #065f46;'>Solución {ex_num}: {html.escape(ex_title)}</span>")
                h.append(f"<a href='#{ex_id}' class='link-btn'>&larr; Volver al enunciado</a>")
                h.append(f"</div>")

                for idx, st in enumerate(steps, 1):
                    st_title = st.get('title', f"Paso {idx}")
                    st_code = st.get('code', '')
                    st_desc = st.get('desc', '')

                    h.append(f"<div class='sol-step-title'>Paso {idx}: {html.escape(st_title)}</div>")
                    if st_code:
                        h.append(f"<pre><code>{format_code(st_code)}</code></pre>")
                    if st_desc:
                        h.append(f"<div class='exercise-body' style='margin-bottom: 8px;'><p>{html.escape(st_desc)}</p></div>")

                if gotcha:
                    h.append(f"<div class='callout-gotcha'><strong>Gotcha Técnico / Explicación:</strong> {html.escape(gotcha)}</div>")

                h.append(f"</div>") # fin card-solution

            h.append("</div>") # fin slide-group

        h.append("</div>") # fin modulo page-break

    h.append("</div>") # fin solutions-part

    h.append("</body></html>")
    return "\n".join(h)

def _decode_tj_text(operand, char_map):
    """Decodes a PDF Tj string operand using the font's ToUnicode char_map."""
    return "".join(char_map.get(ch, ch) for ch in str(operand))


def fix_pdf_code_indentation(writer):
    """
    Wraps the first glyph of each indented monospace code line in a PDF
    /Span << /ActualText (...) >> BDC ... EMC block so PDF viewers preserve
    leading spaces when copying and pasting code blocks.
    """
    from pypdf.generic import ContentStream, NameObject, DictionaryObject, TextStringObject
    from pypdf._cmap import build_char_map

    fixed_lines = 0
    for page in writer.pages:
        fonts = page.get("/Resources", {}).get("/Font", {})
        mono_maps = {}
        for font_key, font_ref in fonts.items():
            base_font = str(font_ref.get_object().get("/BaseFont", ""))
            if any(m in base_font for m in ("Cousine", "JetBrains", "Mono", "Courier", "Consolas")):
                _, _, _, char_map, _ = build_char_map(font_key, 200, page)
                mono_maps[font_key] = char_map
        if not mono_maps:
            continue

        cs = ContentStream(page.get_contents(), writer)
        ops = cs.operations

        segments = []
        i = 0
        while i < len(ops):
            if ops[i][1] == b"BT":
                start = i
                i += 1
                tf = None
                tm = None
                tjs = []
                while i < len(ops) and ops[i][1] != b"ET":
                    operands, op = ops[i]
                    if op == b"Tf":
                        tf = str(operands[0])
                    elif op == b"Tm":
                        tm = operands
                    elif op == b"Tj":
                        tjs.append((i, operands[0]))
                    i += 1
                segments.append(("BT", start, i, tf, tm, tjs))
            else:
                segments.append(("OP", i))
            i += 1

        wrap_tj_idx = {}
        for s_idx in range(len(segments) - 1):
            seg = segments[s_idx]
            nxt = segments[s_idx + 1]
            if seg[0] != "BT" or nxt[0] != "BT":
                continue
            _, _, _, tf1, tm1, tjs1 = seg
            _, _, _, tf2, tm2, tjs2 = nxt
            if tf1 not in mono_maps or tf2 not in mono_maps:
                continue
            if not tm1 or not tm2 or not tjs1 or not tjs2:
                continue
            if abs(float(tm1[5]) - float(tm2[5])) >= 2.0:
                continue
            leading_text = "".join(_decode_tj_text(opnd, mono_maps[tf1]) for _, opnd in tjs1)
            if not leading_text or any(ch != " " for ch in leading_text):
                continue
            first_op_idx, first_opnd = tjs2[0]
            first_char = _decode_tj_text(first_opnd, mono_maps[tf2])
            if first_char:
                wrap_tj_idx[first_op_idx] = leading_text + first_char
                fixed_lines += 1

        if wrap_tj_idx:
            new_ops = []
            for idx, item in enumerate(ops):
                if idx in wrap_tj_idx:
                    actual = wrap_tj_idx[idx]
                    new_ops.append((
                        [NameObject("/Span"), DictionaryObject({NameObject("/ActualText"): TextStringObject(actual)})],
                        b"BDC",
                    ))
                    new_ops.append(item)
                    new_ops.append(([], b"EMC"))
                else:
                    new_ops.append(item)
            cs.operations = new_ops
            page.replace_contents(cs)

    print(f"Preserved indentation on {fixed_lines} code lines via PDF ActualText.")
    return fixed_lines


def add_pdf_bookmarks(pdf_path):
    """Injects a rich 3-level hierarchical bookmark outline into the PDF using pypdf."""
    try:
        import pypdf
    except ImportError:
        print("Warning: pypdf not available, skipping outline bookmarks.")
        return False

    print("Injecting hierarchical PDF outline bookmarks with pypdf...")
    reader = pypdf.PdfReader(pdf_path)
    writer = pypdf.PdfWriter()
    writer.append(reader)
    fix_pdf_code_indentation(writer)

    def get_page(target_id):
        if not target_id:
            return None
        for key in (target_id, "/" + target_id):
            if key in reader.named_destinations:
                return reader.get_destination_page_number(reader.named_destinations[key])
        return None

    # Top-level bookmarks
    writer.add_outline_item("Portada Institucional", 0)

    p_env = get_page("lab-environment") or 1
    writer.add_outline_item("Entorno Requerido: Kubeadm 2 Nodos", p_env)

    p_guide = get_page("student-guide") or 2
    writer.add_outline_item("Guía del Alumno y Metodología", p_guide)

    p_toc = get_page("toc") or 3
    writer.add_outline_item("Índice General del Cuaderno", p_toc)

    # PARTE I: Enunciados
    p_p1 = get_page("exercises-part") or get_page("ex-001-1") or 4
    root_p1 = writer.add_outline_item("PARTE I: Cuaderno de Ejercicios (214 Tareas)", p_p1)

    for mod in ALL_MODULES:
        info = mod.MODULE_INFO
        mod_id = info['id']
        mod_name = info['name']
        mod_title = info['title']
        slides = mod.SLIDES_DATA
        first_s = slides[0]['slide_num']

        p_mod = get_page(f"mod-{mod_id}-exercises") or get_page(f"ex-{first_s:03d}-1")
        if p_mod is not None:
            mod_item = writer.add_outline_item(f"{mod_name}: {mod_title}", p_mod, parent=root_p1)
            for s in slides:
                s_num = s['slide_num']
                s_title = s['slide_title']
                p_s = get_page(f"slide-{s_num:03d}") or get_page(f"ex-{s_num:03d}-1")
                if p_s is not None:
                    writer.add_outline_item(f"Slide #{s_num:02d}: {s_title}", p_s, parent=mod_item)

    # Separador
    p_first_sol = get_page("sol-ex-001-1") or (len(reader.pages) // 2)
    p_div = get_page("divider-solutions") or (p_first_sol - 1 if p_first_sol > 0 else 60)
    writer.add_outline_item("--- SEPARADOR: Solucionario Técnico ---", p_div)

    # PARTE II: Solucionario
    p_p2 = get_page("solutions-part") or p_first_sol
    root_p2 = writer.add_outline_item("PARTE II: Solucionario Técnico Paso a Paso", p_p2)

    for mod in ALL_MODULES:
        info = mod.MODULE_INFO
        mod_id = info['id']
        mod_name = info['name']
        mod_title = info['title']
        slides = mod.SLIDES_DATA
        first_s = slides[0]['slide_num']

        p_sol_mod = get_page(f"mod-{mod_id}-solutions") or get_page(f"sol-ex-{first_s:03d}-1")
        if p_sol_mod is not None:
            sol_mod_item = writer.add_outline_item(f"Soluciones {mod_name}: {mod_title}", p_sol_mod, parent=root_p2)
            for s in slides:
                s_num = s['slide_num']
                s_title = s['slide_title']
                p_sol_s = get_page(f"sol-slide-{s_num:03d}") or get_page(f"sol-ex-{s_num:03d}-1")
                if p_sol_s is not None:
                    writer.add_outline_item(f"Sol. Slide #{s_num:02d}: {s_title}", p_sol_s, parent=sol_mod_item)

    temp_path = pdf_path + ".tmp"
    with open(temp_path, "wb") as f_out:
        writer.write(f_out)
    os.replace(temp_path, pdf_path)
    print(f"Successfully injected bookmarks into {pdf_path}")
    return True

def compile_pdf(html_path, pdf_path):
    """Compiles the HTML document to PDF using Chrome Headless."""
    chrome_candidates = [
        os.environ.get("CHROME_BIN", ""),
        "/home/miguel/.cache/puppeteer/chrome-headless-shell/linux-151.0.7922.71/chrome-headless-shell-linux64/chrome-headless-shell",
        "/home/miguel/.cache/puppeteer/chrome-headless-shell/linux-151.0.7922.47/chrome-headless-shell-linux64/chrome-headless-shell",
        "/home/miguel/.cache/puppeteer/chrome/linux-151.0.7922.71/chrome-linux64/chrome",
        "/usr/bin/google-chrome",
        "/usr/bin/google-chrome-stable",
        "/usr/bin/chromium",
        "/usr/bin/chromium-browser"
    ]
    chrome_bin = None
    for cand in chrome_candidates:
        if cand and os.path.exists(cand):
            chrome_bin = cand
            break
        if cand and shutil.which(cand):
            chrome_bin = shutil.which(cand)
            break

    if not chrome_bin:
        chrome_bin = "google-chrome"

    print(f"Using Chrome binary: {chrome_bin}")

    cmd = [
        chrome_bin,
        "--headless",
        "--no-sandbox",
        "--disable-gpu",
        "--disable-dev-shm-usage",
        "--allow-file-access-from-files",
        "--enable-local-file-accesses",
        "--user-data-dir=/tmp/chrome-user-data-k8s-labs",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path}",
        f"file://{html_path}"
    ]

    print(f"Compiling {html_path} -> {pdf_path}...")
    if os.path.exists(pdf_path):
        os.remove(pdf_path)

    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if res.returncode == 0 and os.path.exists(pdf_path):
        size_kb = os.path.getsize(pdf_path) / 1024
        print(f"Raw PDF generated: {pdf_path} ({size_kb:.1f} KB)")
        add_pdf_bookmarks(pdf_path)
        final_size_kb = os.path.getsize(pdf_path) / 1024
        print(f"Final PDF with bookmarks: {pdf_path} ({final_size_kb:.1f} KB)")
        return True
    else:
        print("Error compiling PDF:")
        print(res.stderr)
        return False

def main():
    os.makedirs(DOCS_DIR, exist_ok=True)
    os.makedirs(DIST_DIR, exist_ok=True)

    print("Step 1: Validating exercise catalog...")
    stats = validate_catalog()
    print(f"Validated {stats['modules_count']} modules, {stats['total_slides']} slides, {stats['total_exercises']} exercises.")

    print(f"Step 2: Generating unified HTML document at {HTML_OUTPUT_PATH}...")
    html_content = generate_unified_html()
    with open(HTML_OUTPUT_PATH, "w", encoding="utf-8") as f_html:
        f_html.write(html_content)
    size_mb = os.path.getsize(HTML_OUTPUT_PATH) / (1024 * 1024)
    print(f"Saved {HTML_OUTPUT_PATH} ({size_mb:.2f} MB)")

    print(f"Step 3: Compiling PDF to {PDF_OUTPUT_PATH}...")
    success = compile_pdf(HTML_OUTPUT_PATH, PDF_OUTPUT_PATH)
    if success:
        print("\n=======================================================")
        print(f"SUCCESS: Publication-grade PDF successfully created at:")
        print(f"  {PDF_OUTPUT_PATH}")
        print("=======================================================")
    else:
        sys.exit(1)

if __name__ == '__main__':
    main()
