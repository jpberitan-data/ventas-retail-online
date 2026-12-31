# Modelo de datos y medidas DAX

## Tablas

| Tabla | Tipo | Origen | Filas | Para qué sirve |
| --- | --- | --- | --- | --- |
| Calendario | Dimensión (marcada como tabla de fechas) | DAX: `CALENDAR(1/12/2009, 31/12/2011)` | 761 días | Eje de tiempo y comparación interanual. Columnas: Date, InicioMes, Año, MesNum, Mes (ordenado por MesNum), Trimestre, AñoMesNum. |
| Pedidos | Hechos | `pedidos.csv` | 46.921 | Una fila por factura: fecha, cliente, país, tipo (Venta o Devolución), líneas, unidades, importe y trimestres desde el alta del cliente. |
| VentasProductoMes | Hechos | `ventas_producto_mes.csv` | 76.761 | Ventas y devoluciones por producto y mes: unidades, importe, líneas y pedidos. |
| Clientes | Dimensión | `dim_cliente.csv` | 5.876 | Un cliente por fila, más una fila "Sin ID" para las ventas sin cliente. Primera y última compra, cohorte trimestral, pedidos, ventas, recencia, puntajes R, F y M (1 a 5), segmento RFM y marca Top20. |
| Productos | Dimensión | `dim_producto.csv` | 4.738 | Nombre, descripción original, clase ABC, ranking y ventas brutas y netas de cada producto. |
| Paises | Dimensión | `dim_pais.csv` | 43 | Nombre en español y mercado (Reino Unido o Internacional). |
| Medidas | Tabla de medidas | DAX `ROW("x", 0)` (columna oculta) | 1 | Guarda las 62 medidas, ordenadas en carpetas. |

## Relaciones (todas muchos a uno, filtro en una dirección)

- Pedidos[Fecha] → Calendario[Date]
- Pedidos[CodCliente] → Clientes[CodCliente]
- Pedidos[Pais] → Paises[Pais]
- VentasProductoMes[Mes] → Calendario[Date]
- VentasProductoMes[CodProducto] → Productos[CodProducto]

Son dos estrellas que comparten Calendario. Pedidos responde a cliente y país; VentasProductoMes responde a producto. Por eso las medidas de producto no se cruzan con clientes ni países (el detalle factura por producto no se cargó para que el archivo sea liviano).

## Parámetro de Power Query

