# 📊 Análisis del Archivo datos.sav

## 🔍 ¿Qué es un archivo .sav?

Un archivo `.sav` es el formato nativo de **SPSS** (Statistical Package for the Social Sciences), uno de los software estadísticos más utilizados en investigación social, psicología, y análisis de encuestas. Este formato preserva no solo los datos, sino también metadatos muy valiosos como:

- **Etiquetas descriptivas** de las variables (nombres largos y explicativos)
- **Etiquetas de valores** (por ejemplo: 1 = "Hombre", 2 = "Mujer")
- **Tipos de datos** originales
- **Rangos de valores perdidos**
- **Información de formato y ancho**

## 📈 Características del Dataset

### Información Básica
- **Registros (filas)**: 2,418 personas encuestadas
- **Variables (columnas)**: 265 preguntas/características
- **Total de celdas**: 640,770 datos
- **Formato**: Encuesta de satisfacción y bienestar

### Estructura del Contenido
El archivo contiene lo que es una **Encuesta de Satisfacción de Vida y Bienestar** con las siguientes características:

#### � Variables Principales de Satisfacción:
- **Q_1**: Satisfacción general con la vida (escala 1-5)
  - Media: 4.37/5 (Alto nivel de satisfacción)
  - 58% reporta estar "Muy satisfecho"
- **Q_2**: Calificación de calidad de vida (escala 1-5)
  - Media: 3.68/5 (Nivel moderado-alto)
  - 40.4% reporta nivel "Ni bajo, ni alto"
- **Q_3**: Nivel de felicidad (escala 1-5)
  - Media: 4.29/5 (Alto nivel de felicidad)
  - 51.1% reporta ser "Muy feliz"

#### 🏷️ Clasificación de Variables por Tipo:
- **Identificadores**: 1 variable (SbjNum - folio único)
- **Escalas Likert**: 222 variables (mayoría del cuestionario)
- **Variables de texto libre**: 5 variables (comentarios, direcciones)
- **Variables categóricas**: 3 variables (respuestas "Otro")
- **Fechas y tiempo**: 2 variables (Date, Duration)
- **Demográficos**: Variables de ingreso, salud, seguridad, etc.

#### 📊 Patrones de Preguntas:
- **68 grupos** de preguntas principales (Q_1 a Q_96)
- **Preguntas con múltiples opciones**: 
  - Q_23: Servicios de salud (9 opciones)
  - Q_34: Destino de ingresos (14 opciones)
  - Q_46: Conductas riesgosas al conducir (6 opciones)
  - Q_67: Formas de participación ciudadana (8 opciones)

#### 🔍 Calidad de los Datos:
- **190 variables** (71.7%) con datos 100% completos
- **75 variables** con algunos valores faltantes
- **55 variables** con menos del 50% de datos (mayormente opciones "Otro")
- **Sin duplicados** en el identificador principal (SbjNum)

#### 📈 Correlaciones Principales:
Las variables principales de bienestar muestran correlaciones moderadas:
- Satisfacción ↔ Felicidad: 0.488
- Satisfacción ↔ Calidad de vida: 0.426  
- Calidad de vida ↔ Felicidad: 0.366

#### 🏗️ Estructura Jerárquica:
- **Pregunta principal** + **Sub-opciones** (Q_X_O1, Q_X_O2, etc.)
- **Preguntas con especificación** (Q_X_S para "Otro, especificar")
- **Agrupaciones temáticas**: Salud, ingresos, seguridad, participación ciudadana

#### 📋 Metadatos Completos:
- **247 variables** con etiquetas de valores definidas
- **Escalas consistentes** (1-5 o 1-6 con opción "No sabe")
- **Etiquetas descriptivas** para cada opción de respuesta
- **Fecha de creación** y **modificación** del archivo

---

## 🗄️ **DISEÑO DE BASE DE DATOS POSTGRESQL**

Basándose en el análisis detallado de los datos, se han identificado varios enfoques para el diseño de la base de datos PostgreSQL:

### 📊 **Análisis de Estructura de Datos**

#### Patrones de Datos Identificados:
1. **Variables principales** (Q_1, Q_2, Q_3) - Métricas core de bienestar
2. **Variables demográficas** - Información del perfil del encuestado  
3. **Escalas Likert múltiples** - Mayoría del cuestionario (222 variables)
4. **Preguntas con opciones múltiples** - Grupos relacionados (Q_X_O1, Q_X_O2...)
5. **Respuestas de texto libre** - Comentarios y especificaciones
6. **Variables de control** - Fechas, duración, identificadores

#### Características para Optimización:
- **Alta cardinalidad**: SbjNum (identificador único)
- **Baja cardinalidad**: Variables categóricas (≤20 valores únicos)
- **Datos faltantes estructurados**: Variables "Otro" con patrones predecibles
- **Relaciones jerárquicas**: Preguntas principales con sub-preguntas

### 🎯 **Propuestas de Diseño Recomendadas**

