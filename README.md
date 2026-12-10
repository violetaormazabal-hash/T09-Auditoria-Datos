# Test 09 · Auditoría y limpieza de datos
Violeta Ormazábal Leiva · Herramientas Computacionales · USACH

## 1. Preparar los archivos en Windows
1. Guarda el ZIP en Descargas. Haz clic derecho, selecciona **Extraer todo**, elige una carpeta como Documentos/T09 y pulsa **Extraer**.
2. Entra en la carpeta que contiene inicio_auditoria.py y datos_calidad_test09.csv. El CSV conserva exactamente los bytes del original del curso. Evita guardarlo desde Excel, que podría cambiar los separadores o decimales.
3. Haz clic en la barra de direcciones del Explorador de archivos, escribe `cmd` y presiona Enter. Se abrirá una ventana de comandos en esa carpeta. Escribe `dir` y presiona Enter. Debes ver el script y el CSV.
4. Escribe `py --version`. Para reproducir con un entorno similar, usa Python 3.11 o 3.12. Si Windows no reconoce el comando, instala Python 3.12 para Windows desde https://www.python.org/downloads/ con el lanzador de Python habilitado y vuelve a abrir la ventana de comandos.
5. Ejecuta estas tres instrucciones, una por vez, presionando Enter al terminar cada línea. La primera crea un entorno aislado. La segunda instala la versión de pandas usada para comprobar la entrega. La tercera ejecuta el análisis.

~~~bat
py -m venv .venv
.venv\Scripts\python.exe -m pip install pandas==2.2.3
.venv\Scripts\python.exe inicio_auditoria.py
~~~

El programa vuelve a generar datos_limpios.csv, reporte_calidad.json y particiones.json junto al archivo original. Si aparece un error de permisos, cierra los CSV abiertos en Excel y vuelve a ejecutar la tercera línea. Conserva el ZIP de entrega separado de esta carpeta de trabajo.

## 2. Leer y comprobar la auditoría
1. Abre reporte_calidad.json con clic derecho > Abrir con > Bloc de notas. Un JSON organiza la información mediante nombres y valores. Busca “antes” y “despues”. Deben aparecer 71 y 67 filas, respectivamente, y 14 vigas en ambos estados.
2. Busca “rechazadas”. Con el encabezado como línea 1, la línea 7 carece de E_Pa y la 18 de P_N. En la 26, b_m vale -0.25 m. La 72 repite la 9 en todas sus columnas. Al mirar el archivo en un editor de texto, cada línea es una fila y cada coma separa dos campos. Dos comas seguidas indican un campo vacío.
3. Busca “conversiones_m_a_mm”. Hay siete registros. Compara el primero (V012/C01) con el CSV de entrada y el limpio. Multiplica la magnitud en m por 1000 para obtener 0.134946 mm, aproximadamente. Para V012/C02 el valor original ya estaba en mm y se mantiene en 0.197334.
4. Abre datos_limpios.csv como texto. La cabecera termina con delta_mm. L_m, b_m y h_m están en m; E_Pa en Pa; P_N en N; nu es adimensional. El campo origen se conserva. La clave de cada caso es el par beam_id y case_id.
5. Abre particiones.json. Cada lista contiene vigas completas. train tiene 10 vigas y 48 filas, validation tiene 2 y 10, y test tiene 2 y 9. Busca “intersecciones”: los tres valores deben ser []. Esto indica que ninguna viga aparece en dos conjuntos. La suma 48 + 10 + 9 = 67 comprueba el total. Las 10 vigas de entrenamiento reúnen 48 casos porque dos casos se excluyeron allí. Un modelo y un escalador quedan fuera del objetivo de esta auditoría.
6. En el script, auditar() lee el CSV, construye una marca por defecto, combina las marcas para excluir cada fila solo una vez y convierte la deflexión según su etiqueta. dividir_por_viga() trabaja con identificadores únicos, baraja con semilla 9 y verifica cobertura e intersecciones. Las llamadas finales escriben las salidas. Al repetir el comando con la misma entrada se reconstruyen los tres archivos.

## 3. Compilar el informe en Overleaf
1. Inicia sesión en https://www.overleaf.com y ve a la lista de proyectos.
2. Pulsa **New Project** (Nuevo proyecto), **Upload Project** (Subir proyecto) y selecciona el ZIP de la entrega completo. Overleaf lo descomprime.
3. En el panel izquierdo abre main.tex. Allí se encuentran autora, título, márgenes y llamadas a las otras fuentes. En main_sections.tex está el texto y las tablas; en bibfile.bib están las referencias.
4. Selecciona **Recompile** (Recompilar). Si te pide el documento principal, elige main.tex; usa pdfLaTeX. Overleaf gestiona BibTeX al compilar. Si hay citas pendientes, usa la opción de recompilar desde cero. Revisa que el visor muestre dos páginas, ambas citas y las referencias al final.
5. Para guardar una copia, pulsa el icono de descarga del visor PDF. El PDF provisto con la entrega ya está compilado con estas fuentes. Si modificas algo, recompila e incluye el nuevo PDF y las fuentes actualizadas en la misma revisión.

## 4. Entregar en Moodle
1. Revisa el plazo en la actividad. El criterio de puntualidad vale 6 de 18 puntos de la rúbrica de evidencia y usa la hora registrada por Moodle.
2. En Actividad 2 adjunta T09_OrmazabalVioleta.pdf y T09_OrmazabalVioleta.zip como dos archivos separados. El ZIP abre directamente en los archivos del proyecto. No agregues tu entorno .venv.
3. Si el campo URL/commit está habilitado, usa la revisión publicada que contiene el mismo PDF, fuentes, datos y código. El comentario interno del ZIP de entrega contiene el hash del commit local del que se exportó.
4. Guarda, confirma el envío si Moodle lo solicita y verifica el estado final y los dos nombres.
5. Completa por separado el cuestionario individual de la Actividad 1 (8 puntos). La evidencia de la Actividad 2 aporta hasta 2 puntos, según E = 2R/18.

## Archivos
- datos_calidad_test09.csv: entrada original.
- inicio_auditoria.py: script de auditoría y partición.
- datos_limpios.csv: registros conservados con deflexión en milímetros.
- reporte_calidad.json: hash del original, reglas, conteos y líneas afectadas.
- particiones.json: listas de vigas, conteos y controles de separación.
- main.tex, main_sections.tex, bibfile.bib: fuentes del informe adaptadas de la plantilla del curso; artículo en carta, 10 pt y márgenes originales. Se usa natbib con BibTeX para las referencias autor-año.
- T09_OrmazabalVioleta.pdf: copia del mismo PDF que se adjunta por separado.
