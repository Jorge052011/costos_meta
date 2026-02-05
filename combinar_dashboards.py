#!/usr/bin/env python3
"""
Combina múltiples dashboards HTML en uno solo con pestañas (aislados con iframes).
Evita conflictos de CSS/JS/IDs entre dashboards.
"""

import sys
import os
from datetime import datetime


def combinar_dashboards(archivos_html, nombre_salida=None):
    if not nombre_salida:
        nombre_salida = f"dashboard_combinado_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"

    rutas_validas = []
    titulos = []

    for archivo in archivos_html:
        if not os.path.exists(archivo):
            print(f"❌ Error: El archivo '{archivo}' no existe")
            continue

        rutas_validas.append(archivo)
        nombre_base = os.path.basename(archivo).replace(".html", "")
        titulos.append(nombre_base.replace("_", " ").title())

    if not rutas_validas:
        print("❌ No se pudieron leer archivos HTML válidos")
        return

    generado_el = datetime.now().strftime("%d/%m/%Y a las %H:%M")

    # OJO: esto crea el HTML contenedor. Cada dashboard se abre en un iframe (aislado).
    html_combinado = f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Dashboard Combinado - Meta Analytics</title>
  <style>
    * {{
      margin: 0;
      padding: 0;
      box-sizing: border-box;
    }}

    body {{
      font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
      background-color: #f5f5f5;
    }}

    .header {{
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
      color: white;
      padding: 20px;
      text-align: center;
      box-shadow: 0 2px 10px rgba(0,0,0,0.1);
    }}

    .header h1 {{
      font-size: 2em;
      margin-bottom: 5px;
    }}

    .header p {{
      opacity: 0.9;
      font-size: 0.9em;
    }}

    .tabs {{
      display: flex;
      background-color: white;
      box-shadow: 0 2px 5px rgba(0,0,0,0.1);
      overflow-x: auto;
    }}

    .tab {{
      padding: 15px 30px;
      cursor: pointer;
      border: none;
      background: white;
      font-size: 16px;
      transition: all 0.2s ease;
      border-bottom: 3px solid transparent;
      white-space: nowrap;
      flex: 0 0 auto;
    }}

    .tab:hover {{
      background-color: #f8f9fa;
    }}

    .tab.active {{
      color: #667eea;
      border-bottom-color: #667eea;
      font-weight: 600;
    }}

    .content {{
      background: white;
      padding: 12px;
      min-height: calc(100vh - 170px);
    }}

    .panel {{
      display: none;
    }}

    .panel.active {{
      display: block;
    }}

    iframe {{
      width: 100%;
      border: 0;
      border-radius: 10px;
      box-shadow: 0 2px 8px rgba(0,0,0,0.08);
      background: white;
      /* alto inicial; después lo ajustamos con JS */
      height: 900px;
    }}

    .footer {{
      text-align: center;
      padding: 15px;
      background-color: #f8f9fa;
      color: #6c757d;
      font-size: 0.85em;
    }}
  </style>
</head>

<body>
  <div class="header">
    <h1>📊 Dashboard Combinado - Análisis Meta</h1>
    <p>Visualización integrada de múltiples cuentas y períodos</p>
  </div>

  <div class="tabs">
"""

    # Tabs
    for i, titulo in enumerate(titulos):
        active = "active" if i == 0 else ""
        html_combinado += f'    <button class="tab {active}" onclick="openTab(event, \'panel{i}\')">{titulo}</button>\n'

    html_combinado += """  </div>

  <div class="content">
"""

    # Panels con iframes (ruta relativa al archivo final)
    # Importante: guardamos el combinado en la carpeta actual; los iframes apuntan a rutas relativas.
    salida_dir = os.path.dirname(os.path.abspath(nombre_salida)) or os.getcwd()

    for i, archivo in enumerate(rutas_validas):
        active = "active" if i == 0 else ""
        # Ruta relativa desde el HTML combinado hacia el dashboard original
        src_rel = os.path.relpath(os.path.abspath(archivo), start=salida_dir).replace("\\", "/")

        html_combinado += f"""
    <div id="panel{i}" class="panel {active}">
      <iframe id="frame{i}" src="{src_rel}" loading="lazy"></iframe>
    </div>
"""

    html_combinado += f"""
  </div>

  <div class="footer">
    Generado el {generado_el} | Dashboard Meta Analytics v2.0
  </div>

  <script>
    function openTab(evt, panelId) {{
      // Ocultar paneles
      var panels = document.getElementsByClassName("panel");
      for (var i = 0; i < panels.length; i++) {{
        panels[i].classList.remove("active");
      }}

      // Desactivar tabs
      var tabs = document.getElementsByClassName("tab");
      for (var i = 0; i < tabs.length; i++) {{
        tabs[i].classList.remove("active");
      }}

      // Activar panel y tab
      document.getElementById(panelId).classList.add("active");
      evt.currentTarget.classList.add("active");

      // Ajustar alto del iframe activo
      adjustActiveIframeHeight();
    }}

    function adjustIframeHeight(iframe) {{
      if (!iframe) return;
      try {{
        var doc = iframe.contentDocument || iframe.contentWindow.document;
        if (!doc) return;

        // Esperar un poquito por si hay charts que renderizan tarde
        setTimeout(function() {{
          var body = doc.body;
          var html = doc.documentElement;
          var height = Math.max(
            body ? body.scrollHeight : 0,
            html ? html.scrollHeight : 0,
            body ? body.offsetHeight : 0,
            html ? html.offsetHeight : 0
          );
          if (height && height > 200) {{
            iframe.style.height = (height + 20) + "px";
          }}
        }}, 250);
      }} catch (e) {{
        // Si el iframe es cross-origin no se puede leer; aquí no debería pasar.
      }}
    }}

    function adjustActiveIframeHeight() {{
      var activePanel = document.querySelector(".panel.active");
      if (!activePanel) return;
      var iframe = activePanel.querySelector("iframe");
      adjustIframeHeight(iframe);
    }}

    // Ajustar alto al cargar cada iframe
    window.addEventListener("load", function() {{
      var iframes = document.querySelectorAll("iframe");
      iframes.forEach(function(iframe) {{
        iframe.addEventListener("load", function() {{
          adjustIframeHeight(iframe);
        }});
      }});

      // Ajuste inicial del activo
      adjustActiveIframeHeight();
    }});
  </script>
</body>
</html>
"""

    with open(nombre_salida, "w", encoding="utf-8") as f:
        f.write(html_combinado)

    print(f"✅ Dashboard combinado creado: {nombre_salida}")
    print(f"📊 {len(rutas_validas)} dashboards fusionados (aislados con iframes)\n")


def main():
    print("=" * 70)
    print("  COMBINAR DASHBOARDS HTML (IFRAMES)")
    print("=" * 70)
    print()

    if len(sys.argv) < 2:
        print("❌ Error: Debes proporcionar al menos un archivo HTML\n")
        print("📖 Uso:")
        print("   python combinar_dashboards.py archivo1.html archivo2.html [archivo3.html ...]\n")
        sys.exit(1)

    archivos = sys.argv[1:]

    print(f"📂 Archivos a combinar: {len(archivos)}")
    for i, archivo in enumerate(archivos, 1):
        print(f"   {i}. {os.path.basename(archivo)}")
    print()

    combinar_dashboards(archivos)

    print("✅ ¡Proceso completado!\n")


if __name__ == "__main__":
    main()