#### 1. **DISEÑO HÍBRIDO** (Recomendado para producción)
- **Variables críticas desnormalizadas** (satisfacción, demográficos)
- **Variables secundarias normalizadas** (resto de preguntas)
- **Arrays PostgreSQL** para preguntas múltiples
- **JSONB** para flexibilidad adicional
- **Performance optimal** para consultas frecuentes

#### 2. **DISEÑO JSONB** (Recomendado para MVP)
- **Máxima flexibilidad** de esquema
- **Desarrollo ágil** con cambios rápidos
- **Campos calculados** extraídos para búsquedas
- **Índices GIN** para consultas complejas

#### 3. **DISEÑO NORMALIZADO** (Recomendado para enterprise)
- **Estructura formal** escalable
- **Integridad referencial** completa
- **Vistas materializadas** para performance
- **Auditoria y compliance** nativos

#### 4. **DISEÑO ANALÍTICO** (Recomendado para BI)
- **Particionado temporal** para escalabilidad
- **Star schema** para análisis
- **Métricas pre-calculadas** para reportes
- **Compatible con herramientas BI**

### 📊 **Consultas de Búsqueda Optimizadas**

```sql
-- Búsqueda por bienestar alto
SELECT * FROM encuestas 
WHERE categoria_bienestar = 'ALTO' 
  AND actividad_principal = 1;

-- Búsqueda por múltiples criterios
SELECT * FROM respuestas_detalle rd
JOIN respuestas r ON rd.respuesta_id = r.id
WHERE rd.pregunta_codigo = 'Q_1' 
  AND rd.valor_numerico BETWEEN 4 AND 5;

-- Búsqueda de texto completo
SELECT * FROM encuestas_documentos
WHERE to_tsvector('spanish', comentarios_texto) 
  @@ plainto_tsquery('spanish', 'satisfecho trabajo');

-- Análisis agregado por demografía
SELECT 
    actividad_principal,
    AVG(indice_bienestar) as bienestar_promedio,
    COUNT(*) as total_respuestas
FROM encuestas
GROUP BY actividad_principal
ORDER BY bienestar_promedio DESC;
```

### 🔧 **Archivos de Análisis Disponibles**

- `main.py` - Análisis completo del archivo SAV
- `analisis_bd.py` - Análisis específico para diseño de BD
- `analisis_contenido.py` - Análisis detallado de variables y contenido
- `propuestas_diseno_bd.py` - Propuestas completas de esquemas PostgreSQL
- `diccionario_completo.json` - Metadata completa exportada (250KB)

## 🔧 Cómo Leer y Trabajar con el Archivo

### Instalación de Dependencias
```bash
pip install pyreadstat pandas numpy
```

### Código Básico para Cargar el Archivo

```python
import pyreadstat
import pandas as pd

# Cargar el archivo .sav
df, meta = pyreadstat.read_sav("datos.sav")

# Ver información básica
print(f"Filas: {df.shape[0]}, Columnas: {df.shape[1]}")
print("Primeras 5 filas:")
print(df.head())
```

### Acceder a los Metadatos

```python
# Nombres de las variables
print("Nombres de columnas:", meta.column_names)

# Etiquetas descriptivas (preguntas completas)
print("Etiquetas:", meta.column_labels)

# Etiquetas de valores (opciones de respuesta)
print("Valores codificados:")
for variable, etiquetas in meta.variable_value_labels.items():
    print(f"{variable}: {etiquetas}")
```

### Ejemplos de Análisis Comunes

#### 1. Estadísticas Descriptivas de Satisfacción
```python
# Analizar la satisfacción con la vida (Q_1)
satisfaccion = df['Q_1'].value_counts().sort_index()

# Mostrar con etiquetas legibles
for valor, cantidad in satisfaccion.items():
    etiqueta = meta.variable_value_labels['Q_1'][valor]
    porcentaje = (cantidad / len(df)) * 100
    print(f"{etiqueta}: {cantidad} ({porcentaje:.1f}%)")
```

**Resultados:**
- Nada satisfecha(o): 42 (1.7%)
- Poco satisfecha(o): 85 (3.5%)
- Ni satisfecha(o), ni insatisfecha(o): 212 (8.8%)
- Algo satisfecha(o): 674 (27.9%)
- Muy satisfecha(o): 1,403 (58.0%)

#### 2. Análisis por Grupos Demográficos
```python
# Análisis cruzado: Satisfacción por sexo
tabla_cruzada = pd.crosstab(df['SEXO'], df['Q_1'], normalize='index') * 100
print("Satisfacción con la vida por sexo (%):")
print(tabla_cruzada.round(1))
```

#### 3. Filtrado y Segmentación
```python
# Filtrar personas muy satisfechas con su vida
muy_satisfechos = df[df['Q_1'] == 5.0]
print(f"Personas muy satisfechas: {len(muy_satisfechos)} ({len(muy_satisfechos)/len(df)*100:.1f}%)")

# Análisis combinado: Hombres muy satisfechos
hombres_satisfechos = df[(df['SEXO'] == 1.0) & (df['Q_1'] >= 4.0)]
print(f"Hombres satisfechos/muy satisfechos: {len(hombres_satisfechos)}")
```

