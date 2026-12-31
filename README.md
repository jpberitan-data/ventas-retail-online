# Ventas de un comercio online · tablero en Power BI

Tablero de 5 páginas sobre clientes, recompra, segmentación RFM, ticket promedio, productos y devoluciones de un comercio online real del Reino Unido. Dataset público UCI Online Retail II, con más de un millón de líneas de factura de 2009 a 2011.

## La pregunta de negocio

¿El negocio crece porque suma clientes o porque cada cliente compra más? ¿Y cuánto depende de pocos clientes y pocos productos?

## Lo que muestran los datos

El negocio no crece por sumar clientes ni pedidos, sino por ticket. De enero a noviembre de 2011 vendió 3,0% más que en 2010 con 3,7% menos pedidos: el ticket promedio pasó de £ 476 a £ 509.

Y depende de una base chica: el 20% de los clientes que más compra explica el 77% de las ventas, y el 22% de los productos hace el 80% de las ventas netas.

## Vista previa

![Página Resumen](capturas/vista-previa-resumen.png)

> Vista previa aproximada de la página Resumen, dibujada con los datos reales del tablero. No es una captura de Power BI; las capturas reales se suman al guardar el .pbix.

## Páginas

Cada página tiene como título su conclusión, para que el tablero se lea como una historia.

1. **Vendió más con menos pedidos:** ventas netas, pedidos, ticket promedio, clientes y estacionalidad.
2. **Lo hizo el ticket, no los pedidos:** cascada de enero a noviembre, con el efecto de los pedidos y el del ticket, y un control que tiene que dar 0.
3. **El diciembre que parecía caer 21%:** diciembre 2011 (9 días) contra el mes completo y contra el mismo tramo de 2010.
4. **Uno de cada cinco clientes hace el 77%:** concentración, segmentos RFM, clientes nuevos y recurrentes, y retención por cohorte.
5. **Pocos productos explican casi todo:** clases ABC, Pareto, top productos y devoluciones.

## Diseño

Los tableros comparten una misma identidad visual: franja superior verde con mi monograma y la firma, acentos dorados sobre los indicadores, fondo cálido y tipografía Roboto. La jerarquía es simple: el número manda, los títulos de cada panel van en gris y las tablas tienen encabezados livianos. Los colores de las series (verde, dorado y violeta) se eligieron para distinguirse también con daltonismo.

- `tema/TemaJPBeritan.json`: tema de Power BI con la paleta, la tipografía y el estilo de tarjetas, tablas y ejes.
- `scripts/aplicar_marca.py`: aplica el tema, genera el fondo de cada página (con el logo de `tema/logo-jb-dorado.png`) y ajusta títulos y subtítulos.
- Debajo de cada tarjeta del Resumen va la variación de enero a noviembre 2011 contra el mismo período de 2010, en verde si sube y en rojo ladrillo si baja (medidas `Delta … (texto)` y `Delta … (color)`).
- Roboto se ve solo si está instalada en la computadora donde se mira, también en Power BI web (es gratuita en Google Fonts). Sin ella, el tema pasa a Segoe UI o Arial, nunca a una letra con serifa.

## Parte de la serie «Kilos y pesos» (capítulo 4)

Seis tableros con datos públicos que desarman totales que parecen simples: ¿se vendió más, o se vendió más caro?

