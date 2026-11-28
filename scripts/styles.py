#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/styles.py
Design system & CSS stylesheet for the Kubernetes Administration Labs & Solutions Manual.
"""

CSS_STYLES = r"""
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;700&display=swap');

@page {
  size: A4 portrait;
  margin: 16mm 14mm 16mm 14mm;
  @bottom-right {
    content: "Página " counter(page);
    font-family: 'Inter', sans-serif;
    font-size: 8pt;
    color: #64748b;
  }
  @bottom-left {
    content: "Kubernetes Administración • Cuaderno Práctico de Laboratorio";
    font-family: 'Inter', sans-serif;
    font-size: 8pt;
    color: #64748b;
  }
}

* {
  box-sizing: border-box;
}

body {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
  font-size: 9.5pt;
  line-height: 1.55;
  color: #1e293b;
  background-color: #ffffff;
  margin: 0;
  padding: 0;
}

/* Cover Page */
.cover {
  page-break-after: always;
  break-after: page;
  display: flex;
  flex-direction: column;
  justify-content: center;
  min-height: 85vh;
  padding: 40px 20px;
}

.badge-k8s {
  display: inline-block;
  align-self: flex-start;
  background-color: #e0f2fe;
  color: #0369a1;
  font-weight: 700;
  font-size: 8.5pt;
  padding: 6px 14px;
  border-radius: 9999px;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  margin-bottom: 24px;
}

.badge-sol {
  background-color: #fef3c7;
  color: #92400e;
}

.cover h1 {
  font-size: 26pt;
  font-weight: 800;
  line-height: 1.15;
  color: #0f172a;
  margin: 0 0 16px 0;
}

.cover h1 span {
  color: #326ce5; /* K8s Blue */
}

.cover .subtitle {
  font-size: 13pt;
  font-weight: 400;
  color: #475569;
  margin-bottom: 30px;
  line-height: 1.45;
}

.cover-meta {
  border-top: 2px solid #e2e8f0;
  padding-top: 20px;
  margin-top: 25px;
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
}

.meta-item {
  font-size: 9pt;
}

.meta-label {
  color: #64748b;
  font-weight: 500;
  text-transform: uppercase;
  font-size: 7.5pt;
  letter-spacing: 0.05em;
}

.meta-val {
  color: #0f172a;
  font-weight: 600;
  margin-top: 2px;
}

/* Section Banners */
.section-banner {
  background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 100%);
  color: #ffffff;
  padding: 16px 20px;
  border-radius: 8px;
  margin-top: 24px;
  margin-bottom: 20px;
  page-break-before: always;
  break-before: page;
  page-break-inside: avoid !important;
  break-inside: avoid !important;
}

.section-banner h2 {
  color: #ffffff;
  border: none;
  padding: 0;
  margin: 0;
  font-size: 15pt;
  font-weight: 700;
}

.section-banner p {
  color: #93c5fd;
  margin: 6px 0 0 0;
  font-size: 8.5pt;
}

/* Slide Header Group */
.slide-group {
  margin-bottom: 26px;
  page-break-inside: avoid;
  break-inside: avoid;
}