`CarpetaDatos` = `C:\TableroVentasRetail\datos\`. Las cinco consultas leen los CSV desde esa carpeta (UTF-8, separador coma, cultura en-US para el punto decimal y las fechas ISO). Si pones los datos en otro lado, cambias solo este parámetro (Inicio > Transformar datos > Editar parámetros). Tiene que terminar en `\`.

## Lógica de las medidas

- **Ventas brutas** suma solo las facturas de venta. **Devoluciones** suma las facturas que empiezan con C (en positivo). **Ventas netas** es la resta. Todo en libras esterlinas, como el dataset.
- **Ticket promedio** = ventas brutas / pedidos de venta.
- **Clientes activos** cuenta clientes identificados con al menos una compra en el período. **Nuevos** son los que tienen la primera compra dentro del período; **recurrentes**, los que ya habían comprado antes. Como el dataset empieza en diciembre de 2009, en 2010 muchos "nuevos" pueden ser clientes viejos que no compraron ese diciembre: el dato de recurrencia es más confiable para 2011.
- **RFM**: recencia (días desde la última compra hasta el 10/12/2011), frecuencia (pedidos) y monto (ventas brutas), cada uno en quintiles del 1 al 5 sobre los 5.852 clientes que compraron. Los segmentos usan R y F: Campeones (R≥4 y F≥4), Leales (R≥3 y F≥3), Nuevos (R≥4), Necesitan atención (R=3), En riesgo (F≥3) y Perdidos (el resto). Estas columnas son fijas: miran los dos años completos y no cambian con el filtro de fecha.
- **Retención cohorte %**: en la matriz, filas Clientes[Cohorte] (trimestre de la primera compra) y columnas Pedidos[TrimDesdeAlta]. Cada celda es la parte de la cohorte que compró N trimestres después de su alta.
- **Productos**: el ranking, las clases ABC y el Pareto usan **ventas netas**. En el dataset hay dos pedidos gigantes devueltos enteros (80.995 unidades de Paper Craft Little Birdie en diciembre 2011 y 74.215 frascos Medium Ceramic Top Storage Jar en enero 2011). Con ventas brutas aparecerían entre los productos más vendidos sin haberse vendido de verdad.
- **Var ene-nov 2011 vs 2010 %** compara enero a noviembre, porque diciembre 2011 termina el día 9 y diciembre 2009 está completo.

## Valores para comprobar después de actualizar

| Medida | Valor esperado |
| --- | --- |
| Ventas brutas (sin filtros) | £ 19.643.861,62 |
| Devoluciones | £ 716.425,97 |
| Ventas netas | £ 18.927.435,65 |
| Tasa de devolución % | 3,6% |
| Pedidos | 39.516 |
| Ticket promedio | £ 497,11 |
| Unidades vendidas | 11.188.044 |
| Clientes activos (sin filtros) | 5.852 |
| Var ene-nov 2011 vs 2010 % | 3,0% |
| Ventas ene-nov 2010 / 2011 | £ 8.598.741,14 / £ 8.857.090,04 |
| Ticket promedio ene-nov 2010 / 2011 | £ 475,67 / £ 508,82 |
| Pedidos ene-nov 2010 / 2011 | 18.077 / 17.407 |
| % ventas Reino Unido | 85,5% |
| % ventas sin cliente identificado | 13,1% |
| Clientes activos 2011 · nuevos · recurrentes | 4.214 · 1.537 · 2.677 (64% recurrentes) |
| Pedidos por cliente | 6,3 |
| % ventas top 20% clientes | 77% |
| % clientes con una sola compra | 28% |
| Recencia mediana (días) | 96 |
| Campeones: % de clientes / % de ventas | 25% / 69% |
| Perdidos: % de clientes / % de ventas | 26% / 4% |
| Productos con venta | 4.724 |
| Clase A: % de productos / % de ventas netas | 22% / 80% |
| Top producto por ventas netas | Regency Cakestand 3 Tier, £ 314.045 |
| Retención cohorte 2010-T1, 1 trimestre después | 51% |
| Retención cohorte 2009-T4, 4 trimestres después | 70% |

Todos los valores salen de `docs/valores-de-control.json`, que genera `scripts/clean.py`. Si alguno no coincide, el problema está en la carga de los CSV (tipo de dato o separador decimal), no en el DAX.

## Todas las medidas

### Carpeta: Ventas

**Ventas brutas** · formato `£#,0`

Importe de las facturas de venta (cantidad × precio, libras esterlinas). Sin envíos, comisiones ni ajustes.

```dax
Ventas brutas = CALCULATE ( SUM ( Pedidos[Importe] ), Pedidos[Tipo] = "Venta" )
```

**Devoluciones** · formato `£#,0`

Importe de las facturas de devolución (las que empiezan con C), en positivo.

```dax
Devoluciones = - CALCULATE ( SUM ( Pedidos[Importe] ), Pedidos[Tipo] = "Devolución" )
```

**Ventas netas** · formato `£#,0`

```dax
Ventas netas = [Ventas brutas] - [Devoluciones]
```

**Tasa de devolución %** · formato `0.0%`

Devoluciones sobre ventas brutas del mismo período.

```dax
Tasa de devolución % = DIVIDE ( [Devoluciones], [Ventas brutas] )
```

**Pedidos** · formato `#,0`

Cantidad de facturas de venta.

```dax
Pedidos = CALCULATE ( COUNTROWS ( Pedidos ), Pedidos[Tipo] = "Venta" )
```

**Ticket promedio** · formato `£#,0.00`

Ventas brutas por pedido.

```dax
Ticket promedio = DIVIDE ( [Ventas brutas], [Pedidos] )
```

**Unidades vendidas** · formato `#,0`

```dax
Unidades vendidas = CALCULATE ( SUM ( Pedidos[Unidades] ), Pedidos[Tipo] = "Venta" )
```

**Ventas año anterior** · formato `£#,0`

```dax
Ventas año anterior = CALCULATE ( [Ventas brutas], SAMEPERIODLASTYEAR ( Calendario[Date] ) )
```

**Var interanual %** · formato `0.0%`

Contra el mismo período del año anterior. Diciembre 2011 está incompleto (termina el 9).