| Capítulo | Tablero | Pregunta |
|---|---|---|
| 1 | [Exportaciones de carne](https://github.com/jpberitan-data/exportaciones-carne-uruguay) | ¿El récord de 2025 fue de toneladas o de precio? |
| 2 | [Inflación de alimentos](https://github.com/jpberitan-data/inflacion-alimentos-uruguay) | ¿Qué empuja la inflación, y por qué la carne? |
| 3 | [Del puerto al súper](https://github.com/jpberitan-data/del-puerto-al-super) | Si afuera pagan más por la carne, ¿acá la pagamos más cara? |
| 4 | [Ventas de un comercio online](https://github.com/jpberitan-data/ventas-retail-online) | ¿Creció por más pedidos o por más ticket? |
| 5 | [Concentración de compradores](https://github.com/jpberitan-data/concentracion-de-compradores) | ¿Cuánto se depende de los clientes más grandes? |
| 6 | [Plantilla de precio, volumen y mezcla](https://github.com/jpberitan-data/plantilla-precio-volumen-mezcla) | ¿Cómo desarmar cualquier total en tres efectos? |

## Fuente

UCI Machine Learning Repository, dataset 502 "Online Retail II" (Daqing Chen, 2019), DOI [10.24432/C5CG6D](https://doi.org/10.24432/C5CG6D): https://archive.ics.uci.edu/dataset/502/online+retail+ii

Licencia Creative Commons Attribution 4.0 (CC BY 4.0). Transacciones de un comercio online sin local físico que vende regalos y artículos de decoración, muchos a mayoristas. Del 1/12/2009 al 9/12/2011, importes en libras esterlinas. Descargado el 18 de diciembre de 2026.

## Modelo

Esquema estrella con dos tablas de hechos. El millón de líneas se agregó por factura y por producto-mes para que el tablero quede liviano.

| Tabla | Filas | Contenido |
|---|---|---|
| `Calendario` | 761 | Tabla de fechas en DAX |
| `Pedidos` | 46.921 | Una fila por factura, de venta o de devolución |
| `VentasProductoMes` | 76.761 | Ventas y devoluciones por producto y mes |
| `Clientes` | 5.876 | Primera y última compra, cohorte, puntajes R, F y M, segmento RFM |
| `Productos` | 4.738 | Clase ABC y ranking por ventas netas |
| `Paises` | 43 | País y mercado (Reino Unido o internacional) |

Las 37 medidas, explicadas una por una, están en [`docs/modelo-y-medidas.md`](docs/modelo-y-medidas.md).

## Medidas DAX destacadas

Clientes nuevos y recurrentes del período, según la fecha de su primera compra:

```dax
Clientes nuevos =
VAR Ini = MIN ( Calendario[Date] )
VAR Fin = MAX ( Calendario[Date] )
RETURN
    CALCULATE ( [Clientes activos], Clientes[PrimeraCompra] >= Ini, Clientes[PrimeraCompra] <= Fin )

Clientes recurrentes =
VAR Ini = MIN ( Calendario[Date] )
RETURN
    CALCULATE ( [Clientes activos], Clientes[PrimeraCompra] < Ini )
```

Concentración: qué parte de las ventas hace el 20% de los clientes que más compra:

```dax
% ventas top 20% clientes =
DIVIDE (
    CALCULATE ( [Ventas 2 años], Clientes[Top20] = TRUE () ),
    CALCULATE ( [Ventas 2 años], REMOVEFILTERS ( Clientes ) )
)
```

Retención por cohorte, en una matriz con el trimestre de alta en filas y los trimestres desde el alta en columnas:

```dax
Retención cohorte % = DIVIDE ( [Clientes activos], [Tamaño de cohorte] )
```

## Limpieza y validación

- Se unieron las dos hojas del Excel y se quitaron 34.335 líneas repetidas, la mayoría por los días de diciembre de 2010 que aparecen en las dos hojas.
- Las facturas que empiezan con C son devoluciones y se tratan aparte. Se quitaron ajustes contables, envíos, comisiones, vales y líneas con precio cero o negativo.
- El ranking de productos usa ventas netas: hay dos pedidos gigantes devueltos enteros que, con ventas brutas, aparecerían entre los más vendidos sin haberse vendido.
- `scripts/check.py` recalcula las cifras clave desde los Excel por otro camino. Ventas brutas (£ 19.643.861,62), devoluciones, pedidos, clientes, concentración y clientes de una sola compra coinciden exactos.

## Qué hay en el repositorio

| Carpeta / archivo | Para qué |
|---|---|
| `datos/` | Los 5 CSV limpios que lee el tablero |
| `pbip/` | Proyecto de Power BI en formato PBIP (modelo TMDL + informe PBIR) |
| `scripts/clean.py` | De los Excel de UCI a los CSV |
| `scripts/check.py` | Segundo cálculo independiente de las cifras clave |
| `scripts/build_pbip.py` | Genera el proyecto `pbip` (después se corre `aplicar_marca.py`) |
| `docs/` | Modelo, todas las medidas DAX, valores para comprobar y diseño de cada página |
| `tema/` | Tema de Power BI (`TemaJPBeritan.json`) |
| `GUIA-paso-a-paso.md` | Cómo abrirlo y actualizarlo |

## Cómo abrirlo

1. Descargá el repositorio (botón **Code > Download ZIP**) y descomprimilo.
2. Copiá la carpeta `datos` a `C:\TableroVentasRetail\datos\`, o cambiá el parámetro `CarpetaDatos` en Power Query por tu ruta (terminada en `\`).
3. Abrí `pbip/TableroVentasRetail.pbip` con Power BI Desktop (Windows) y actualizá.

El paso a paso completo está en [`GUIA-paso-a-paso.md`](GUIA-paso-a-paso.md).

---

Hecho por Juan Pablo Beritán, analista de datos · [LinkedIn](https://www.linkedin.com/in/jpberitan-data/)
