"""
🔧 UTILIDADES PARA TRABAJAR CON ARCHIVOS .SAV
=============================================

Script utilitario con funciones para exportar, transformar y trabajar
con los datos del archivo .sav de manera más eficiente.
"""

import pyreadstat
import pandas as pd
import json
from pathlib import Path

class AnalizadorSAV:
    """
    Clase para facilitar el trabajo con archivos .sav
    """
    
    def __init__(self, ruta_archivo):
        """Inicializa el analizador cargando el archivo .sav"""
        self.ruta_archivo = ruta_archivo
        self.df, self.meta = pyreadstat.read_sav(ruta_archivo)
        print(f"✅ Archivo cargado: {self.df.shape[0]:,} filas x {self.df.shape[1]} columnas")
    
    def exportar_excel(self, ruta_salida="datos_exportados.xlsx"):
        """
        Exporta los datos a Excel con múltiples hojas:
        - Datos: Los datos principales
        - Diccionario: Variables y sus etiquetas
        - Estadisticas: Resumen estadístico
        """
        print(f"📊 Exportando datos a {ruta_salida}...")
        
        with pd.ExcelWriter(ruta_salida, engine='openpyxl') as writer:
            # Hoja 1: Datos principales (primeras 1000 filas para evitar problemas de memoria)
            self.df.head(1000).to_excel(writer, sheet_name='Datos', index=False)
            
            # Hoja 2: Diccionario de variables
            diccionario_df = pd.DataFrame({
                'Variable': self.meta.column_names,
                'Descripcion': self.meta.column_labels,
                'Tipo': [str(self.df[col].dtype) for col in self.meta.column_names]
            })
            diccionario_df.to_excel(writer, sheet_name='Diccionario', index=False)
            
            # Hoja 3: Estadísticas descriptivas de variables numéricas
            numericas = self.df.select_dtypes(include=['int64', 'float64'])
            stats_df = numericas.describe().transpose()
            stats_df.to_excel(writer, sheet_name='Estadisticas')
            
        print(f"✅ Archivo Excel exportado: {ruta_salida}")
    
    def exportar_csv_limpio(self, variables=None, ruta_salida="datos_limpios.csv"):
        """
        Exporta un CSV limpio con variables específicas, manejando valores perdidos
        
        Args:
            variables: Lista de variables a incluir. Si None, incluye variables principales
            ruta_salida: Ruta del archivo CSV de salida
        """
        if variables is None:
            # Variables principales por defecto
            variables = ['SbjNum', 'SEXO', 'Q_1', 'Q_2', 'Q_3', 'Q_4', 'Q_5']
            variables = [v for v in variables if v in self.df.columns]
        
        print(f"📋 Exportando CSV limpio con {len(variables)} variables...")
        
        # Crear dataset limpio
        df_limpio = self.df[variables].copy()
        
        # Reemplazar códigos de "No sabe" por NaN
        for var in variables:
            if var in self.meta.variable_value_labels:
                # Buscar valores que indiquen "No sabe/No contestó"
                etiquetas = self.meta.variable_value_labels[var]
                for valor, etiqueta in etiquetas.items():
                    if any(palabra in etiqueta.lower() for palabra in ['no sabe', 'no contest', 'no leer']):
                        df_limpio[var] = df_limpio[var].replace(valor, pd.NA)
        
        # Exportar
        df_limpio.to_csv(ruta_salida, index=False, encoding='utf-8-sig')
        
        # Reporte de limpieza
        print(f"✅ CSV exportado: {ruta_salida}")
        print(f"   📊 {len(df_limpio)} filas, {len(variables)} columnas")
        print(f"   📊 Valores perdidos por variable:")
        for var in variables:
            missing = df_limpio[var].isna().sum()
            pct = (missing / len(df_limpio)) * 100
            print(f"      {var}: {missing} ({pct:.1f}%)")
    
    def generar_diccionario_completo(self, ruta_salida="diccionario_completo.json"):
        """
        Genera un diccionario JSON completo con toda la información de las variables
        """
        print("📚 Generando diccionario completo...")
        
        diccionario = {}
        
        for i, var in enumerate(self.meta.column_names):
            diccionario[var] = {
                "posicion": i + 1,
                "nombre": var,
                "etiqueta": self.meta.column_labels[i] if i < len(self.meta.column_labels) else "",
                "tipo_pandas": str(self.df[var].dtype),
                "tipo_spss": self.meta.original_variable_types.get(var, ""),
                "valores_unicos": int(self.df[var].nunique()),
                "valores_perdidos": int(self.df[var].isna().sum()),
                "porcentaje_perdidos": round((self.df[var].isna().sum() / len(self.df)) * 100, 2),
                "etiquetas_valores": self.meta.variable_value_labels.get(var, {}),
                "rango": {
                    "minimo": float(self.df[var].min()) if pd.api.types.is_numeric_dtype(self.df[var]) else None,
                    "maximo": float(self.df[var].max()) if pd.api.types.is_numeric_dtype(self.df[var]) else None
                } if not self.df[var].empty else {"minimo": None, "maximo": None}
            }
        
        # Guardar JSON
        with open(ruta_salida, 'w', encoding='utf-8') as f:
            json.dump(diccionario, f, ensure_ascii=False, indent=2)
        
        print(f"✅ Diccionario completo guardado: {ruta_salida}")
        print(f"   📊 {len(diccionario)} variables documentadas")
    
    def buscar_variables(self, termino_busqueda):
        """
        Busca variables por término en nombre o etiqueta
        
        Args:
            termino_busqueda: Término a buscar (no sensible a mayúsculas)
        
        Returns:
            Lista de variables que contienen el término
        """
        termino = termino_busqueda.lower()
        resultados = []
        
        for i, var in enumerate(self.meta.column_names):
            nombre_match = termino in var.lower()
            etiqueta_match = False
            
            if i < len(self.meta.column_labels):
                etiqueta_match = termino in self.meta.column_labels[i].lower()
            
            if nombre_match or etiqueta_match:
                resultados.append({
                    'variable': var,
                    'etiqueta': self.meta.column_labels[i] if i < len(self.meta.column_labels) else "",
                    'tipo_match': 'nombre' if nombre_match else 'etiqueta'
                })
        
        return resultados
    
    def generar_reporte_calidad(self):
        """
        Genera un reporte de calidad de los datos
        """
        print("\n" + "="*60)
        print("📋 REPORTE DE CALIDAD DE DATOS")
        print("="*60)
        
        # 1. Información general
        print(f"\n📊 INFORMACIÓN GENERAL")
        print(f"   Registros: {len(self.df):,}")
        print(f"   Variables: {len(self.df.columns):,}")
        print(f"   Celdas totales: {len(self.df) * len(self.df.columns):,}")
        
        # 2. Tipos de datos
        print(f"\n📋 TIPOS DE DATOS")
        tipos = self.df.dtypes.value_counts()
        for tipo, cantidad in tipos.items():
            print(f"   {tipo}: {cantidad} variables")
        
        # 3. Completitud de datos
        print(f"\n✅ COMPLETITUD DE DATOS")
        missing_total = self.df.isna().sum().sum()
        celdas_totales = len(self.df) * len(self.df.columns)
        completitud = ((celdas_totales - missing_total) / celdas_totales) * 100
        
        print(f"   Completitud general: {completitud:.1f}%")
        print(f"   Valores perdidos totales: {missing_total:,}")
        
        # Variables más problemáticas
        vars_problematicas = self.df.isna().sum().sort_values(ascending=False).head(5)
        print(f"\n❗ TOP 5 VARIABLES CON MÁS VALORES PERDIDOS:")
        for var, cantidad in vars_problematicas.items():
            pct = (cantidad / len(self.df)) * 100
            print(f"   {var}: {cantidad:,} ({pct:.1f}%)")
        
        # Variables con etiquetas
        print(f"\n🏷️  VARIABLES CON ETIQUETAS")
        print(f"   Variables con etiquetas de valores: {len(self.meta.variable_value_labels)}")
        print(f"   Variables con etiquetas descriptivas: {len([l for l in self.meta.column_labels if l])}")
        
        return {
            'completitud_general': completitud,
            'valores_perdidos_total': missing_total,
            'variables_problematicas': dict(vars_problematicas)
        }