```dax
Var interanual % = VAR Ant = [Ventas año anterior]
RETURN
    IF ( NOT ISBLANK ( Ant ), DIVIDE ( [Ventas brutas] - Ant, Ant ) )
```

**Var ene-nov 2011 vs 2010 %** · formato `0.0%`

Comparación de años completos comparables: enero a noviembre.

```dax
Var ene-nov 2011 vs 2010 % = VAR V2011 = CALCULATE ( [Ventas brutas], REMOVEFILTERS ( Calendario ), Calendario[Año] = 2011, Calendario[MesNum] <= 11 )
VAR V2010 = CALCULATE ( [Ventas brutas], REMOVEFILTERS ( Calendario ), Calendario[Año] = 2010, Calendario[MesNum] <= 11 )
RETURN
    DIVIDE ( V2011 - V2010, V2010 )
```

**Ventas internacionales** · formato `£#,0`

```dax
Ventas internacionales = CALCULATE ( [Ventas brutas], Paises[Mercado] = "Internacional" )
```

**% ventas Reino Unido** · formato `0.0%`

```dax
% ventas Reino Unido = DIVIDE ( CALCULATE ( [Ventas brutas], Paises[Mercado] = "Reino Unido" ), CALCULATE ( [Ventas brutas], REMOVEFILTERS ( Paises ) ) )
```

### Carpeta: Clientes

**Clientes activos** · formato `#,0`

Clientes identificados con al menos una compra en el período.

```dax
Clientes activos = CALCULATE (
    DISTINCTCOUNT ( Pedidos[CodCliente] ),
    Pedidos[Tipo] = "Venta",
    Clientes[Identificado] = TRUE ()
)
```

**Clientes nuevos** · formato `#,0`

Clientes cuya primera compra cae en el período. En diciembre 2009 todos figuran como nuevos porque el dataset empieza ahí.

```dax
Clientes nuevos = VAR Ini = MIN ( Calendario[Date] )
VAR Fin = MAX ( Calendario[Date] )
RETURN
    CALCULATE ( [Clientes activos], Clientes[PrimeraCompra] >= Ini, Clientes[PrimeraCompra] <= Fin )
```

**Clientes recurrentes** · formato `#,0`

Clientes que compran en el período y ya habían comprado antes.

```dax
Clientes recurrentes = VAR Ini = MIN ( Calendario[Date] )
RETURN
    CALCULATE ( [Clientes activos], Clientes[PrimeraCompra] < Ini )
```

**% clientes recurrentes** · formato `0%`

```dax
% clientes recurrentes = DIVIDE ( [Clientes recurrentes], [Clientes activos] )
```

**Pedidos por cliente** · formato `0.0`

```dax
Pedidos por cliente = DIVIDE ( CALCULATE ( [Pedidos], Clientes[Identificado] = TRUE () ), [Clientes activos] )
```

**% ventas sin cliente identificado** · formato `0.0%`

```dax
% ventas sin cliente identificado = DIVIDE ( CALCULATE ( [Ventas brutas], Clientes[Identificado] = FALSE () ), [Ventas brutas] )
```

**Clientes RFM** · formato `#,0`

Clientes con al menos una compra en los dos años (base de la segmentación RFM).

```dax
Clientes RFM = CALCULATE ( COUNTROWS ( Clientes ), NOT ISBLANK ( Clientes[R] ) )
```

**% de clientes** · formato `0%`

```dax
% de clientes = DIVIDE ( [Clientes RFM], CALCULATE ( [Clientes RFM], REMOVEFILTERS ( Clientes[Segmento], Clientes[SegmentoOrden] ) ) )
```

**Ventas 2 años** · formato `£#,0`

Ventas brutas históricas de los clientes en contexto (todo el período, no responde a filtros de fecha).

```dax
Ventas 2 años = CALCULATE ( SUM ( Clientes[VentasBrutas] ), NOT ISBLANK ( Clientes[R] ) )
```

**% de ventas** · formato `0%`

```dax
% de ventas = DIVIDE ( [Ventas 2 años], CALCULATE ( [Ventas 2 años], REMOVEFILTERS ( Clientes[Segmento], Clientes[SegmentoOrden] ) ) )
```

**% ventas top 20% clientes** · formato `0%`

```dax
% ventas top 20% clientes = DIVIDE ( CALCULATE ( [Ventas 2 años], Clientes[Top20] = TRUE () ), CALCULATE ( [Ventas 2 años], REMOVEFILTERS ( Clientes ) ) )
```

