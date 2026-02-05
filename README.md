# costos_meta
# Dashboard de Análisis de Facturación Meta 📊

## 🎯 Descripción
Este script genera un dashboard interactivo que analiza tus datos de facturación de Meta, mostrando:

- **Costos diarios** en Meta
- **Depósitos vs Gastos** comparativos
- **Diferencia diaria** entre depósitos y gastos
- **Balance acumulado** en el tiempo
- **Distribución de transacciones** por tipo
- **Resumen semanal** agregado

## 📋 Requisitos

### Instalación de Python
Necesitas tener Python 3.7 o superior instalado. Verifica con:
```bash
python --version
```

### Instalación de Dependencias
Instala las librerías necesarias ejecutando:

```bash
pip install pandas plotly numpy
```

O usando el archivo requirements.txt incluido:
```bash
pip install -r requirements.txt
```

## 🚀 Cómo Usar

### Paso 1: Preparar tus archivos
Coloca tus archivos CSV de Meta en la misma carpeta que el script.

### Paso 2: Ejecutar el script
Abre una terminal/consola en la carpeta del script y ejecuta:

```bash
python dashboard_meta_analytics.py archivo1.csv archivo2.csv
```

**Ejemplos:**

Un solo archivo:
```bash
python dashboard_meta_analytics.py 2025-11-01--2026-02-07_Resumen_Facturación.csv
```

Múltiples archivos (combina datos de varias cuentas):
```bash
python dashboard_meta_analytics.py 2025-11-01--2026-02-07_Resumen_Facturación.csv 2025-11-01--2026-02-07_Resumen_Facturación-2.csv
```

### Paso 3: Ver el dashboard
El script generará un archivo HTML con nombre similar a:
```
dashboard_meta_20260205_143022.html
```

Abre este archivo en tu navegador (Chrome, Firefox, Edge, Safari) para ver el dashboard interactivo.

## 📊 Características del Dashboard

### Gráfica 1: Costos Diarios
- Línea de tendencia de gastos diarios
- Área sombreada para mejor visualización
- Muestra la evolución de tus costos en Meta

### Gráfica 2: Depósitos vs Gastos
- Barras comparativas lado a lado
- Verde para depósitos, rojo para gastos
- Fácil identificación de días con depósitos

### Gráfica 3: Diferencia Diaria
- Muestra el neto diario (Depósitos - Gastos)
- Valores positivos = depositaste más de lo que gastaste
- Valores negativos = gastaste más de lo que depositaste

### Gráfica 4: Balance Acumulado
- Muestra tu balance total a lo largo del tiempo
- Ayuda a ver si estás depositando suficiente vs tus gastos
- Tendencia ascendente = depósitos superan gastos

### Gráfica 5: Distribución de Transacciones
- Total de importes por tipo de transacción
- Cuánto representa cada tipo en tu facturación

### Gráfica 6: Resumen Semanal
- Agregación de gastos y depósitos por semana
- Útil para ver patrones semanales

## 🔍 Interpretación de Resultados

### Reporte de Texto
Al ejecutar el script, verás un reporte en consola con:
- Período analizado
- Total de gastos y depósitos
- Balance final
- Promedio de gasto diario
- Día de mayor gasto
- Número de transacciones

### Dashboard Interactivo
- **Hover**: Pasa el mouse sobre cualquier punto para ver detalles
- **Zoom**: Haz clic y arrastra para hacer zoom en un área
- **Pan**: Doble clic para resetear zoom
- **Leyenda**: Haz clic en elementos de la leyenda para ocultarlos/mostrarlos

## 💡 Consejos

1. **Múltiples cuentas**: Si tienes varias cuentas de Meta, puedes analizar todas juntas pasando todos los archivos CSV

2. **Actualización regular**: Descarga tus reportes de Meta regularmente y ejecuta el script para ver tendencias actualizadas

3. **Comparación temporal**: Guarda los dashboards generados para comparar períodos diferentes

4. **Personalización**: El código está bien documentado, puedes modificarlo para agregar más gráficas o métricas

## 🐛 Solución de Problemas

### Error: "No se encontró el encabezado de datos"
- Verifica que el archivo CSV sea un reporte de facturación válido de Meta
- Asegúrate de no haber modificado manualmente el archivo

### Error: "ModuleNotFoundError"
- Instala las dependencias faltantes: `pip install pandas plotly numpy`

### El dashboard no se abre
- Verifica que tienes un navegador web instalado
- Intenta abrir el archivo HTML manualmente desde tu explorador de archivos

### Fechas incorrectas
- El script espera fechas en formato DD/MM/YYYY (estándar de Meta)
- Si tus archivos tienen otro formato, contacta para ajustar el script

## 📧 Soporte

Si tienes problemas o necesitas personalizaciones, puedes:
1. Revisar los mensajes de error en la consola
2. Verificar que tus archivos CSV tengan el formato correcto
3. Modificar el código según tus necesidades

## 📝 Formato de Archivos CSV

El script espera archivos CSV de Meta con esta estructura:
```
Fecha,Identificador de la transacción,Método de pago,Importe,Divisa
5/2/2026,25779363161748063-25592392140445165,No disponible,6.261,CLP
4/2/2026,25686845724333142-25722021080815601,Visa ···· 6418,77.000,CLP
```

**Notas importantes:**
- Las fechas deben estar en formato DD/MM/YYYY
- Los depósitos se identifican cuando el método de pago contiene "Visa" o "Mastercard"
- Los importes pueden tener separador de miles (punto o coma)
- La moneda debe estar en la columna "Divisa"

---

**Versión:** 1.0
**Fecha:** 05/02/2026
**Autor:** Claude


python graficos.py Facturainsta.csv Facturameta.csv
python graficos.py Facturameta.csv

python combinar_dashboards.py insta.html meta.html meta+insta.html