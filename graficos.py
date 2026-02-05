#!/usr/bin/env python3
"""
Dashboard Interactivo de Análisis de Facturación Meta - Versión 2.0
Autor: Claude
Fecha: 2026-02-05

Versión mejorada con mejor manejo de diferentes formatos de CSV de Meta.
"""

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from datetime import datetime
import sys
import os
import re

def detectar_inicio_datos(lineas):
    """
    Detecta la línea donde empiezan los datos de transacciones.
    
    Args:
        lineas: Lista de líneas del archivo
        
    Returns:
        Índice de la línea de inicio o None
    """
    patrones = [
        r'Fecha.*Identificador.*transacción',
        r'Date.*Transaction.*ID',
        r'Fecha.*Método.*pago',
    ]
    
    for i, linea in enumerate(lineas):
        for patron in patrones:
            if re.search(patron, linea, re.IGNORECASE):
                return i
    return None

def limpiar_importe(valor):
    """
    Limpia y convierte valores de importe a float.
    
    REGLAS IMPORTANTES:
    1. En formato chileno: punto (.) SIEMPRE es separador de miles
    2. NO puede haber valores menores a 10 pesos
    3. Si el resultado es < 10, significa que faltó multiplicar por 1000
    
    Ejemplos:
    - "40.000" -> 40000 (cuarenta mil)
    - "77.000" -> 77000 (setenta y siete mil)
    - "6.261" -> 6261 (seis mil doscientos sesenta y uno)
    - "535" -> 535 (quinientos treinta y cinco)
    
    Args:
        valor: Valor a convertir
        
    Returns:
        Float o None
    """
    if pd.isna(valor):
        return None
    
    # Convertir a string y limpiar espacios
    valor_str = str(valor).strip()
    
    # Remover todo excepto dígitos, punto, coma y signo negativo
    valor_str = re.sub(r'[^\d,.\-]', '', valor_str)
    
    if not valor_str or valor_str == '-':
        return None
    
    # Guardar el valor original para debug
    valor_original = valor_str
    
    # PASO 1: Eliminar TODOS los puntos (siempre son separadores de miles)
    valor_str = valor_str.replace('.', '')
    
    # PASO 2: Convertir comas a punto (decimales, aunque raros)
    valor_str = valor_str.replace(',', '.')
    
    try:
        resultado = float(valor_str)
        
        # VALIDACIÓN: No puede haber valores menores a 10 pesos
        # Si el resultado es menor a 10, algo salió mal en la conversión
        if resultado < 10:
            print(f"   ⚠️  ADVERTENCIA: Valor sospechoso detectado: {valor_original} -> {resultado}")
            print(f"      Esto parece incorrecto (valores < 10 pesos no son válidos)")
            # Retornar None para que se elimine esta fila
            return None
        
        return resultado
    except:
        return None