**% clientes con una sola compra** · formato `0%`

```dax
% clientes con una sola compra = DIVIDE ( CALCULATE ( [Clientes RFM], Clientes[Pedidos] = 1 ), [Clientes RFM] )
```

**Recencia mediana (días)** · formato `#,0`

```dax
Recencia mediana (días) = CALCULATE ( MEDIAN ( Clientes[RecenciaDias] ), NOT ISBLANK ( Clientes[R] ) )
```

**Tamaño de cohorte** · formato `#,0`

Clientes cuya primera compra cae en el trimestre de la cohorte.

```dax
Tamaño de cohorte = CALCULATE ( COUNTROWS ( Clientes ), Clientes[Cohorte] <> "" )
```

**Retención cohorte %** · formato `0%`

En la matriz: filas Clientes[Cohorte], columnas Pedidos[TrimDesdeAlta]. Parte de la cohorte que vuelve a comprar N trimestres después del alta.

```dax
Retención cohorte % = DIVIDE ( [Clientes activos], [Tamaño de cohorte] )
```

### Carpeta: Productos

**Ventas producto** · formato `£#,0`

```dax
Ventas producto = CALCULATE ( SUM ( VentasProductoMes[Importe] ), VentasProductoMes[Tipo] = "Venta" )
```

**Devoluciones producto** · formato `£#,0`

```dax
Devoluciones producto = - CALCULATE ( SUM ( VentasProductoMes[Importe] ), VentasProductoMes[Tipo] = "Devolución" )
```

**Tasa de devolución producto %** · formato `0.0%`

```dax
Tasa de devolución producto % = DIVIDE ( [Devoluciones producto], [Ventas producto] )
```

**Ventas netas producto** · formato `£#,0`

Ventas menos devoluciones. Es la base del ranking y de las clases ABC: un pedido grande devuelto entero no cuenta como venta.

```dax
Ventas netas producto = [Ventas producto] - [Devoluciones producto]
```

**Unidades producto** · formato `#,0`

```dax
Unidades producto = CALCULATE ( SUM ( VentasProductoMes[Unidades] ), VentasProductoMes[Tipo] = "Venta" )
```

**Productos con venta** · formato `#,0`

```dax
Productos con venta = CALCULATE ( DISTINCTCOUNT ( VentasProductoMes[CodProducto] ), VentasProductoMes[Tipo] = "Venta" )
```

**% de ventas producto** · formato `0%`

```dax
% de ventas producto = DIVIDE ( [Ventas netas producto], CALCULATE ( [Ventas netas producto], REMOVEFILTERS ( Productos ) ) )
```

**% de productos** · formato `0%`

```dax
% de productos = DIVIDE ( [Productos con venta], CALCULATE ( [Productos con venta], REMOVEFILTERS ( Productos ) ) )
```

**Pareto % acumulado** · formato `0.0%`

Parte acumulada de las ventas netas hasta este producto, ordenando de mayor a menor.

```dax
Pareto % acumulado = VAR V = [Ventas netas producto]
VAR T =
    FILTER ( ADDCOLUMNS ( ALLSELECTED ( Productos[Producto] ), "@v", [Ventas netas producto] ), [@v] > 0 )
VAR Tot = SUMX ( T, [@v] )
RETURN
    IF ( NOT ISBLANK ( V ), DIVIDE ( SUMX ( FILTER ( T, [@v] >= V ), [@v] ), Tot ) )
```

### Carpeta: Textos

**Período (texto)**

```dax
Período (texto) = VAR Ini = CALCULATE ( MIN ( Pedidos[Fecha] ), REMOVEFILTERS () )
VAR Fin = CALCULATE ( MAX ( Pedidos[Fecha] ), REMOVEFILTERS () )
RETURN
    "UCI Online Retail II · " & FORMAT ( Ini, "dd/mm/yyyy" ) & " al " & FORMAT ( Fin, "dd/mm/yyyy" )
```

## Medidas de la historia (serie «Kilos y pesos»)

Se sumaron para las páginas con título-conclusión.

Dos tablas calculadas para las categorías:

