# Guía paso a paso (PC con Windows y Power BI Desktop)

Tiempo estimado: 20 a 30 minutos.

## 1. Preparar la carpeta

1. Copia la carpeta `tablero-retail` a la PC.
2. Crea `C:\TableroVentasRetail\` y copia adentro la carpeta `datos` con los 5 CSV. Tiene que quedar `C:\TableroVentasRetail\datos\pedidos.csv`.
   Si prefieres otra ubicación, después cambias el parámetro `CarpetaDatos` (paso 3).

## 2. Activar el formato de proyecto (una sola vez)

En Power BI Desktop: Archivo > Opciones y configuración > Opciones > Características en versión preliminar. Activa **Guardar como proyecto de Power BI (.pbip)**, **Almacenar el modelo semántico con formato TMDL** y **Almacenar informes con el formato PBIR**. Reinicia Power BI Desktop. En versiones recientes algunas de estas opciones ya vienen activadas o ya no aparecen: en ese caso no hace falta tocarlas.

## 3. Abrir y actualizar

1. Abre `pbip/TableroVentasRetail.pbip`.
2. Si tus datos no están en `C:\TableroVentasRetail\datos\`: Inicio > Transformar datos > Editar parámetros > `CarpetaDatos`. Pon tu ruta terminada en `\`.
3. Inicio > **Actualizar**. Los datos no viajan dentro del proyecto, así que hasta que actualices los visuales aparecen vacíos.
4. Comprueba las tarjetas de la página 1: ventas netas £ 18.927.436, pedidos 39.516, ticket promedio £ 497, clientes 5.852 y crecimiento 2011 (ene-nov) 3,0%. Los demás valores para comprobar están en `docs/modelo-y-medidas.md`.

## 4. Revisar y pulir

El proyecto se generó con Python, fuera de Power BI Desktop, y no se pudo abrir para probarlo. Lo más sólido es el modelo (tablas, relaciones y medidas). Los visuales son una base. Revisa:

- Que el tema se haya aplicado: fondo gris claro y tarjetas blancas. Si no, aplícalo en Ver > Temas > Buscar temas > `tema/TemaVentasRetail.json`.
- La matriz de cohortes (página 2): ponle formato condicional de fondo a `Retención cohorte %` (Formato > Elementos de celda > Color de fondo, escala de blanco a azul #118DFF). Es el visual que más se luce en la captura. Oculta la columna 0, que siempre da 100%, con un filtro del visual `TrimDesdeAlta` mayor que 0.
- Que las barras estén ordenadas: segmentos RFM en el orden Campeones → Perdidos; países y devoluciones de mayor a menor (menú … del visual > Ordenar eje).
- En la tabla de productos (página 3), filtro del visual: Top N = 15 por `Ventas netas producto`.
- Formato de los ejes y etiquetas de datos a tu gusto. Los importes ya vienen en libras (£).

## 5. Guardar como .pbix

Archivo > Guardar como > tipo **Archivo de Power BI (.pbix)**. Ese .pbix es el que muestras y del que sacas capturas.

## 6. Plan B: si el proyecto no abre

Si Power BI Desktop muestra un error al abrir el .pbip, arma el mismo tablero en un archivo nuevo:

1. Archivo nuevo > Obtener datos > Texto/CSV. Carga los 5 CSV.
2. En Power Query, tipos de dato: `CodCliente`, `CodProducto`, `Factura` como **Texto**; `Fecha`, `Mes`, `PrimeraCompra`, `UltimaCompra` como **Fecha**; `Importe`, `VentasBrutas`, `VentasNetas` como **Número decimal**; `Unidades`, `Lineas`, `Pedidos`, `TrimDesdeAlta`, `RecenciaDias`, `R`, `F`, `M`, `CohorteOrden`, `SegmentoOrden`, `RankingVentas` como **Número entero**; `Identificado` y `Top20` como **Verdadero/Falso**. Si el decimal o la fecha se leen mal, usa Cambiar tipo > Usar configuración regional > Inglés (Estados Unidos).
3. Renombra las consultas: `Pedidos`, `VentasProductoMes`, `Clientes`, `Productos`, `Paises`. Cerrar y aplicar.
4. En Clientes: ordena `Cohorte` por `CohorteOrden` y `Segmento` por `SegmentoOrden` (Herramientas de columnas > Ordenar por columna).
5. Modelado > Nueva tabla, para el calendario:

```dax
Calendario =
VAR Base = CALENDAR ( DATE ( 2009, 12, 1 ), DATE ( 2011, 12, 31 ) )
RETURN
    ADDCOLUMNS (
        Base,
        "InicioMes", DATE ( YEAR ( [Date] ), MONTH ( [Date] ), 1 ),
        "Año", YEAR ( [Date] ),
        "MesNum", MONTH ( [Date] ),
        "Mes", SWITCH ( MONTH ( [Date] ), 1, "ene", 2, "feb", 3, "mar", 4, "abr", 5, "may", 6, "jun", 7, "jul", 8, "ago", 9, "set", 10, "oct", 11, "nov", 12, "dic" ),
        "Trimestre", YEAR ( [Date] ) & "-T" & QUARTER ( [Date] ),
        "AñoMesNum", YEAR ( [Date] ) * 100 + MONTH ( [Date] )
    )
```

   Márcala como tabla de fechas (columna `Date`) y ordena `Mes` por `MesNum`.
6. Nueva tabla `Medidas = ROW ( "x", 0 )` y oculta su columna.
7. Relaciones, en la vista de modelo: las 5 de `docs/modelo-y-medidas.md`.
8. Crea las medidas en la tabla `Medidas`, copiando el DAX de `docs/modelo-y-medidas.md`. Ojo con los nombres: algunas medidas usan otras, así que tienen que llamarse exactamente igual.
9. Aplica el tema y arma las 3 páginas siguiendo `docs/diseno-paginas.md`.
