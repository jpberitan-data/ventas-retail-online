# Diseño del tablero (3 páginas, 16:9, 1280 × 720)

Estética Power BI: fondo de página gris claro (#F3F2F1), visuales en tarjetas blancas con sombra suave y letra Segoe UI. Paleta de Power BI: azul #118DFF como color principal, azul oscuro #12239E como segundo y naranja #E66C37 para resaltar. Todo esto está en el tema `tema/TemaVentasRetail.json`. Importes en libras esterlinas, como el dataset.

## Mensaje principal

El negocio no crece por sumar clientes ni pedidos, sino por ticket: de enero a noviembre de 2011 vendió 3,0% más que en 2010 con 3,7% menos pedidos, porque el ticket promedio pasó de £ 476 a £ 509. Y depende de una base chica de clientes: el 20% que más compra explica 77% de las ventas.

## Página 1 · Resumen

| Zona | Visual | Contenido |
| --- | --- | --- |
| Arriba a la izquierda | Cuadro de texto | Título: "Ventas de un comercio online del Reino Unido" |
| Arriba a la derecha | Tarjeta | `Período (texto)`: "UCI Online Retail II · 01/12/2009 al 09/12/2011" |
| Fila de 5 tarjetas | Tarjeta | Ventas netas (£ 18,9 M) · Pedidos (39.516) · Ticket promedio (£ 497) · Clientes con compra (5.852) · Crecimiento 2011 ene-nov (3,0%) |
| Centro e izquierda | Columnas | Ventas brutas por mes. Se ve el pico de noviembre en los dos años (£ 1,43 M y £ 1,45 M) y la caída de diciembre 2011, que llega solo al día 9. |
| Derecha arriba | Barras | Ventas fuera del Reino Unido por país. Arriba: Irlanda, Países Bajos, Alemania, Francia. |
| Derecha abajo | Cuadro de texto | Lectura: crecimiento por ticket, estacionalidad de septiembre a noviembre (40% del año) y 85% de las ventas en Reino Unido. |

## Página 2 · Clientes

| Zona | Visual | Contenido |
| --- | --- | --- |
| Arriba | Cuadro de texto | Título: "Clientes: quién compra, quién vuelve y quién se va" |
| Fila de 4 tarjetas | Tarjeta | Ventas del top 20% de clientes (77%) · Clientes con una sola compra (28%) · Pedidos por cliente (6,3) · Ventas sin cliente identificado (13,1%) |
| Centro izquierda | Barras agrupadas | Segmentos RFM: % de clientes y % de ventas. Campeones son 25% de los clientes y 69% de las ventas; Perdidos, 26% y 4%. |
| Centro derecha | Matriz | Retención por cohorte: filas Cohorte, columnas TrimDesdeAlta, valor Retención cohorte %. Con formato condicional de fondo. |
| Abajo izquierda | Columnas apiladas | Clientes recurrentes y nuevos por mes. En 2011, 64% de los clientes activos ya habían comprado antes. |
| Abajo derecha | Cuadro de texto | Lectura: concentración, recompra y retención por cohorte. |

## Página 3 · Productos

| Zona | Visual | Contenido |
| --- | --- | --- |
| Arriba | Cuadro de texto | Título: "Productos: pocos explican casi todo" |
| Fila de 3 tarjetas | Tarjeta | Productos con venta (4.724) · Tasa de devolución (3,6%) · Importe devuelto (£ 716.426) |
| Centro izquierda | Columnas agrupadas | Clases ABC: % de productos y % de ventas netas. La clase A son 22% de los productos y 80% de las ventas netas. |
| Abajo izquierda | Barras | Productos con más importe devuelto. Arriba aparecen los dos pedidos gigantes devueltos enteros. |
| Derecha | Tabla | Top productos por ventas netas, con unidades, tasa de devolución y Pareto acumulado. Primero: Regency Cakestand 3 Tier (£ 314.045). |
| Abajo derecha | Cuadro de texto | Lectura: Pareto de productos y por qué el ranking usa ventas netas. |

## Ideas opcionales para pulir

- Segmentador de año o de mercado (Reino Unido / Internacional) en la página 1.
- Información sobre herramientas en la matriz de cohortes con el tamaño de cada cohorte (`Tamaño de cohorte`).
- Una página 4 con un mapa de ventas por país, si quieres mostrar visuales de mapa.
- Marcadores para pasar de "todo el período" a "2011" con un clic.