```dax
Efectos = DATATABLE ( "Efecto", STRING, "Orden", INTEGER, { { "Ene-nov 2010", 1 }, { "Pedidos", 2 }, { "Ticket", 3 } } )
Tramos = DATATABLE ( "Tramo", STRING, "Orden", INTEGER, { { "Dic 2010, mes completo", 1 }, { "Dic 2010, días 1 al 9", 2 }, { "Dic 2011, días 1 al 9", 3 } } )
```

Ordená `Efecto` y `Tramo` por `Orden`.

**Ventas ene-nov 2010**

```dax
Ventas ene-nov 2010 =
CALCULATE ( [Ventas brutas], REMOVEFILTERS ( Calendario ), DATESBETWEEN ( Calendario[Date], DATE ( 2010, 1, 1 ), DATE ( 2010, 11, 30 ) ) )
```

**Ventas ene-nov 2011**

```dax
Ventas ene-nov 2011 =
CALCULATE ( [Ventas brutas], REMOVEFILTERS ( Calendario ), DATESBETWEEN ( Calendario[Date], DATE ( 2011, 1, 1 ), DATE ( 2011, 11, 30 ) ) )
```

**Pedidos ene-nov 2010**

```dax
Pedidos ene-nov 2010 =
CALCULATE ( [Pedidos], REMOVEFILTERS ( Calendario ), DATESBETWEEN ( Calendario[Date], DATE ( 2010, 1, 1 ), DATE ( 2010, 11, 30 ) ) )
```

**Pedidos ene-nov 2011**

```dax
Pedidos ene-nov 2011 =
CALCULATE ( [Pedidos], REMOVEFILTERS ( Calendario ), DATESBETWEEN ( Calendario[Date], DATE ( 2011, 1, 1 ), DATE ( 2011, 11, 30 ) ) )
```

**Efecto pedidos**

```dax
Efecto pedidos =
( [Pedidos ene-nov 2011] - [Pedidos ene-nov 2010] ) * DIVIDE ( [Ventas ene-nov 2010], [Pedidos ene-nov 2010] )
```

**Efecto ticket**

```dax
Efecto ticket =
[Pedidos ene-nov 2011] * ( DIVIDE ( [Ventas ene-nov 2011], [Pedidos ene-nov 2011] ) - DIVIDE ( [Ventas ene-nov 2010], [Pedidos ene-nov 2010] ) )
```

**Control puente**

```dax
Control puente =
ROUND ( [Ventas ene-nov 2011] - [Ventas ene-nov 2010] - [Efecto pedidos] - [Efecto ticket], 2 )
```

**Puente ventas**

```dax
Puente ventas =
SWITCH (
    SELECTEDVALUE ( Efectos[Efecto] ),
    "Ene-nov 2010", [Ventas ene-nov 2010],
    "Pedidos", [Efecto pedidos],
    "Ticket", [Efecto ticket]
)
```

**Ventas tramo diciembre**

```dax
Ventas tramo diciembre =
SWITCH (
    SELECTEDVALUE ( Tramos[Tramo] ),
    "Dic 2010, mes completo", CALCULATE ( [Ventas brutas], REMOVEFILTERS ( Calendario ), DATESBETWEEN ( Calendario[Date], DATE ( 2010, 12, 1 ), DATE ( 2010, 12, 31 ) ) ),
    "Dic 2011, días 1 al 9", CALCULATE ( [Ventas brutas], REMOVEFILTERS ( Calendario ), DATESBETWEEN ( Calendario[Date], DATE ( 2011, 12, 1 ), DATE ( 2011, 12, 9 ) ) ),
    "Dic 2010, días 1 al 9", CALCULATE ( [Ventas brutas], REMOVEFILTERS ( Calendario ), DATESBETWEEN ( Calendario[Date], DATE ( 2010, 12, 1 ), DATE ( 2010, 12, 9 ) ) )
)
```

**Var dic contra mes completo %**

```dax
Var dic contra mes completo % =
DIVIDE ( CALCULATE ( [Ventas brutas], REMOVEFILTERS ( Calendario ), DATESBETWEEN ( Calendario[Date], DATE ( 2011, 12, 1 ), DATE ( 2011, 12, 9 ) ) ), CALCULATE ( [Ventas brutas], REMOVEFILTERS ( Calendario ), DATESBETWEEN ( Calendario[Date], DATE ( 2010, 12, 1 ), DATE ( 2010, 12, 31 ) ) ) ) - 1
```

**Var dic contra mismo tramo %**