## 🎯 Variables Clave para Análisis

### Variables de Bienestar (Principales)
1. **Q_1**: Satisfacción con la vida (1-5, donde 5 = Muy satisfecha/o)
   - Media: 4.37, Mediana: 5.0
   - 58% reporta estar "muy satisfecho"

2. **Q_2**: Calidad de vida (1-5, donde 5 = Muy alta)
   - Media: 3.68, Mediana: 4.0
   - Distribución más equilibrada

3. **Q_3**: Nivel de felicidad (1-5, donde 5 = Muy feliz)
   - Media: 4.29, Mediana: 5.0
   - 51% reporta estar "muy feliz"

### Variables Demográficas Importantes
- **SEXO**: Género del encuestado
- **Q_4**: Actividad principal (trabajo, estudios, hogar, etc.)
- **Q_16**: Porcentaje de aporte al ingreso familiar
- **Q_17**: Situación económica del hogar

## 🔍 Exploración de Datos Avanzada

### Identificar Variables con Valores Perdidos
```python
# Variables con más valores perdidos
missing_data = df.isnull().sum().sort_values(ascending=False)
print("Top 10 variables con valores perdidos:")
for var, cantidad in missing_data.head(10).items():
    porcentaje = (cantidad / len(df)) * 100
    print(f"{var}: {cantidad} ({porcentaje:.1f}%)")
```

### Crear Diccionario de Variables
```python
# Generar diccionario completo de variables para referencia
diccionario = {}
for col, label in zip(meta.column_names, meta.column_labels):
    diccionario[col] = {
        "descripcion": label,
        "tipo": "numérico" if df[col].dtype in ['int64', 'float64'] else "texto",
        "valores": meta.variable_value_labels.get(col, {}),
        "valores_unicos": len(df[col].dropna().unique())
    }

# Guardar como JSON para consulta
import json
with open("diccionario_variables.json", "w", encoding="utf-8") as f:
    json.dump(diccionario, f, ensure_ascii=False, indent=2)
```

## 📚 Patrones de Organización

El archivo está organizado en grupos de variables:

1. **Variables Q_**: Preguntas principales de la encuesta (106 variables)
2. **Variables T_**: Variables transformadas o calculadas (148 variables)
3. **Variables de control**: Identificación, fechas, duración
4. **Variables derivadas**: NSE2024, FACTOR, CALIDAD_VIDA

## ⚠️ Consideraciones Importantes

### Valores Especiales
- **Valor 6**: Frecuentemente usado para "No sabe/No contestó"
- **Valores negativos**: Pueden indicar filtros o respuestas no aplicables
- **Valores perdidos**: Aparecen como `NaN` en pandas

### Recomendaciones de Análisis
1. **Siempre revisar las etiquetas** antes de interpretar valores numéricos
2. **Manejar valores perdidos** apropiadamente según el tipo de análisis
3. **Considerar los filtros de la encuesta** (algunas preguntas solo aplicaban a ciertos grupos)
4. **Verificar la consistencia** entre variables relacionadas

## 🚀 Próximos Pasos Sugeridos

1. **Análisis exploratorio completo** de variables demográficas
2. **Modelos predictivos** de satisfacción basados en otras variables
3. **Análisis de correlaciones** entre diferentes dimensiones de bienestar
4. **Segmentación de usuarios** según perfiles de respuesta
5. **Visualizaciones interactivas** de los resultados principales

---

## 📁 Archivos Generados

Durante este análisis se han creado varios archivos útiles para trabajar con los datos:

### Scripts de Análisis
- **`main.py`**: Script principal con análisis completo del archivo .sav
- **`analisis_especifico.py`**: Análisis detallado de variables de bienestar y demográficas
- **`ejemplos_practicos.py`**: Ejemplos prácticos de análisis estadístico
- **`utilidades_sav.py`**: Clase utilitaria para exportar y transformar datos

### Archivos de Datos Exportados
- **`diccionario.json`**: Diccionario básico de variables (original)
- **`diccionario_detallado.json`**: Diccionario completo con estadísticas y metadatos
- **`datos_bienestar.csv`**: Dataset limpio con variables principales de bienestar
- **`analisis_completo.xlsx`**: Archivo Excel con datos, diccionario y estadísticas

### Archivos de Documentación
- **`README.md`**: Esta guía completa
- **`.gitignore`**: Configuración para control de versiones

## 🚀 Cómo Empezar

1. **Instalar dependencias**:
   ```bash
   pip install pyreadstat pandas numpy openpyxl
   ```

2. **Análisis básico**:
   ```bash
   python main.py
   ```

3. **Ejemplos prácticos**:
   ```bash
   python ejemplos_practicos.py
   ```

4. **Generar archivos exportados**:
   ```bash
   python utilidades_sav.py
   ```

---

*Este archivo forma parte de una encuesta de satisfacción y bienestar con 2,418 participantes y 265 variables. Los datos están listos para análisis estadístico avanzado usando Python, R, o SPSS.*