def leer_archivo_meta(ruta_archivo):
    """
    Lee un archivo CSV de Meta con detección automática de formato.
    
    Args:
        ruta_archivo: Ruta al archivo CSV
        
    Returns:
        DataFrame con los datos procesados
    """
    try:
        print(f"   Analizando: {os.path.basename(ruta_archivo)}")
        
        # Leer el archivo
        with open(ruta_archivo, 'r', encoding='utf-8-sig') as f:
            lineas = f.readlines()
        
        # Mostrar primeras líneas para debug
        print(f"   Primeras 10 líneas del archivo:")
        for i, linea in enumerate(lineas[:10]):
            print(f"      {i}: {linea.strip()[:80]}")
        
        # Encontrar la línea donde empiezan los datos
        inicio_datos = detectar_inicio_datos(lineas)
        
        if inicio_datos is None:
            print(f"   ❌ No se encontró el encabezado de datos estándar")
            print(f"   Buscando formato alternativo...")
            
            # Intentar leer como CSV normal
            df = pd.read_csv(ruta_archivo, encoding='utf-8-sig', dtype={'Importe': str})
            print(f"   Columnas encontradas: {list(df.columns)}")
            
            # Intentar identificar columnas importantes
            fecha_col = None
            importe_col = None
            metodo_col = None
            
            for col in df.columns:
                col_lower = col.lower()
                if 'fecha' in col_lower or 'date' in col_lower:
                    fecha_col = col
                if 'importe' in col_lower or 'amount' in col_lower or 'monto' in col_lower:
                    importe_col = col
                if 'método' in col_lower or 'metodo' in col_lower or 'payment' in col_lower or 'pago' in col_lower:
                    metodo_col = col
            
            if not all([fecha_col, importe_col]):
                raise ValueError(f"No se pudieron identificar columnas necesarias. Columnas disponibles: {list(df.columns)}")
            
            # Renombrar columnas
            df = df.rename(columns={
                fecha_col: 'Fecha',
                importe_col: 'Importe',
            })
            if metodo_col:
                df = df.rename(columns={metodo_col: 'Método de pago'})
            else:
                df['Método de pago'] = 'No disponible'
        
        else:
            print(f"   ✓ Datos encontrados en línea {inicio_datos}")
            
            # Leer desde la línea de encabezado
            # IMPORTANTE: Leer Importe como string para evitar conversión automática de pandas
            df = pd.read_csv(ruta_archivo, skiprows=inicio_datos, encoding='utf-8-sig', dtype={'Importe': str})
        
        print(f"   Columnas después de lectura: {list(df.columns)}")
        print(f"   Filas leídas: {len(df)}")
        
        # Limpiar nombres de columnas
        df.columns = df.columns.str.strip()
        
        # Verificar que existan las columnas necesarias
        if 'Fecha' not in df.columns:
            raise ValueError(f"No se encontró columna 'Fecha'. Columnas disponibles: {list(df.columns)}")
        
        if 'Importe' not in df.columns:
            raise ValueError(f"No se encontró columna 'Importe'. Columnas disponibles: {list(df.columns)}")
        
        # Eliminar filas completamente vacías
        df = df.dropna(how='all')
        
        # Eliminar filas donde la fecha está vacía
        df = df[df['Fecha'].notna()]
        
        print(f"   Filas después de limpieza: {len(df)}")
        
        if len(df) == 0:
            raise ValueError("No hay datos válidos después de la limpieza")
        
        # Mostrar primeras fechas para debug
        print(f"   Primeras fechas: {df['Fecha'].head().tolist()}")
        
        # Intentar convertir fechas con múltiples formatos
        df['Fecha'] = pd.to_datetime(df['Fecha'], format='mixed', dayfirst=True, errors='coerce')
        
        # Eliminar filas con fechas inválidas
        fechas_invalidas = df['Fecha'].isna().sum()
        if fechas_invalidas > 0:
            print(f"   ⚠️  Se encontraron {fechas_invalidas} fechas inválidas que serán eliminadas")
            df = df[df['Fecha'].notna()]
        
        if len(df) == 0:
            raise ValueError("No hay fechas válidas en el archivo")
        
        print(f"   Rango de fechas: {df['Fecha'].min()} a {df['Fecha'].max()}")
        
        # Limpiar y convertir importes
        print(f"   Convirtiendo importes...")
        df['Importe'] = df['Importe'].apply(limpiar_importe)
        
        # Eliminar filas sin importe válido
        importes_invalidos = df['Importe'].isna().sum()
        if importes_invalidos > 0:
            print(f"   ⚠️  Se encontraron {importes_invalidos} importes inválidos que serán eliminados")
            df = df[df['Importe'].notna()]
        
        if len(df) == 0:
            raise ValueError("No hay importes válidos en el archivo")
        
        print(f"   ✓ Importes válidos: {len(df)}")
        print(f"   ✓ Rango de importes: ${df['Importe'].min():,.0f} a ${df['Importe'].max():,.0f}")
        print(f"   ✓ Total suma importes: ${df['Importe'].sum():,.0f}")
        
        # Clasificar tipos de transacción
        # REGLA: "No disponible" = Gasto/Factura
        #        "Visa" o tarjeta = Depósito
        if 'Método de pago' in df.columns:
            df['Tipo'] = df['Método de pago'].apply(
                lambda x: 'Depósito' if pd.notna(x) and 'visa' in str(x).lower() else 'Gasto'
            )
        else:
            # Si no hay columna de método de pago, asumir todo como gasto
            df['Tipo'] = 'Gasto'
        
        # Mostrar resumen de tipos detectados
        tipo_resumen = df['Tipo'].value_counts()
        print(f"   ✓ Tipos detectados:")
        for tipo, cantidad in tipo_resumen.items():
            importes_tipo = df[df['Tipo'] == tipo]['Importe'].sum()
            print(f"      {tipo}: {cantidad} transacciones, Total: ${importes_tipo:,.0f}")
        
        print(f"   ✓ Archivo procesado correctamente: {len(df)} transacciones")
        
        return df
    
    except Exception as e:
        print(f"   ❌ Error al leer {ruta_archivo}: {e}")
        import traceback
        print(f"   Detalle del error:")
        traceback.print_exc()
        return None

