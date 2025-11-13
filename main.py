import pyreadstat
import json
import pandas as pd

def analizar_archivo_sav(ruta_archivo):
    """
    Función para analizar completamente un archivo .sav
    """
    print("="*80)
    print("🔍 ANÁLISIS COMPLETO DEL ARCHIVO .SAV")
    print("="*80)
    
    # Lee los datos y los metadatos
    df, meta = pyreadstat.read_sav(ruta_archivo)
    
    # 1. INFORMACIÓN BÁSICA DEL DATASET
    print("\n📊 INFORMACIÓN BÁSICA DEL DATASET")
    print("-" * 50)
    print(f"Número de filas (registros): {df.shape[0]:,}")
    print(f"Número de columnas (variables): {df.shape[1]:,}")
    print(f"Total de celdas: {df.shape[0] * df.shape[1]:,}")
    
    # 2. METADATOS DISPONIBLES
    print("\n📝 METADATOS DISPONIBLES")
    print("-" * 50)
    print("Atributos del objeto meta:")
    atributos_meta = [attr for attr in dir(meta) if not attr.startswith('_')]
    for attr in atributos_meta:
        try:
            valor = getattr(meta, attr)
            if callable(valor):
                print(f"  📌 {attr}: (método)")
            else:
                print(f"  📌 {attr}: {type(valor).__name__}")
        except:
            print(f"  📌 {attr}: (no accesible)")
    
    # 3. ESTRUCTURA DE LAS VARIABLES
    print("\n🏷️  ESTRUCTURA DE LAS VARIABLES")
    print("-" * 50)
    print(f"Total de variables: {len(meta.column_names)}")
    
    # Mostrar las primeras 10 variables como ejemplo
    print("\nPrimeras 10 variables:")
    for i in range(min(10, len(meta.column_names))):
        var_name = meta.column_names[i]
        var_label = meta.column_labels[i] if i < len(meta.column_labels) else "Sin etiqueta"
        print(f"  {i+1:2d}. {var_name:<15} | {var_label[:60]}...")
    
    if len(meta.column_names) > 10:
        print(f"  ... y {len(meta.column_names) - 10} variables más")
    
    # 4. TIPOS DE DATOS
    print("\n� TIPOS DE DATOS")
    print("-" * 50)
    tipos_pandas = df.dtypes.value_counts()
    print("Tipos de datos en pandas:")
    for tipo, cantidad in tipos_pandas.items():
        print(f"  {tipo}: {cantidad} variables")
    
    # Información de tipos originales de SPSS
    if hasattr(meta, 'original_variable_types') and meta.original_variable_types:
        tipos_originales = {}
        for var, tipo in meta.original_variable_types.items():
            if tipo in tipos_originales:
                tipos_originales[tipo] += 1
            else:
                tipos_originales[tipo] = 1
        
        print("\nTipos originales en SPSS:")
        for tipo, cantidad in tipos_originales.items():
            tipo_nombre = "Numérico" if tipo == 0 else "Texto/String"
            print(f"  Tipo {tipo} ({tipo_nombre}): {cantidad} variables")
    
    # 5. VARIABLES CON ETIQUETAS DE VALORES
    print("\n🏷️  VARIABLES CON ETIQUETAS DE VALORES")
    print("-" * 50)
    if meta.variable_value_labels:
        print(f"Variables con etiquetas de valores: {len(meta.variable_value_labels)}")
        
        # Mostrar ejemplos de las primeras 5 variables con etiquetas
        ejemplos_mostrados = 0
        for var, etiquetas in meta.variable_value_labels.items():
            if ejemplos_mostrados < 5:
                print(f"\n  📌 {var}:")
                for valor, etiqueta in etiquetas.items():
                    print(f"     {valor}: {etiqueta}")
                ejemplos_mostrados += 1
        
        if len(meta.variable_value_labels) > 5:
            print(f"\n  ... y {len(meta.variable_value_labels) - 5} variables más con etiquetas")
    else:
        print("No hay variables con etiquetas de valores.")
    
    # 6. VALORES PERDIDOS/MISSING
    print("\n❓ VALORES PERDIDOS")
    print("-" * 50)
    missing_info = df.isnull().sum()
    variables_con_missing = missing_info[missing_info > 0]
    
    if len(variables_con_missing) > 0:
        print(f"Variables con valores perdidos: {len(variables_con_missing)}")
        print("\nTop 10 variables con más valores perdidos:")
        top_missing = variables_con_missing.sort_values(ascending=False).head(10)
        for var, cantidad in top_missing.items():
            porcentaje = (cantidad / len(df)) * 100
            print(f"  {var:<15}: {cantidad:>6,} ({porcentaje:5.1f}%)")
    else:
        print("No hay valores perdidos en el dataset.")
    
    # 7. MUESTRA DE DATOS
    print("\n📋 MUESTRA DE DATOS")
    print("-" * 50)
    print("Primeras 3 filas:")
    pd.set_option('display.max_columns', 5)
    pd.set_option('display.width', 80)
    print(df.head(3))
    
    return df, meta

# Ejecutar el análisis
ruta_archivo = "datos.sav"
df, meta = analizar_archivo_sav(ruta_archivo)