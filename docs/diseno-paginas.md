# Diseño de las 5 páginas

Páginas de 1280 × 720 con fondo cálido `#FFFAF4` y una franja verde arriba, con el monograma, la firma y la conclusión de la página como título. Los visuales van en paneles blancos con borde fino; las tarjetas llevan un filo dorado.

- **Colores:** Verde `#0F3828` para la serie principal, dorado `#C7AB6E` para la segunda serie y rojo ladrillo `#A63A2B` para lo que baja.
- **Letra:** Roboto. Donde no está instalada, Segoe UI o Arial.
- **Tema:** `tema/TemaJPBeritan.json`.
- **Cómo se genera:** `scripts/build_pbip.py` arma el informe y `scripts/aplicar_marca.py` le pone el tema y los fondos.

## Página 1: Vendió más con menos pedidos

| Visual | Título | Qué muestra |
| --- | --- | --- |
| Tarjeta | Fuente y último dato | `Período (texto)` |
| Tarjeta | Ventas netas | `Ventas netas` |
| Tarjeta | Pedidos | `Pedidos` |
| Tarjeta | Ticket promedio | `Ticket promedio` |
| Tarjeta | Clientes con compra | `Clientes activos` |
| Tarjeta | Crecimiento 2011 (ene-nov) | `Var ene-nov 2011 vs 2010 %` |
| Tarjeta | Variación bajo la tarjeta | `Delta ventas netas (texto)` |
| Tarjeta | Variación bajo la tarjeta | `Delta pedidos (texto)` |
| Tarjeta | Variación bajo la tarjeta | `Delta ticket (texto)` |
| Tarjeta | Variación bajo la tarjeta | `Delta clientes (texto)` |
| Tarjeta | Variación bajo la tarjeta | `Delta crecimiento (texto)` |
| Columnas | Ventas brutas por mes (diciembre 2011 llega al día 9) | `InicioMes`, `Ventas brutas` |
| Barras | Ventas fuera del Reino Unido, por país | `PaisES`, `Ventas internacionales` |
| Texto | Lo que muestran los datos | De enero a noviembre de 2011 vendió 3,0% más que en 2010 (2,3% si se restan las devoluciones) con 3,7% menos pedidos: el ticket pasó de £ 476 a £ 509. Creció por el tamaño de cada compra, no por la cantidad de pedidos. Ojo con diciembre: 2011 llega solo al día 9. |

## Página 2: Lo hizo el ticket, no los pedidos

| Visual | Título | Qué muestra |
| --- | --- | --- |
| Tarjeta | Fuente y último dato | `Período (texto)` |
| Tarjeta | Por menos pedidos | `Efecto pedidos` |
| Tarjeta | Por ticket más alto | `Efecto ticket` |
| Tarjeta | Control (tiene que dar 0) | `Control puente` |
| Texto | Cómo leerlo | La primera barra son las ventas de enero a noviembre de 2010. La segunda resta los pedidos que faltaron, valuados al ticket de 2010. La tercera suma el ticket más alto sobre los pedidos de 2011. El total son las ventas de 2011. Los pedidos de menos restaron £ 319 mil; el ticket más alto sumó £ 577 mil. |
| Cascada | De las ventas de enero a noviembre de 2010 a las de 2011 | `Efecto`, `Puente ventas` |

## Página 3: El diciembre que parecía caer 21%

| Visual | Título | Qué muestra |
| --- | --- | --- |
| Tarjeta | Fuente y último dato | `Período (texto)` |
| Tarjeta | Diciembre 2011 contra diciembre 2010 completo | `Var dic contra mes completo %` |
| Tarjeta | Diciembre 2011 contra los mismos 9 días de 2010 | `Var dic contra mismo tramo %` |
| Texto | Lo que muestran los datos | Los datos terminan el 9 de diciembre de 2011. Contra el mes completo de 2010, diciembre cae 21%. Contra los mismos 9 días, crece 51%. Antes de comparar dos períodos: ¿están cerrados?, ¿tienen los mismos días?, si uno está abierto, ¿lo comparo contra el mismo tramo del otro? |
| Columnas | Ventas brutas de diciembre, según el tramo que se compara | `Tramo`, `Ventas tramo diciembre` |

## Página 4: Uno de cada cinco clientes hace el 77%

| Visual | Título | Qué muestra |
| --- | --- | --- |
| Tarjeta | Ventas del 20% que más compra | `% ventas top 20% clientes` |
| Tarjeta | Clientes con una sola compra | `% clientes con una sola compra` |
| Tarjeta | Pedidos por cliente | `Pedidos por cliente` |
| Tarjeta | Ventas sin cliente identificado | `% ventas sin cliente identificado` |
| Barras | Segmentos RFM: parte de los clientes y de las ventas | `Segmento`, `% de clientes`, `% de ventas` |
| Matriz | Retención por cohorte: % que vuelve a comprar N trimestres después del alta | `Cohorte`, `TrimDesdeAlta`, `Retención cohorte %` |
| Columnas apiladas | Clientes con compra cada mes: recurrentes y nuevos | `InicioMes`, `Clientes recurrentes`, `Clientes nuevos` |
| Texto | Lo que muestran los datos | El 20% de los clientes que más compra explica 77% de las ventas y 72% de los clientes volvió a comprar al menos una vez. Las cohortes captadas desde 2010 vuelven entre 21% y 51% por trimestre, contra 48% a 70% de la base que ya compraba en diciembre 2009. |

## Página 5: Pocos productos explican casi todo

| Visual | Título | Qué muestra |
| --- | --- | --- |
| Tarjeta | Productos con venta | `Productos con venta` |
| Tarjeta | Tasa de devolución | `Tasa de devolución %` |
| Tarjeta | Importe devuelto | `Devoluciones` |
| Tabla | Top productos por ventas netas, con devoluciones y Pareto | `Producto`, `Ventas netas producto`, `Unidades producto`, `Tasa de devolución producto %`, `Pareto % acumulado` |
| Columnas | Clases ABC: la clase A hace el 80% de las ventas netas | `ClaseABC`, `% de productos`, `% de ventas producto` |
| Barras | Productos con más importe devuelto | `Producto`, `Devoluciones producto` |
| Texto | Lo que muestran los datos | 1.038 productos, 22% de los que tienen venta, hacen 80% de las ventas netas. La devolución general es 3,6%, pero dos pedidos gigantes devueltos enteros (80.995 Paper Craft Little Birdie y 74.215 frascos de cerámica) inflan las ventas brutas: por eso el ranking usa ventas netas. |