def combinar_datos(lista_archivos):
    """
    Combina múltiples archivos CSV de Meta.
    
    Args:
        lista_archivos: Lista de rutas a archivos CSV
        
    Returns:
        DataFrame combinado con todos los datos
    """
    dfs = []
    for archivo in lista_archivos:
        print(f"\n📄 Procesando archivo: {os.path.basename(archivo)}")
        df = leer_archivo_meta(archivo)
        if df is not None:
            # Agregar identificador de cuenta
            nombre_base = os.path.basename(archivo)
            df['Archivo'] = nombre_base
            dfs.append(df)
            print(f"   ✅ Archivo agregado: {len(df)} transacciones")
        else:
            print(f"   ⚠️  Archivo omitido por errores")
    
    if not dfs:
        raise ValueError("No se pudieron leer archivos válidos")
    
    print(f"\n📊 Total de archivos procesados: {len(dfs)}")
    return pd.concat(dfs, ignore_index=True)

def calcular_metricas(df):
    """
    Calcula métricas agregadas por día.
    
    Args:
        df: DataFrame con los datos
        
    Returns:
        DataFrame con métricas diarias
    """
    # Agrupar por fecha
    diario = df.groupby('Fecha').agg({
        'Importe': [
            ('Total', 'sum'),
            ('Cantidad_Transacciones', 'count')
        ]
    }).reset_index()
    
    # Aplanar columnas multi-nivel
    diario.columns = ['Fecha', 'Total', 'Cantidad_Transacciones']
    
    # Separar gastos y depósitos
    gastos = df[df['Tipo'] == 'Gasto'].groupby('Fecha')['Importe'].sum().reset_index()
    gastos.columns = ['Fecha', 'Gastos']
    
    depositos = df[df['Tipo'] == 'Depósito'].groupby('Fecha')['Importe'].sum().reset_index()
    depositos.columns = ['Fecha', 'Depósitos']
    
    # Combinar todas las métricas
    metricas = diario.merge(gastos, on='Fecha', how='left')
    metricas = metricas.merge(depositos, on='Fecha', how='left')
    
    # Rellenar valores nulos con 0
    metricas['Gastos'] = metricas['Gastos'].fillna(0)
    metricas['Depósitos'] = metricas['Depósitos'].fillna(0)
    
    # Calcular diferencia (Depósitos - Gastos)
    metricas['Diferencia'] = metricas['Depósitos'] - metricas['Gastos']
    
    # Calcular balance acumulado
    metricas['Balance_Acumulado'] = metricas['Diferencia'].cumsum()
    
    # Ordenar por fecha
    metricas = metricas.sort_values('Fecha')
    
    return metricas