```dax
Var dic contra mismo tramo % =
DIVIDE ( CALCULATE ( [Ventas brutas], REMOVEFILTERS ( Calendario ), DATESBETWEEN ( Calendario[Date], DATE ( 2011, 12, 1 ), DATE ( 2011, 12, 9 ) ) ), CALCULATE ( [Ventas brutas], REMOVEFILTERS ( Calendario ), DATESBETWEEN ( Calendario[Date], DATE ( 2010, 12, 1 ), DATE ( 2010, 12, 9 ) ) ) ) - 1
```

### Variaciones que van debajo de las tarjetas

**Var ene-nov ventas netas %**

```dax
Var ene-nov ventas netas % =
VAR A = CALCULATE ( [Ventas netas], REMOVEFILTERS ( Calendario ), Calendario[Año] = 2011, Calendario[MesNum] <= 11 )
VAR B = CALCULATE ( [Ventas netas], REMOVEFILTERS ( Calendario ), Calendario[Año] = 2010, Calendario[MesNum] <= 11 )
RETURN
    DIVIDE ( A - B, B )
```

**Delta ventas netas (texto)**

```dax
Delta ventas netas (texto) =
FORMAT ( [Var ene-nov ventas netas %], "+0.0%;-0.0%;0.0%" ) & " ene-nov 2011 vs 2010"
```

**Delta ventas netas (color)**

```dax
Delta ventas netas (color) =
IF ( [Var ene-nov ventas netas %] < 0, "#A63A2B", "#1B6B45" )
```

**Var ene-nov pedidos %**

```dax
Var ene-nov pedidos % =
VAR A = CALCULATE ( [Pedidos], REMOVEFILTERS ( Calendario ), Calendario[Año] = 2011, Calendario[MesNum] <= 11 )
VAR B = CALCULATE ( [Pedidos], REMOVEFILTERS ( Calendario ), Calendario[Año] = 2010, Calendario[MesNum] <= 11 )
RETURN
    DIVIDE ( A - B, B )
```

**Delta pedidos (texto)**

```dax
Delta pedidos (texto) =
FORMAT ( [Var ene-nov pedidos %], "+0.0%;-0.0%;0.0%" ) & " ene-nov 2011 vs 2010"
```

**Delta pedidos (color)**

```dax
Delta pedidos (color) =
IF ( [Var ene-nov pedidos %] < 0, "#A63A2B", "#1B6B45" )
```

**Var ene-nov ticket %**

```dax
Var ene-nov ticket % =
VAR A = CALCULATE ( [Ticket promedio], REMOVEFILTERS ( Calendario ), Calendario[Año] = 2011, Calendario[MesNum] <= 11 )
VAR B = CALCULATE ( [Ticket promedio], REMOVEFILTERS ( Calendario ), Calendario[Año] = 2010, Calendario[MesNum] <= 11 )
RETURN
    DIVIDE ( A - B, B )
```

**Delta ticket (texto)**

```dax
Delta ticket (texto) =
FORMAT ( [Var ene-nov ticket %], "+0.0%;-0.0%;0.0%" ) & " ene-nov 2011 vs 2010"
```

**Delta ticket (color)**

```dax
Delta ticket (color) =
IF ( [Var ene-nov ticket %] < 0, "#A63A2B", "#1B6B45" )
```

**Var ene-nov clientes %**

```dax
Var ene-nov clientes % =
VAR A = CALCULATE ( [Clientes activos], REMOVEFILTERS ( Calendario ), Calendario[Año] = 2011, Calendario[MesNum] <= 11 )
VAR B = CALCULATE ( [Clientes activos], REMOVEFILTERS ( Calendario ), Calendario[Año] = 2010, Calendario[MesNum] <= 11 )
RETURN
    DIVIDE ( A - B, B )
```

**Delta clientes (texto)**

```dax
Delta clientes (texto) =
FORMAT ( [Var ene-nov clientes %], "+0.0%;-0.0%;0.0%" ) & " ene-nov 2011 vs 2010"
```

**Delta clientes (color)**

```dax
Delta clientes (color) =
IF ( [Var ene-nov clientes %] < 0, "#A63A2B", "#1B6B45" )
```

**Delta crecimiento (texto)**

```dax
Delta crecimiento (texto) =
"Ventas brutas, contra ene-nov 2010"
```

**Delta crecimiento (color)**

```dax
Delta crecimiento (color) =
"#4F5E55"
```
