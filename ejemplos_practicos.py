"""
📊 EJEMPLOS PRÁCTICOS DE ANÁLISIS DEL ARCHIVO .SAV
=================================================

Este script contiene ejemplos prácticos de cómo trabajar con el archivo datos.sav
"""

import pyreadstat
import pandas as pd
import numpy as np

def cargar_datos():
    """Carga los datos y metadatos del archivo .sav"""
    df, meta = pyreadstat.read_sav("datos.sav")
    print("✅ Datos cargados exitosamente")
    print(f"   📊 {df.shape[0]:,} filas x {df.shape[1]} columnas")
    return df, meta

def ejemplo_1_estadisticas_basicas(df, meta):
    """
    Ejemplo 1: Estadísticas básicas de variables de satisfacción
    """
    print("\n" + "="*60)
    print("📈 EJEMPLO 1: ESTADÍSTICAS BÁSICAS DE SATISFACCIÓN")
    print("="*60)
    
    variables_satisfaccion = ['Q_1', 'Q_2', 'Q_3']
    
    for var in variables_satisfaccion:
        print(f"\n🔹 {var}: {meta.column_labels[meta.column_names.index(var)]}")
        
        # Estadísticas descriptivas
        stats = df[var].describe()
        print(f"   Media: {stats['mean']:.2f}")
        print(f"   Mediana: {stats['50%']:.2f}")
        print(f"   Desviación estándar: {stats['std']:.2f}")
        
        # Distribución de frecuencias con etiquetas
        print("   Distribución:")
        freq = df[var].value_counts().sort_index()
        for valor, cantidad in freq.items():
            porcentaje = (cantidad / len(df)) * 100
            etiqueta = meta.variable_value_labels[var].get(valor, "Sin etiqueta")
            print(f"     {valor}: {cantidad:4d} ({porcentaje:5.1f}%) - {etiqueta}")

def ejemplo_2_analisis_cruzado(df, meta):
    """
    Ejemplo 2: Análisis cruzado entre variables
    """
    print("\n" + "="*60)
    print("🔍 EJEMPLO 2: ANÁLISIS CRUZADO")
    print("="*60)
    
    # Satisfacción con la vida por sexo
    if 'SEXO' in df.columns and 'Q_1' in df.columns:
        print("\n📊 Satisfacción con la vida (Q_1) por SEXO:")
        
        tabla = pd.crosstab(df['SEXO'], df['Q_1'], margins=True, margins_name="Total")
        print("\nFrecuencias absolutas:")
        print(tabla)
        
        # Porcentajes por fila
        tabla_pct = pd.crosstab(df['SEXO'], df['Q_1'], normalize='index') * 100
        print("\nPorcentajes por sexo:")
        print(tabla_pct.round(1))
        
        # Interpretación con etiquetas
        print("\n📝 Interpretación:")
        for sexo in df['SEXO'].dropna().unique():
            if not pd.isna(sexo):
                etiqueta_sexo = meta.variable_value_labels.get('SEXO', {}).get(sexo, f"Sexo {sexo}")
                muy_satisfechos = len(df[(df['SEXO'] == sexo) & (df['Q_1'] == 5.0)])
                total_sexo = len(df[df['SEXO'] == sexo])
                pct = (muy_satisfechos / total_sexo) * 100 if total_sexo > 0 else 0
                print(f"   {etiqueta_sexo}: {muy_satisfechos}/{total_sexo} ({pct:.1f}%) muy satisfechos")

def ejemplo_3_filtros_avanzados(df, meta):
    """
    Ejemplo 3: Filtros y segmentación avanzada
    """
    print("\n" + "="*60)
    print("🎯 EJEMPLO 3: FILTROS Y SEGMENTACIÓN")
    print("="*60)
    
    # Personas muy satisfechas en múltiples dimensiones
    print("\n🔹 Personas muy satisfechas en múltiples dimensiones:")
    
    # Filtro: Muy satisfechos en vida (5), alta calidad de vida (4-5), y muy felices (5)
    filtro_triple = df[
        (df['Q_1'] == 5.0) &  # Muy satisfecho con la vida
        (df['Q_2'] >= 4.0) &  # Alta calidad de vida
        (df['Q_3'] == 5.0)    # Muy feliz
    ]
    
    pct_triple = (len(filtro_triple) / len(df)) * 100
    print(f"   Personas que cumplen los 3 criterios: {len(filtro_triple):,} ({pct_triple:.1f}%)")
    
    # Análisis por actividad principal (Q_4)
    if 'Q_4' in df.columns:
        print("\n🔹 Satisfacción por actividad principal:")
        
        for actividad in sorted(df['Q_4'].dropna().unique()):
            if not pd.isna(actividad):
                filtro_actividad = df[df['Q_4'] == actividad]
                satisfaccion_alta = len(filtro_actividad[filtro_actividad['Q_1'] >= 4.0])
                total_actividad = len(filtro_actividad)
                pct_sat = (satisfaccion_alta / total_actividad) * 100 if total_actividad > 0 else 0
                
                etiqueta_act = meta.variable_value_labels.get('Q_4', {}).get(actividad, f"Actividad {actividad}")
                print(f"   {etiqueta_act}: {satisfaccion_alta}/{total_actividad} ({pct_sat:.1f}%) satisfechos")