def crear_dashboard(df, metricas):
    """
    Crea el dashboard interactivo con múltiples gráficas.
    
    Args:
        df: DataFrame original con todas las transacciones
        metricas: DataFrame con métricas diarias calculadas
        
    Returns:
        Figura de Plotly
    """
    # Crear subplots
    fig = make_subplots(
        rows=3, cols=2,
        subplot_titles=(
            'Costos Diarios en Meta',
            'Depósitos vs Gastos',
            'Diferencia Diaria (Depósitos - Gastos)',
            'Balance Acumulado',
            'Distribución de Transacciones',
            'Resumen Semanal'
        ),
        specs=[
            [{"type": "scatter"}, {"type": "bar"}],
            [{"type": "scatter"}, {"type": "scatter"}],
            [{"type": "bar"}, {"type": "bar"}]
        ],
        vertical_spacing=0.12,
        horizontal_spacing=0.10
    )
    
    # Colores personalizados
    color_gastos = '#FF6B6B'
    color_depositos = '#4ECDC4'
    color_diferencia = '#45B7D1'
    color_balance = '#96CEB4'
    
    # 1. Costos Diarios (línea + área)
    fig.add_trace(
        go.Scatter(
            x=metricas['Fecha'],
            y=metricas['Gastos'],
            mode='lines+markers',
            name='Gastos Diarios',
            line=dict(color=color_gastos, width=2),
            marker=dict(size=6),
            fill='tozeroy',
            fillcolor='rgba(255, 107, 107, 0.2)',
            hovertemplate='<b>Fecha:</b> %{x|%d/%m/%Y}<br><b>Gastos:</b> $%{y:,.0f}<extra></extra>'
        ),
        row=1, col=1
    )
    
    # 2. Depósitos vs Gastos (barras agrupadas)
    fig.add_trace(
        go.Bar(
            x=metricas['Fecha'],
            y=metricas['Depósitos'],
            name='Depósitos',
            marker_color=color_depositos,
            hovertemplate='<b>Fecha:</b> %{x|%d/%m/%Y}<br><b>Depósitos:</b> $%{y:,.0f}<extra></extra>'
        ),
        row=1, col=2
    )
    
    fig.add_trace(
        go.Bar(
            x=metricas['Fecha'],
            y=metricas['Gastos'],
            name='Gastos',
            marker_color=color_gastos,
            hovertemplate='<b>Fecha:</b> %{x|%d/%m/%Y}<br><b>Gastos:</b> $%{y:,.0f}<extra></extra>'
        ),
        row=1, col=2
    )
    
    # 3. Diferencia Diaria
    colores_diferencia = [color_depositos if x >= 0 else color_gastos for x in metricas['Diferencia']]
    
    fig.add_trace(
        go.Scatter(
            x=metricas['Fecha'],
            y=metricas['Diferencia'],
            mode='lines+markers',
            name='Diferencia',
            line=dict(color=color_diferencia, width=2),
            marker=dict(size=6, color=colores_diferencia),
            hovertemplate='<b>Fecha:</b> %{x|%d/%m/%Y}<br><b>Diferencia:</b> $%{y:,.0f}<extra></extra>'
        ),
        row=2, col=1
    )
    
    # Agregar línea de referencia en 0
    fig.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.5, row=2, col=1)
    
    # 4. Balance Acumulado
    fig.add_trace(
        go.Scatter(
            x=metricas['Fecha'],
            y=metricas['Balance_Acumulado'],
            mode='lines+markers',
            name='Balance Acumulado',
            line=dict(color=color_balance, width=3),
            marker=dict(size=6),
            fill='tozeroy',
            fillcolor='rgba(150, 206, 180, 0.2)',
            hovertemplate='<b>Fecha:</b> %{x|%d/%m/%Y}<br><b>Balance:</b> $%{y:,.0f}<extra></extra>'
        ),
        row=2, col=2
    )
    
    # 5. Distribución de Transacciones (por tipo)
    tipo_counts = df['Tipo'].value_counts()
    tipo_importes = df.groupby('Tipo')['Importe'].sum()
    
    # Crear lista de colores en el orden correcto
    colores_por_tipo = []
    for tipo in tipo_importes.index:
        if tipo == 'Depósito':
            colores_por_tipo.append(color_depositos)
        else:  # Gasto
            colores_por_tipo.append(color_gastos)
    
    fig.add_trace(
        go.Bar(
            x=tipo_importes.index,
            y=tipo_importes.values,
            name='Importe por Tipo',
            marker_color=colores_por_tipo,
            text=[f'${v:,.0f}' for v in tipo_importes.values],
            textposition='outside',
            hovertemplate='<b>%{x}</b><br>Importe Total: $%{y:,.0f}<extra></extra>'
        ),
        row=3, col=1
    )
    
    # 6. Resumen Semanal
    metricas['Semana'] = metricas['Fecha'].dt.to_period('W').astype(str)
    semanal = metricas.groupby('Semana').agg({
        'Gastos': 'sum',
        'Depósitos': 'sum',
        'Diferencia': 'sum'
    }).reset_index()
    
    fig.add_trace(
        go.Bar(
            x=semanal['Semana'],
            y=semanal['Gastos'],
            name='Gastos Semanales',
            marker_color=color_gastos,
            hovertemplate='<b>Semana:</b> %{x}<br><b>Gastos:</b> $%{y:,.0f}<extra></extra>'
        ),
        row=3, col=2
    )
    
    fig.add_trace(
        go.Bar(
            x=semanal['Semana'],
            y=semanal['Depósitos'],
            name='Depósitos Semanales',
            marker_color=color_depositos,
            hovertemplate='<b>Semana:</b> %{x}<br><b>Depósitos:</b> $%{y:,.0f}<extra></extra>'
        ),
        row=3, col=2
    )
    
    # Actualizar diseño general
    fig.update_layout(
        title={
            'text': '<b>Dashboard de Análisis - Facturación Meta</b><br>' +
                   f'<sub>Período: {metricas["Fecha"].min().strftime("%d/%m/%Y")} - {metricas["Fecha"].max().strftime("%d/%m/%Y")}</sub>',
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 24}
        },
        showlegend=True,
        height=1400,
        hovermode='x unified',
        plot_bgcolor='rgba(240, 240, 240, 0.5)',
        paper_bgcolor='white',
        font=dict(family="Arial, sans-serif", size=11)
    )
    
    # Actualizar ejes
    fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='lightgray')
    fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='lightgray')
    
    # Formatear ejes Y con formato de moneda
    for i in range(1, 4):
        for j in range(1, 3):
            fig.update_yaxes(tickformat='$,.0f', row=i, col=j)
    
    return fig