def ejemplo_uso():
    """
    Ejemplo de cómo usar la clase AnalizadorSAV
    """
    print("🚀 EJEMPLO DE USO DEL ANALIZADOR SAV")
    print("="*50)
    
    # Crear instancia del analizador
    analizador = AnalizadorSAV("datos.sav")
    
    # Generar reporte de calidad
    reporte = analizador.generar_reporte_calidad()
    
    # Buscar variables relacionadas con satisfacción
    print(f"\n🔍 BÚSQUEDA: Variables con 'satisf'")
    resultados = analizador.buscar_variables("satisf")
    for r in resultados[:5]:
        print(f"   {r['variable']}: {r['etiqueta'][:60]}...")
    
    # Exportar diccionario completo
    analizador.generar_diccionario_completo("diccionario_detallado.json")
    
    # Exportar CSV limpio con variables de bienestar
    variables_bienestar = ['SbjNum', 'SEXO', 'Q_1', 'Q_2', 'Q_3', 'Q_4', 'Q_5', 'Q_6']
    analizador.exportar_csv_limpio(variables_bienestar, "datos_bienestar.csv")
    
    # Exportar Excel
    analizador.exportar_excel("analisis_completo.xlsx")
    
    print(f"\n✅ Análisis completado. Archivos generados:")
    print(f"   📄 diccionario_detallado.json")
    print(f"   📊 datos_bienestar.csv") 
    print(f"   📈 analisis_completo.xlsx")

if __name__ == "__main__":
    ejemplo_uso()