def ejemplo_4_manejo_valores_perdidos(df):
    """
    Ejemplo 4: Manejo de valores perdidos
    """
    print("\n" + "="*60)
    print("❓ EJEMPLO 4: MANEJO DE VALORES PERDIDOS")
    print("="*60)
    
    # Análisis de valores perdidos
    missing_stats = df.isnull().sum().sort_values(ascending=False)
    variables_con_missing = missing_stats[missing_stats > 0]
    
    print(f"\n📊 Variables con valores perdidos: {len(variables_con_missing)} de {len(df.columns)}")
    
    if len(variables_con_missing) > 0:
        print("\nTop 10 variables con más valores perdidos:")
        for i, (var, cantidad) in enumerate(variables_con_missing.head(10).items()):
            porcentaje = (cantidad / len(df)) * 100
            print(f"   {i+1:2d}. {var:<15}: {cantidad:>6,} ({porcentaje:>5.1f}%)")
        
        # Estrategias de manejo
        print("\n🔧 Estrategias de manejo de valores perdidos:")
        print("   1. Variables con 100% missing: Posiblemente no aplicables o errores de codificación")
        print("   2. Variables con <5% missing: Se pueden imputar o eliminar")
        print("   3. Variables con 5-20% missing: Requieren análisis del patrón de pérdida")
        
        # Ejemplo de limpieza
        print("\n📝 Ejemplo de limpieza:")
        variables_principales = ['Q_1', 'Q_2', 'Q_3', 'SEXO']
        df_limpio = df[variables_principales].dropna()
        casos_eliminados = len(df) - len(df_limpio)
        pct_eliminados = (casos_eliminados / len(df)) * 100
        
        print(f"   Dataset original: {len(df):,} casos")
        print(f"   Dataset limpio (solo variables principales): {len(df_limpio):,} casos")
        print(f"   Casos eliminados: {casos_eliminados:,} ({pct_eliminados:.1f}%)")

def ejemplo_5_crear_variables_derivadas(df, meta):
    """
    Ejemplo 5: Crear variables derivadas y índices
    """
    print("\n" + "="*60)
    print("🧮 EJEMPLO 5: VARIABLES DERIVADAS E ÍNDICES")
    print("="*60)
    
    # Crear un índice de bienestar general
    print("\n🔹 Creando índice de bienestar general:")
    
    # Copiar dataframe para no modificar el original
    df_trabajo = df.copy()
    
    # Índice simple: promedio de Q_1, Q_2, Q_3 (excluyendo valores 6 = No sabe)
    variables_bienestar = ['Q_1', 'Q_2', 'Q_3']
    
    # Reemplazar valores 6 (No sabe) por NaN para el cálculo
    for var in variables_bienestar:
        df_trabajo[var] = df_trabajo[var].replace(6.0, np.nan)
    
    # Calcular índice
    df_trabajo['INDICE_BIENESTAR'] = df_trabajo[variables_bienestar].mean(axis=1)
    
    # Estadísticas del índice
    indice_stats = df_trabajo['INDICE_BIENESTAR'].describe()
    print(f"   Índice de Bienestar - Media: {indice_stats['mean']:.2f}")
    print(f"   Índice de Bienestar - Rango: {indice_stats['min']:.2f} - {indice_stats['max']:.2f}")
    
    # Categorizar el índice
    df_trabajo['CATEGORIA_BIENESTAR'] = pd.cut(
        df_trabajo['INDICE_BIENESTAR'],
        bins=[0, 2.5, 3.5, 4.5, 5.0],
        labels=['Bajo', 'Medio', 'Alto', 'Muy Alto']
    )
    
    print("\n📊 Distribución de categorías de bienestar:")
    distribucion = df_trabajo['CATEGORIA_BIENESTAR'].value_counts()
    for categoria, cantidad in distribucion.items():
        porcentaje = (cantidad / len(df_trabajo)) * 100
        print(f"   {categoria}: {cantidad:,} ({porcentaje:.1f}%)")
    
    # Validación del índice
    print("\n✅ Validación del índice:")
    correlaciones = df_trabajo[['INDICE_BIENESTAR'] + variables_bienestar].corr()['INDICE_BIENESTAR']
    for var in variables_bienestar:
        print(f"   Correlación con {var}: {correlaciones[var]:.3f}")

def main():
    """Función principal que ejecuta todos los ejemplos"""
    print("🚀 INICIANDO ANÁLISIS DE EJEMPLOS PRÁCTICOS")
    print("="*60)
    
    # Cargar datos
    df, meta = cargar_datos()
    
    # Ejecutar ejemplos
    ejemplo_1_estadisticas_basicas(df, meta)
    ejemplo_2_analisis_cruzado(df, meta)
    ejemplo_3_filtros_avanzados(df, meta)
    ejemplo_4_manejo_valores_perdidos(df)
    ejemplo_5_crear_variables_derivadas(df, meta)
    
    print("\n" + "="*60)
    print("✅ ANÁLISIS COMPLETADO")
    print("="*60)
    print("\n💡 Estos ejemplos muestran las principales técnicas para analizar")
    print("   archivos .sav usando Python. Puedes adaptarlos a tus necesidades")
    print("   específicas de investigación.")

if __name__ == "__main__":
    main()