def generar_reporte_texto(df, metricas):
    """
    Genera un reporte de texto con estadísticas clave.
    
    Args:
        df: DataFrame original
        metricas: DataFrame con métricas diarias
        
    Returns:
        String con el reporte
    """
    total_gastos = metricas['Gastos'].sum()
    total_depositos = metricas['Depósitos'].sum()
    balance_final = metricas['Balance_Acumulado'].iloc[-1]
    
    promedio_gasto_diario = metricas['Gastos'].mean()
    max_gasto_dia = metricas['Gastos'].max()
    fecha_max_gasto = metricas[metricas['Gastos'] == max_gasto_dia]['Fecha'].iloc[0]
    
    total_transacciones = len(df)
    transacciones_gasto = len(df[df['Tipo'] == 'Gasto'])
    transacciones_deposito = len(df[df['Tipo'] == 'Depósito'])
    
    reporte = f"""
╔══════════════════════════════════════════════════════════════════╗
║           REPORTE DE ANÁLISIS - FACTURACIÓN META                 ║
╚══════════════════════════════════════════════════════════════════╝

📅 PERÍODO DE ANÁLISIS
   Desde: {metricas['Fecha'].min().strftime('%d/%m/%Y')}
   Hasta: {metricas['Fecha'].max().strftime('%d/%m/%Y')}
   Días analizados: {len(metricas)}

💰 RESUMEN FINANCIERO
   Total Gastos:      ${total_gastos:,.0f}
   Total Depósitos:   ${total_depositos:,.0f}
   ─────────────────────────────────────────
   Balance Final:     ${balance_final:,.0f}
   
📊 ESTADÍSTICAS DIARIAS
   Promedio gasto/día:  ${promedio_gasto_diario:,.0f}
   Máximo gasto (día):  ${max_gasto_dia:,.0f}
   Fecha máximo gasto:  {fecha_max_gasto.strftime('%d/%m/%Y')}

🔢 TRANSACCIONES
   Total:              {total_transacciones}
   Gastos:             {transacciones_gasto} ({transacciones_gasto/total_transacciones*100:.1f}%)
   Depósitos:          {transacciones_deposito} ({transacciones_deposito/total_transacciones*100:.1f}%)

{'─'*68}
"""
    return reporte

def main():
    """Función principal del script."""
    print("=" * 70)
    print("  DASHBOARD INTERACTIVO DE ANÁLISIS DE FACTURACIÓN META v2.0")
    print("=" * 70)
    print()
    
    # Verificar argumentos
    if len(sys.argv) < 2:
        print("❌ Error: Debes proporcionar al menos un archivo CSV")
        print()
        print("📖 Uso:")
        print("   python dashboard_meta_analytics.py archivo1.csv [archivo2.csv ...]")
        print()
        print("📝 Ejemplo:")
        print("   python dashboard_meta_analytics.py datos_meta_cuenta1.csv datos_meta_cuenta2.csv")
        print()
        sys.exit(1)
    
    archivos = sys.argv[1:]
    
    # Verificar que los archivos existan
    for archivo in archivos:
        if not os.path.exists(archivo):
            print(f"❌ Error: El archivo '{archivo}' no existe")
            sys.exit(1)
    
    print(f"📂 Archivos a procesar: {len(archivos)}")
    for i, archivo in enumerate(archivos, 1):
        print(f"   {i}. {os.path.basename(archivo)}")
    print()
    
    # Procesar datos
    print("⚙️  Procesando datos...")
    try:
        df = combinar_datos(archivos)
        print(f"\n✅ {len(df)} transacciones cargadas en total")
        
        metricas = calcular_metricas(df)
        print(f"✅ Métricas calculadas para {len(metricas)} días")
        print()
        
        # Mostrar reporte de texto
        print(generar_reporte_texto(df, metricas))
        
        # Crear dashboard
        print("📊 Generando dashboard interactivo...")
        fig = crear_dashboard(df, metricas)
        
        # Guardar dashboard
        nombre_salida = f"dashboard_meta_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        fig.write_html(nombre_salida)
        
        print(f"   ✓ Dashboard guardado como: {nombre_salida}")
        print()
        print("✅ ¡Proceso completado exitosamente!")
        print()
        print(f"🌐 Abre el archivo '{nombre_salida}' en tu navegador para ver el dashboard")
        print()
        
    except Exception as e:
        print(f"❌ Error al procesar datos: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()