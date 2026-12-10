# Guion de exposición — DW Farmacia (10 min, 8 diapositivas)

Presentación: `docs/Presentacion_DW_Farmacia_10min.pptx`. El mismo texto está en las notas del orador.

## 1. Portada — [0:00–0:45 · 45 s]

Buenos días. Presento mi proyecto final de Data Warehousing: DW Farmacia.
Es un data warehouse de recetas y gasto en medicamentos de Medicare Parte D, de 2021 a 2024.
Es un proyecto individual y seguí la metodología Kimball de punta a punta: preguntas de negocio, modelo dimensional, base en Oracle, ETL con Talend e informes en Power BI.

## 2. Problema y fuente — [0:45–2:00 · 1 min 15 s]

Medicare Parte D es el seguro público de medicamentos de Estados Unidos para mayores de 65 años.
Usé datos abiertos de CMS, en data.cms.gov: cuatro datasets de 2021 a 2024, unos 18 GB en bruto. Solo Provider and Drug 2024 tiene más de 28 millones de filas.
Agregué dos referencias propias: estado a región del Census, y especialidad a categoría.
No hay datos de pacientes, y CMS suprime valores menores a 11; en el DW quedan como NULL.
Con esto respondo ocho preguntas de negocio: qué medicamentos cuestan más, qué especialidades recetan más, dónde se concentra el gasto, opioides por zona, copagos, gasto por unidad y perfil de pacientes.

## 3. Modelo copo de nieve — [2:00–3:30 · 1 min 30 s]

Las preguntas salen de una matriz bus con cuatro procesos de negocio: prescripción, perfil del prescriptor, prescripción por estado y gasto en medicamentos.
Cada proceso es una tabla de hechos, y comparten dimensiones conformadas como tiempo y medicamento, para poder cruzar procesos.
El modelo estrella lo normalicé a copo de nieve, y ese es el modelo físico: 4 tablas de hechos y 12 dimensiones.
Tiene jerarquías como región, estado, ciudad y zona; y prescriptor, especialidad y categoría.

## 4. Arquitectura — [3:30–4:45 · 1 min 15 s]

La arquitectura es lineal. Los CSV de CMS entran con Talend Open Studio a un esquema de staging en Oracle XE 11.2, DWF_STG.
De ahí se cargan dimensiones y hechos al esquema DWF_DW. Las claves son sustitutas, con secuencias y triggers, y cada dimensión tiene el miembro -1, Desconocido.
Power BI no lee las tablas directo: lee vistas V_* en el esquema DWF_BI, de solo lectura, por el DSN ODBC DWF_XE y en modo Import.
La prueba verificar_ddl.sql da RESULTADO OK y el DW pesa 1,9 GB.

## 5. ETL en Talend — [4:45–6:15 · 1 min 30 s]

El ETL son 16 jobs de Talend en tres etapas: staging, dimensiones y hechos.
Los jobs J01 a J05 cargan los CSV a staging. J10 a J14 cargan las dimensiones: geografía, especialidad, medicamento, prescriptor y fabricante. J20 a J23 cargan los cuatro hechos, resolviendo las claves sustitutas contra las dimensiones.
J00_MAESTRO encadena todo: reinicio, staging, dimensiones y hechos. Corre en unos 10 a 11 minutos y termina con código de salida 0.
La validación, verificar_etl.sql, da 8 de 8 OK, con 19 claves foráneas validadas, y los conteos coinciden con los CSV fuente.

## 6. Resultados de la carga — [6:15–7:15 · 1 min]

Este es el resultado de la carga. FACT_PRESCRIPCION tiene más de 20 millones de filas; perfil, 1,17 millones; prescripción por estado, 443 mil; y gasto, casi 38 mil.
En estado rechacé 5.909 filas, porque los códigos 9A a 9E no son estados.
Esta página de Power BI, Control de carga, muestra los mismos conteos que Oracle. Así queda validada la cadena completa, del CSV al informe.

## 7. Power BI: medicamentos — [7:15–8:30 · 1 min 15 s]

El informe de Power BI tiene 7 páginas y 29 medidas; cada pregunta de negocio tiene su página. Muestro la de medicamentos como ejemplo.
En total hay 6.370 millones de recetas y un costo cercano a un billón de dólares: 159,86 dólares por receta.
Los genéricos son el 74,3 % de las recetas. Los medicamentos de mayor costo son Apixaban, Semaglutide y Empagliflozin.
Las demás páginas siguen el mismo patrón: indicadores arriba y gráficos que se filtran entre sí.

## 8. Conclusiones y limitaciones — [8:30–10:00 · 1 min 30 s]

Cierro con cuatro hallazgos.
Uno: el gasto está concentrado. Los 5 primeros medicamentos suman el 17,6 % del costo y los 4 primeros estados el 32,2 %.
Dos: los genéricos son el 74,3 % de las recetas pero solo el 11,8 % del costo.
Tres: los opioides son algo más altos fuera de las ciudades: 5,28 % en pueblos pequeños, 5,03 % en zonas rurales y 4,53 % en metropolitanas.
Cuatro: el gasto por unidad subió de 1,88 dólares en 2021 a 2,21 en 2023, y se estabilizó en 2024.
Las limitaciones principales: grano anual, hechos de prescriptor solo en la región West, valores suprimidos por CMS y los límites de Oracle XE.
Gracias. Quedo atento a sus preguntas.
