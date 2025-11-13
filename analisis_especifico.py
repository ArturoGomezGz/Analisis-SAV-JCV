import pyreadstat
import pandas as pd
import json

def analisis_especifico_encuesta():
    """
    Análisis específico de la encuesta de satisfacción/bienestar
    """
    # Cargar datos
    df, meta = pyreadstat.read_sav("datos.sav")
    
    print("="*80)
    print("📊 ANÁLISIS ESPECÍFICO DE LA ENCUESTA")
    print("="*80)
    
    # 1. ANÁLISIS DE VARIABLES DEMOGRÁFICAS
    print("\n👥 VARIABLES DEMOGRÁFICAS")
    print("-" * 50)
    
    # Buscar variables demográficas comunes
    variables_demo = []
    for i, (var, label) in enumerate(zip(meta.column_names, meta.column_labels)):
        label_lower = label.lower()
        if any(palabra in label_lower for palabra in ['sexo', 'edad', 'género', 'ingreso', 'escolaridad', 'educación']):
            variables_demo.append((var, label))
    
    print(f"Variables demográficas identificadas: {len(variables_demo)}")
    for var, label in variables_demo[:5]:  # Mostrar las primeras 5
        print(f"  📌 {var}: {label}")
        if var in meta.variable_value_labels:
            for valor, etiqueta in list(meta.variable_value_labels[var].items())[:3]:
                print(f"     {valor}: {etiqueta}")
    
    # 2. ANÁLISIS DE VARIABLES DE SATISFACCIÓN/BIENESTAR
    print("\n😊 VARIABLES DE SATISFACCIÓN/BIENESTAR")
    print("-" * 50)
    
    variables_satisfaccion = []
    for i, (var, label) in enumerate(zip(meta.column_names, meta.column_labels)):
        label_lower = label.lower()
        if any(palabra in label_lower for palabra in ['satisf', 'feliz', 'bienestar', 'calidad de vida']):
            variables_satisfaccion.append((var, label))
    
    print(f"Variables de satisfacción/bienestar: {len(variables_satisfaccion)}")
    for var, label in variables_satisfaccion[:5]:
        print(f"  📌 {var}: {label[:60]}...")
        if var in df.columns and df[var].notna().any():
            valores_unicos = sorted(df[var].dropna().unique())
            print(f"     Valores únicos: {valores_unicos[:5]}...")
    
    # 3. ESTADÍSTICAS DESCRIPTIVAS DE VARIABLES CLAVE
    print("\n📈 ESTADÍSTICAS DESCRIPTIVAS")
    print("-" * 50)
    
    # Analizar Q_1, Q_2, Q_3 (primeras preguntas de satisfacción)
    vars_principales = ['Q_1', 'Q_2', 'Q_3']
    
    for var in vars_principales:
        if var in df.columns:
            print(f"\n📊 {var}: {meta.column_labels[meta.column_names.index(var)][:50]}...")
            
            # Estadísticas básicas
            stats = df[var].describe()
            print(f"   Media: {stats['mean']:.2f} | Mediana: {stats['50%']:.2f}")
            print(f"   Min: {stats['min']:.1f} | Max: {stats['max']:.1f}")
            
            # Distribución de frecuencias
            freq = df[var].value_counts().sort_index()
            print("   Distribución:")
            for valor, cantidad in freq.items():
                porcentaje = (cantidad / len(df)) * 100
                etiqueta = ""
                if var in meta.variable_value_labels and valor in meta.variable_value_labels[var]:
                    etiqueta = f" ({meta.variable_value_labels[var][valor]})"
                print(f"     {valor}: {cantidad:,} ({porcentaje:.1f}%){etiqueta}")
    
    # 4. EJEMPLOS DE ANÁLISIS CRUZADOS
    print("\n🔍 EJEMPLOS DE ANÁLISIS CRUZADOS")
    print("-" * 50)
    
    # Si existe variable de sexo
    if 'SEXO' in df.columns:
        print("\nAnálisis por SEXO:")
        crosstab = pd.crosstab(df['SEXO'], df['Q_1'], normalize='index') * 100
        print("Distribución de Q_1 (Satisfacción con la vida) por sexo:")
        print(crosstab.round(1))
    
    # 5. IDENTIFICAR PATRONES EN NOMBRES DE VARIABLES
    print("\n🏷️ PATRONES EN NOMBRES DE VARIABLES")
    print("-" * 50)
    
    # Agrupar variables por prefijos
    prefijos = {}
    for var in meta.column_names:
        if '_' in var:
            prefijo = var.split('_')[0]
            if prefijo in prefijos:
                prefijos[prefijo] += 1
            else:
                prefijos[prefijo] = 1
    
    print("Grupos de variables identificados:")
    for prefijo, cantidad in sorted(prefijos.items(), key=lambda x: x[1], reverse=True)[:10]:
        print(f"  {prefijo}: {cantidad} variables")
    
    return df, meta

# Ejecutar análisis específico
df, meta = analisis_especifico_encuesta()