.slide-title-bar {
  background-color: #f1f5f9;
  border-left: 4px solid #326ce5;
  padding: 8px 12px;
  border-radius: 0 6px 6px 0;
  margin-bottom: 12px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.slide-title-bar h3 {
  margin: 0;
  font-size: 10.5pt;
  font-weight: 700;
  color: #0f172a;
}

.slide-badge {
  font-size: 7.5pt;
  font-weight: 700;
  text-transform: uppercase;
  padding: 2px 8px;
  border-radius: 9999px;
  background-color: #e2e8f0;
  color: #334155;
  letter-spacing: 0.04em;
}

/* Exercise Cards */
.card-exercise {
  background-color: #f8fafc;
  border: 1px solid #cbd5e1;
  border-radius: 8px;
  padding: 14px 16px;
  margin-bottom: 14px;
  page-break-inside: avoid;
  break-inside: avoid;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid #e2e8f0;
  padding-bottom: 8px;
  margin-bottom: 10px;
}

.card-title {
  font-size: 10pt;
  font-weight: 700;
  color: #0f172a;
  margin: 0;
}

.link-btn {
  display: inline-block;
  font-size: 7.5pt;
  font-weight: 600;
  color: #2563eb;
  text-decoration: none;
  background-color: #eff6ff;
  border: 1px solid #bfdbfe;
  padding: 3px 8px;
  border-radius: 4px;
  transition: all 0.15s ease-in-out;
}

.link-btn:hover {
  background-color: #dbeafe;
  color: #1d4ed8;
}

.link-btn-sol {
  color: #b45309;
  background-color: #fef3c7;
  border-color: #fde68a;
}

.link-btn-sol:hover {
  background-color: #fde68a;
  color: #92400e;
}

.exercise-body {
  font-size: 9pt;
  line-height: 1.5;
  color: #334155;
}

.exercise-body p {
  margin: 4px 0 8px 0;
}

.exercise-objective {
  font-size: 8pt;
  color: #475569;
  margin-bottom: 6px;
}

.exercise-objective strong {
  color: #0f172a;
}

/* Solution Details */
.card-solution {
  background-color: #ffffff;
  border: 1px solid #e2e8f0;
  border-left: 4px solid #10b981; /* Emerald */
  border-radius: 0 8px 8px 0;
  padding: 14px 16px;
  margin-bottom: 16px;
  page-break-inside: avoid;
  break-inside: avoid;
}

.sol-step-title {
  font-size: 8pt;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: #475569;
  margin: 8px 0 4px 0;
}

/* Callout Boxes */
.callout-warning {
  background-color: #fffbeb;
  border: 1px solid #fef3c7;
  border-left: 4px solid #f59e0b;
  border-radius: 6px;
  padding: 8px 12px;
  margin: 8px 0;
  font-size: 8.5pt;
}

.callout-warning strong {
  color: #b45309;
}

.callout-gotcha {
  background-color: #fef2f2;
  border: 1px solid #fee2e2;
  border-left: 4px solid #ef4444;
  border-radius: 6px;
  padding: 8px 12px;
  margin: 8px 0;
  font-size: 8.5pt;
}

.callout-gotcha strong {
  color: #b91c1c;
}

/* Code Blocks */
pre {
  background-color: #0f172a;
  color: #f8fafc;
  font-family: 'JetBrains Mono', monospace;
  font-size: 7.1pt;
  line-height: 1.4;
  padding: 8px 10px;
  border-radius: 6px;
  overflow: hidden;
  margin: 4px 0 10px 0;
  border: 1px solid #1e293b;
  white-space: pre-wrap;
  word-break: normal;
  overflow-wrap: break-word;
}

code {
  font-family: 'JetBrains Mono', monospace;
  font-size: 8.0pt;
  background-color: #f1f5f9;
  color: #0f172a;
  padding: 2px 4px;
  border-radius: 4px;
}

pre code {
  background-color: transparent;
  color: inherit;
  padding: 0;
  white-space: pre-wrap;
  word-break: normal;
  overflow-wrap: break-word;
}

/* Page Breaks */
.page-break {
  page-break-after: always;
  break-after: page;
}

/* Big Divider Page */
.divider-page {
  page-break-before: always;
  break-before: page;
  page-break-after: always;
  break-after: page;
  min-height: 80vh;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  text-align: center;
  padding: 40px;
}

.divider-page h1 {
  font-size: 28pt;
  font-weight: 800;
  color: #0f172a;
  margin: 0 0 16px 0;
}

.divider-page h1 span {
  color: #10b981; /* Emerald */
}

.divider-page p {
  font-size: 12pt;
  color: #64748b;
  max-width: 600px;
  line-height: 1.5;
}

/* Table of Contents */
.toc-table {
  width: 100%;
  border-collapse: collapse;
  margin-top: 14px;
  font-size: 8.5pt;
}

.toc-table th {
  background-color: #f1f5f9;
  color: #334155;
  font-weight: 700;
  text-align: left;
  padding: 8px 10px;
  border-bottom: 2px solid #cbd5e1;
  font-size: 8pt;
  text-transform: uppercase;
  letter-spacing: 0.04em;
}

.toc-table td {
  padding: 8px 10px;
  border-bottom: 1px solid #e2e8f0;
  vertical-align: middle;
}

.toc-table tr:hover {
  background-color: #f8fafc;
}

/* Eliminate scrollbars */
::-webkit-scrollbar {
  display: none !important;
  width: 0 !important;
  height: 0 !important;
}

@media print {
  pre {
    overflow: hidden !important;
    white-space: pre-wrap !important;
    word-break: normal !important;
    overflow-wrap: break-word !important;
  }
  pre code {
    white-space: pre-wrap !important;
    word-break: normal !important;
    overflow-wrap: break-word !important;
  }
}
"""
