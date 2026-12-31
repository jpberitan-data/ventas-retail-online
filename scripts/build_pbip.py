"""Genera el proyecto de Power BI (.pbip: modelo TMDL + informe PBIR de 5 páginas).

Uso:  python build_pbip.py <carpeta_salida_pbip> <tema.json> <metricas.json>
"""
import hashlib
import json
import os
import sys
import uuid

OUT, TEMA, MET = sys.argv[1], sys.argv[2], sys.argv[3]
NAME = 'TableroVentasRetail'
SM = f'{OUT}/{NAME}.SemanticModel'
RP = f'{OUT}/{NAME}.Report'
_mj = json.load(open(MET, encoding='utf-8'))
met = dict(_mj['metricas'], textos=_mj.get('textos', {}))


def g():
    return str(uuid.uuid4())


def hx(s):
    return hashlib.md5(s.encode()).hexdigest()[:20]


def w(path, txt):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(txt)


def wj(path, obj):
    w(path, json.dumps(obj, ensure_ascii=False, indent=2) + '\n')


# ------------------------------------------------------------------ modelo semántico
wj(f'{SM}/definition.pbism', {"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json", "version": "4.0", "settings": {}})
wj(f'{SM}/.platform', {"$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json", "metadata": {"type": "SemanticModel", "displayName": NAME}, "config": {"version": "2.0", "logicalId": g()}})
w(f'{SM}/definition/database.tmdl', 'database\n\tcompatibilityLevel: 1567\n\n')
tablas = ['Calendario', 'Efectos', 'Tramos', 'Pedidos', 'VentasProductoMes', 'Clientes', 'Productos', 'Paises', 'Medidas']
consultas = ['CarpetaDatos', 'Pedidos', 'VentasProductoMes', 'Clientes', 'Productos', 'Paises']
w(f'{SM}/definition/model.tmdl', 'model Model\n\tculture: es-ES\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n\tsourceQueryCulture: es-UY\n\tdataAccessOptions\n\t\tlegacyRedirects\n\t\treturnErrorValuesAsNull\n\n'
  + 'annotation PBI_QueryOrder = ' + json.dumps(consultas) + '\n\n'
  + ''.join(f'ref table {t}\n' for t in tablas) + '\n')
w(f'{SM}/definition/expressions.tmdl',
  'expression CarpetaDatos = "C:\\TableroVentasRetail\\datos\\" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]\n'
  f'\tlineageTag: {g()}\n\n\tannotation PBI_NavigationStepName = Navegación\n\n\tannotation PBI_ResultType = Text\n\n')


def col(name, dtype, src, summ='none', fmt=None, hidden=False, sortby=None, calc=False, key=False):
    s = f"\tcolumn '{name}'\n\t\tdataType: {dtype}\n"
    if key:
        s += '\t\tisKey\n'
    if hidden:
        s += '\t\tisHidden\n'
    if fmt:
        s += f'\t\tformatString: {fmt}\n'
    s += f'\t\tlineageTag: {g()}\n\t\tsummarizeBy: {summ}\n'
    if calc:
        s += '\t\tisNameInferred\n'
    s += f'\t\tsourceColumn: {src}\n'
    if sortby:
        s += f"\t\tsortByColumn: '{sortby}'\n"
    s += '\n\t\tannotation SummarizationSetBy = Automatic\n\n'
    return s


def mpart(tname, fname, cols):
    tl = ', '.join('{"%s", %s}' % (c, t) for c, t in cols)
    lines = ['let',
             f'    Origen = Csv.Document(File.Contents(CarpetaDatos & "{fname}"), [Delimiter = ",", Columns = {len(cols)}, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),',
             '    Encabezados = Table.PromoteHeaders(Origen, [PromoteAllScalars = true]),',
             f'    Tipos = Table.TransformColumnTypes(Encabezados, {{{tl}}}, "en-US")',
             'in', '    Tipos']
    return f"\tpartition {tname} = m\n\t\tmode: import\n\t\tsource =\n" + ''.join(f'\t\t\t\t{l}\n' for l in lines) + '\n\tannotation PBI_ResultType = Table\n\n'


TXT, NUM, INT, DATE, LOG = 'type text', 'type number', 'Int64.Type', 'type date', 'type logical'
SQL = {TXT: 'string', NUM: 'double', INT: 'int64', DATE: 'dateTime', LOG: 'boolean'}


def csv_table(name, fname, cols, hidden=(), fmts=None, sortby=None):
    fmts, sortby = fmts or {}, sortby or {}
    body = ''
    for c, t in cols:
        body += col(c, SQL[t], c, fmt=fmts.get(c, 'Short Date' if t == DATE else None), hidden=(c in hidden), sortby=sortby.get(c))
    body += mpart(name, fname, cols)
    w(f'{SM}/definition/tables/{name}.tmdl', f"table {name}\n\tlineageTag: {g()}\n\n" + body)


GBP = '£#,0'
csv_table('Pedidos', 'pedidos.csv',
          [('Factura', TXT), ('Fecha', DATE), ('CodCliente', TXT), ('Pais', TXT), ('Tipo', TXT), ('Lineas', INT),
           ('Unidades', INT), ('Importe', NUM), ('TrimDesdeAlta', INT)],
          hidden=('Fecha', 'CodCliente', 'Pais', 'Importe', 'Unidades', 'Lineas'), fmts={'Importe': GBP})
csv_table('VentasProductoMes', 'ventas_producto_mes.csv',
          [('Mes', DATE), ('CodProducto', TXT), ('Tipo', TXT), ('Unidades', INT), ('Importe', NUM), ('Lineas', INT), ('Pedidos', INT)],
          hidden=('Mes', 'CodProducto', 'Unidades', 'Importe', 'Lineas', 'Pedidos'), fmts={'Importe': GBP})
csv_table('Clientes', 'dim_cliente.csv',
          [('CodCliente', TXT), ('Identificado', LOG), ('Pais', TXT), ('PrimeraCompra', DATE), ('UltimaCompra', DATE),
           ('Cohorte', TXT), ('CohorteOrden', INT), ('Pedidos', INT), ('VentasBrutas', NUM), ('RecenciaDias', INT),
           ('R', INT), ('F', INT), ('M', INT), ('RFM', TXT), ('Segmento', TXT), ('SegmentoOrden', INT), ('Top20', LOG)],
          hidden=('CohorteOrden', 'SegmentoOrden', 'Pais'), fmts={'VentasBrutas': GBP},
          sortby={'Cohorte': 'CohorteOrden', 'Segmento': 'SegmentoOrden'})
csv_table('Productos', 'dim_producto.csv',
          [('CodProducto', TXT), ('Producto', TXT), ('Descripcion', TXT), ('ClaseABC', TXT), ('RankingVentas', INT), ('VentasBrutas', NUM), ('VentasNetas', NUM)],
          hidden=('VentasBrutas', 'VentasNetas'), fmts={'VentasBrutas': GBP, 'VentasNetas': GBP})
csv_table('Paises', 'dim_pais.csv', [('Pais', TXT), ('PaisES', TXT), ('Mercado', TXT)])

cal_src = '''VAR Base = CALENDAR ( DATE ( 2009, 12, 1 ), DATE ( 2011, 12, 31 ) )
RETURN
    ADDCOLUMNS (
        Base,
        "InicioMes", DATE ( YEAR ( [Date] ), MONTH ( [Date] ), 1 ),
        "Año", YEAR ( [Date] ),
        "MesNum", MONTH ( [Date] ),
        "Mes", SWITCH ( MONTH ( [Date] ), 1, "ene", 2, "feb", 3, "mar", 4, "abr", 5, "may", 6, "jun", 7, "jul", 8, "ago", 9, "set", 10, "oct", 11, "nov", 12, "dic" ),
        "Trimestre", "T" & ROUNDUP ( MONTH ( [Date] ) / 3, 0 ),
        "AñoMesNum", YEAR ( [Date] ) * 100 + MONTH ( [Date] )
    )'''
body = col('Date', 'dateTime', '[Date]', fmt='Short Date', calc=True, key=True)
body += col('InicioMes', 'dateTime', '[InicioMes]', fmt='mmm yyyy', calc=True)
body += col('Año', 'int64', '[Año]', calc=True, fmt='0')
body += col('MesNum', 'int64', '[MesNum]', calc=True, hidden=True)
body += col('Mes', 'string', '[Mes]', calc=True, sortby='MesNum')
body += col('Trimestre', 'string', '[Trimestre]', calc=True)
body += col('AñoMesNum', 'int64', '[AñoMesNum]', calc=True, hidden=True)
body += "\tpartition Calendario = calculated\n\t\tmode: import\n\t\tsource =\n" + ''.join(f'\t\t\t\t{l}\n' for l in cal_src.split('\n')) + '\n'
w(f'{SM}/definition/tables/Calendario.tmdl', f"table Calendario\n\tdataCategory: Time\n\tlineageTag: {g()}\n\n" + body)

# Tablas desconectadas para la historia: categorías de la cascada y de la comparación de diciembre
def cat_table(nombre, campo, filas):
    body = col(campo, 'string', f'[{campo}]', calc=True, sortby='Orden') + col('Orden', 'int64', '[Orden]', calc=True, hidden=True)
    datos = ', '.join('{ "%s", %d }' % (t, i + 1) for i, t in enumerate(filas))
    body += f'\tpartition {nombre} = calculated\n\t\tmode: import\n\t\tsource = DATATABLE ( "{campo}", STRING, "Orden", INTEGER, {{ {datos} }} )\n\n'
    w(f'{SM}/definition/tables/{nombre}.tmdl', f"table {nombre}\n\tlineageTag: {g()}\n\n" + body)
cat_table('Efectos', 'Efecto', ['Ene-nov 2010', 'Pedidos', 'Ticket'])
cat_table('Tramos', 'Tramo', ['Dic 2010, mes completo', 'Dic 2010, días 1 al 9', 'Dic 2011, días 1 al 9'])

# ------------------------------------------------------------------ medidas
M = []  # (nombre, carpeta, formato, dax, descripción)


def m(name, folder, fmt, dax, desc=''):
    M.append((name, folder, fmt, dax.strip('\n'), desc))


PCT1, PCT0, N0, GBP2 = '0.0%', '0%', '#,0', '£#,0.00'
# Ventas
m('Ventas brutas', 'Ventas', GBP, 'CALCULATE ( SUM ( Pedidos[Importe] ), Pedidos[Tipo] = "Venta" )',
  'Importe de las facturas de venta (cantidad × precio, libras esterlinas). Sin envíos, comisiones ni ajustes.')
m('Devoluciones', 'Ventas', GBP, '- CALCULATE ( SUM ( Pedidos[Importe] ), Pedidos[Tipo] = "Devolución" )',
  'Importe de las facturas de devolución (las que empiezan con C), en positivo.')
m('Ventas netas', 'Ventas', GBP, '[Ventas brutas] - [Devoluciones]')
m('Tasa de devolución %', 'Ventas', PCT1, 'DIVIDE ( [Devoluciones], [Ventas brutas] )',
  'Devoluciones sobre ventas brutas del mismo período.')
m('Pedidos', 'Ventas', N0, 'CALCULATE ( COUNTROWS ( Pedidos ), Pedidos[Tipo] = "Venta" )', 'Cantidad de facturas de venta.')
m('Ticket promedio', 'Ventas', GBP2, 'DIVIDE ( [Ventas brutas], [Pedidos] )', 'Ventas brutas por pedido.')
m('Unidades vendidas', 'Ventas', N0, 'CALCULATE ( SUM ( Pedidos[Unidades] ), Pedidos[Tipo] = "Venta" )')
m('Ventas año anterior', 'Ventas', GBP, 'CALCULATE ( [Ventas brutas], SAMEPERIODLASTYEAR ( Calendario[Date] ) )')
m('Var interanual %', 'Ventas', PCT1, '''
VAR Ant = [Ventas año anterior]
RETURN
    IF ( NOT ISBLANK ( Ant ), DIVIDE ( [Ventas brutas] - Ant, Ant ) )''',
  'Contra el mismo período del año anterior. Diciembre 2011 está incompleto (termina el 9).')
m('Var ene-nov 2011 vs 2010 %', 'Ventas', PCT1, '''
VAR V2011 = CALCULATE ( [Ventas brutas], REMOVEFILTERS ( Calendario ), Calendario[Año] = 2011, Calendario[MesNum] <= 11 )
VAR V2010 = CALCULATE ( [Ventas brutas], REMOVEFILTERS ( Calendario ), Calendario[Año] = 2010, Calendario[MesNum] <= 11 )
RETURN
    DIVIDE ( V2011 - V2010, V2010 )''', 'Comparación de años completos comparables: enero a noviembre.')
m('Ventas internacionales', 'Ventas', GBP, 'CALCULATE ( [Ventas brutas], Paises[Mercado] = "Internacional" )')
m('% ventas Reino Unido', 'Ventas', PCT1,
  'DIVIDE ( CALCULATE ( [Ventas brutas], Paises[Mercado] = "Reino Unido" ), CALCULATE ( [Ventas brutas], REMOVEFILTERS ( Paises ) ) )')
# Clientes
m('Clientes activos', 'Clientes', N0, '''
CALCULATE (
    DISTINCTCOUNT ( Pedidos[CodCliente] ),
    Pedidos[Tipo] = "Venta",
    Clientes[Identificado] = TRUE ()
)''', 'Clientes identificados con al menos una compra en el período.')
m('Clientes nuevos', 'Clientes', N0, '''
VAR Ini = MIN ( Calendario[Date] )
VAR Fin = MAX ( Calendario[Date] )
RETURN
    CALCULATE ( [Clientes activos], Clientes[PrimeraCompra] >= Ini, Clientes[PrimeraCompra] <= Fin )''',
  'Clientes cuya primera compra cae en el período. En diciembre 2009 todos figuran como nuevos porque el dataset empieza ahí.')
m('Clientes recurrentes', 'Clientes', N0, '''
VAR Ini = MIN ( Calendario[Date] )
RETURN
    CALCULATE ( [Clientes activos], Clientes[PrimeraCompra] < Ini )''', 'Clientes que compran en el período y ya habían comprado antes.')
m('% clientes recurrentes', 'Clientes', PCT0, 'DIVIDE ( [Clientes recurrentes], [Clientes activos] )')
m('Pedidos por cliente', 'Clientes', '0.0',
  'DIVIDE ( CALCULATE ( [Pedidos], Clientes[Identificado] = TRUE () ), [Clientes activos] )')
m('% ventas sin cliente identificado', 'Clientes', PCT1,
  'DIVIDE ( CALCULATE ( [Ventas brutas], Clientes[Identificado] = FALSE () ), [Ventas brutas] )')
m('Clientes RFM', 'Clientes', N0, 'CALCULATE ( COUNTROWS ( Clientes ), NOT ISBLANK ( Clientes[R] ) )',
  'Clientes con al menos una compra en los dos años (base de la segmentación RFM).')
m('% de clientes', 'Clientes', PCT0,
  'DIVIDE ( [Clientes RFM], CALCULATE ( [Clientes RFM], REMOVEFILTERS ( Clientes[Segmento], Clientes[SegmentoOrden] ) ) )')
m('Ventas 2 años', 'Clientes', GBP, 'CALCULATE ( SUM ( Clientes[VentasBrutas] ), NOT ISBLANK ( Clientes[R] ) )',
  'Ventas brutas históricas de los clientes en contexto (todo el período, no responde a filtros de fecha).')
m('% de ventas', 'Clientes', PCT0,
  'DIVIDE ( [Ventas 2 años], CALCULATE ( [Ventas 2 años], REMOVEFILTERS ( Clientes[Segmento], Clientes[SegmentoOrden] ) ) )')
m('% ventas top 20% clientes', 'Clientes', PCT0,
  'DIVIDE ( CALCULATE ( [Ventas 2 años], Clientes[Top20] = TRUE () ), CALCULATE ( [Ventas 2 años], REMOVEFILTERS ( Clientes ) ) )')
m('% clientes con una sola compra', 'Clientes', PCT0,
  'DIVIDE ( CALCULATE ( [Clientes RFM], Clientes[Pedidos] = 1 ), [Clientes RFM] )')
m('Recencia mediana (días)', 'Clientes', N0, 'CALCULATE ( MEDIAN ( Clientes[RecenciaDias] ), NOT ISBLANK ( Clientes[R] ) )')
m('Tamaño de cohorte', 'Clientes', N0, 'CALCULATE ( COUNTROWS ( Clientes ), Clientes[Cohorte] <> "" )',
  'Clientes cuya primera compra cae en el trimestre de la cohorte.')
m('Retención cohorte %', 'Clientes', PCT0, 'DIVIDE ( [Clientes activos], [Tamaño de cohorte] )',
  'En la matriz: filas Clientes[Cohorte], columnas Pedidos[TrimDesdeAlta]. Parte de la cohorte que vuelve a comprar N trimestres después del alta.')
# Productos
m('Ventas producto', 'Productos', GBP, 'CALCULATE ( SUM ( VentasProductoMes[Importe] ), VentasProductoMes[Tipo] = "Venta" )')
m('Devoluciones producto', 'Productos', GBP, '- CALCULATE ( SUM ( VentasProductoMes[Importe] ), VentasProductoMes[Tipo] = "Devolución" )')
m('Tasa de devolución producto %', 'Productos', PCT1, 'DIVIDE ( [Devoluciones producto], [Ventas producto] )')
m('Ventas netas producto', 'Productos', GBP, '[Ventas producto] - [Devoluciones producto]',
  'Ventas menos devoluciones. Es la base del ranking y de las clases ABC: un pedido grande devuelto entero no cuenta como venta.')
m('Unidades producto', 'Productos', N0, 'CALCULATE ( SUM ( VentasProductoMes[Unidades] ), VentasProductoMes[Tipo] = "Venta" )')
m('Productos con venta', 'Productos', N0,
  'CALCULATE ( DISTINCTCOUNT ( VentasProductoMes[CodProducto] ), VentasProductoMes[Tipo] = "Venta" )')
m('% de ventas producto', 'Productos', PCT0,
  'DIVIDE ( [Ventas netas producto], CALCULATE ( [Ventas netas producto], REMOVEFILTERS ( Productos ) ) )')
m('% de productos', 'Productos', PCT0,
  'DIVIDE ( [Productos con venta], CALCULATE ( [Productos con venta], REMOVEFILTERS ( Productos ) ) )')
m('Pareto % acumulado', 'Productos', PCT1, '''
VAR V = [Ventas netas producto]
VAR T =
    FILTER ( ADDCOLUMNS ( ALLSELECTED ( Productos[Producto] ), "@v", [Ventas netas producto] ), [@v] > 0 )
VAR Tot = SUMX ( T, [@v] )
RETURN
    IF ( NOT ISBLANK ( V ), DIVIDE ( SUMX ( FILTER ( T, [@v] >= V ), [@v] ), Tot ) )''',
  'Parte acumulada de las ventas netas hasta este producto, ordenando de mayor a menor.')
# Textos
# Historia: puente de pedidos y ticket (enero a noviembre, 2011 contra 2010)
def tramo(expr, a, m1=1, d1=1, m2=11, d2=30):
    return f'CALCULATE ( {expr}, REMOVEFILTERS ( Calendario ), DATESBETWEEN ( Calendario[Date], DATE ( {a}, {m1}, {d1} ), DATE ( {a}, {m2}, {d2} ) ) )'
m('Ventas ene-nov 2010', 'Historia', GBP, tramo('[Ventas brutas]', 2010))
m('Ventas ene-nov 2011', 'Historia', GBP, tramo('[Ventas brutas]', 2011))
m('Pedidos ene-nov 2010', 'Historia', N0, tramo('[Pedidos]', 2010))
m('Pedidos ene-nov 2011', 'Historia', N0, tramo('[Pedidos]', 2011))
m('Efecto pedidos', 'Historia', '+£#,0;-£#,0', '( [Pedidos ene-nov 2011] - [Pedidos ene-nov 2010] ) * DIVIDE ( [Ventas ene-nov 2010], [Pedidos ene-nov 2010] )', 'Pedidos de más o de menos, valuados al ticket de 2010.')
m('Efecto ticket', 'Historia', '+£#,0;-£#,0', '[Pedidos ene-nov 2011] * ( DIVIDE ( [Ventas ene-nov 2011], [Pedidos ene-nov 2011] ) - DIVIDE ( [Ventas ene-nov 2010], [Pedidos ene-nov 2010] ) )', 'Cambio de ticket aplicado a los pedidos de 2011.')
m('Control puente', 'Historia', '#,0.00', 'ROUND ( [Ventas ene-nov 2011] - [Ventas ene-nov 2010] - [Efecto pedidos] - [Efecto ticket], 2 )', 'Tiene que dar 0. Redondeado a centavos.')
m('Puente ventas', 'Historia', GBP, '''
SWITCH (
    SELECTEDVALUE ( Efectos[Efecto] ),
    "Ene-nov 2010", [Ventas ene-nov 2010],
    "Pedidos", [Efecto pedidos],
    "Ticket", [Efecto ticket]
)''', 'Valores de la cascada: ventas 2010 más los dos efectos dan las ventas 2011.')
m('Ventas tramo diciembre', 'Historia', GBP, f'''
SWITCH (
    SELECTEDVALUE ( Tramos[Tramo] ),
    "Dic 2010, mes completo", {tramo('[Ventas brutas]', 2010, 12, 1, 12, 31)},
    "Dic 2011, días 1 al 9", {tramo('[Ventas brutas]', 2011, 12, 1, 12, 9)},
    "Dic 2010, días 1 al 9", {tramo('[Ventas brutas]', 2010, 12, 1, 12, 9)}
)''', 'Diciembre 2011 tiene datos hasta el día 9: se compara contra el mes completo y contra el mismo tramo de 2010.')
m('Var dic contra mes completo %', 'Historia', '+0.0%;-0.0%', f"DIVIDE ( {tramo('[Ventas brutas]', 2011, 12, 1, 12, 9)}, {tramo('[Ventas brutas]', 2010, 12, 1, 12, 31)} ) - 1")
m('Var dic contra mismo tramo %', 'Historia', '+0.0%;-0.0%', f"DIVIDE ( {tramo('[Ventas brutas]', 2011, 12, 1, 12, 9)}, {tramo('[Ventas brutas]', 2010, 12, 1, 12, 9)} ) - 1")
m('Período (texto)', 'Textos', '', '''
VAR Ini = CALCULATE ( MIN ( Pedidos[Fecha] ), REMOVEFILTERS () )
VAR Fin = CALCULATE ( MAX ( Pedidos[Fecha] ), REMOVEFILTERS () )
RETURN
    "UCI Online Retail II · " & FORMAT ( Ini, "dd/mm/yyyy" ) & " al " & FORMAT ( Fin, "dd/mm/yyyy" )''')

# Línea de variación bajo cada tarjeta del Resumen: enero a noviembre 2011 contra el mismo período 2010
def var_en(expr):
    return f'''
VAR A = CALCULATE ( {expr}, REMOVEFILTERS ( Calendario ), Calendario[Año] = 2011, Calendario[MesNum] <= 11 )
VAR B = CALCULATE ( {expr}, REMOVEFILTERS ( Calendario ), Calendario[Año] = 2010, Calendario[MesNum] <= 11 )
RETURN
    DIVIDE ( A - B, B )'''
for base, expr in [('ventas netas', '[Ventas netas]'), ('pedidos', '[Pedidos]'), ('ticket', '[Ticket promedio]'), ('clientes', '[Clientes activos]')]:
    m(f'Var ene-nov {base} %', 'Tarjetas', PCT1, var_en(expr))
    m(f'Delta {base} (texto)', 'Tarjetas', None, f'FORMAT ( [Var ene-nov {base} %], "+0.0%;-0.0%;0.0%" ) & " ene-nov 2011 vs 2010"')
    m(f'Delta {base} (color)', 'Tarjetas', None, f'IF ( [Var ene-nov {base} %] < 0, "#A63A2B", "#1B6B45" )')
m('Delta crecimiento (texto)', 'Tarjetas', None, '"Ventas brutas, contra ene-nov 2010"')
m('Delta crecimiento (color)', 'Tarjetas', None, '"#4F5E55"')

mb = ''
for name, folder, fmt, dax, desc in M:
    if desc:
        mb += f'\t/// {desc}\n'
    lines = dax.split('\n')
    if len(lines) == 1:
        mb += f"\tmeasure '{name}' = {lines[0]}\n"
    else:
        mb += f"\tmeasure '{name}' =\n" + ''.join(f'\t\t\t{l}\n' for l in lines)
    if fmt:
        mb += f'\t\tformatString: {fmt}\n'
    mb += f'\t\tdisplayFolder: {folder}\n\t\tlineageTag: {g()}\n\n'
mb += col('Columna', 'int64', '[x]', calc=True, hidden=True)
mb += '\tpartition Medidas = calculated\n\t\tmode: import\n\t\tsource = ROW ( "x", 0 )\n\n'
w(f'{SM}/definition/tables/Medidas.tmdl', f"table Medidas\n\tlineageTag: {g()}\n\n" + mb)
json.dump([list(x) for x in M], open(f'{OUT}/../medidas.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

rels = [('Pedidos', 'Fecha', 'Calendario', 'Date'), ('Pedidos', 'CodCliente', 'Clientes', 'CodCliente'),
        ('Pedidos', 'Pais', 'Paises', 'Pais'), ('VentasProductoMes', 'Mes', 'Calendario', 'Date'),
        ('VentasProductoMes', 'CodProducto', 'Productos', 'CodProducto')]
w(f'{SM}/definition/relationships.tmdl', ''.join(f"relationship {g()}\n\tfromColumn: {a}.{b}\n\ttoColumn: {c}.{d}\n\n" for a, b, c, d in rels))

# ------------------------------------------------------------------ informe
S = 'https://developer.microsoft.com/json-schemas/fabric/item/report'
wj(f'{RP}/definition.pbir', {"$schema": f"{S}/definitionProperties/1.0.0/schema.json", "version": "4.0", "datasetReference": {"byPath": {"path": f"../{NAME}.SemanticModel"}}})
wj(f'{RP}/.platform', {"$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json", "metadata": {"type": "Report", "displayName": NAME}, "config": {"version": "2.0", "logicalId": g()}})
wj(f'{RP}/definition/version.json', {"$schema": f"{S}/definition/versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
tema = json.load(open(TEMA, encoding='utf-8'))
wj(f'{RP}/StaticResources/RegisteredResources/TemaVentasRetail.json', tema)
wj(f'{RP}/StaticResources/SharedResources/BaseThemes/CY24SU06.json', tema)
wj(f'{RP}/definition/report.json', {
    "$schema": f"{S}/definition/report/2.0.0/schema.json",
    "themeCollection": {"baseTheme": {"name": "CY24SU06", "reportVersionAtImport": "5.55", "type": "SharedResources"},
                        "customTheme": {"name": "TemaVentasRetail.json", "reportVersionAtImport": "5.55", "type": "RegisteredResources"}},
    "resourcePackages": [
        {"name": "SharedResources", "type": "SharedResources", "items": [{"name": "CY24SU06", "path": "BaseThemes/CY24SU06.json", "type": "BaseTheme"}]},
        {"name": "RegisteredResources", "type": "RegisteredResources", "items": [{"name": "TemaVentasRetail.json", "path": "TemaVentasRetail.json", "type": "CustomTheme"}]}],
    "settings": {"useStylableVisualContainerHeader": True, "defaultDrillFilterOtherVisuals": True, "allowChangeFilterTypes": True, "useEnhancedTooltips": True, "useDefaultAggregateDisplayName": True}})


def FM(p):
    return {"Measure": {"Expression": {"SourceRef": {"Entity": "Medidas"}}, "Property": p}}


def FC(t, p):
    return {"Column": {"Expression": {"SourceRef": {"Entity": t}}, "Property": p}}


def proj(f):
    f, nombre = f if isinstance(f, tuple) else (f, None)   # (campo, nombre que se lee)
    k = 'Measure' if 'Measure' in f else 'Column'
    ent = f[k]['Expression']['SourceRef']['Entity']
    p = f[k]['Property']
    r = {"field": f, "queryRef": f"{ent}.{p}", "nativeQueryRef": p}
    return dict(r, displayName=nombre) if nombre else r


def anchos(ws):
    """Ancho fijo por columna, para que la tabla entre sin barra horizontal."""
    lv = lambda v: {"expr": {"Literal": {"Value": v}}}
    return {"columnHeaders": [{"properties": {"autoSizeColumnWidth": lv("false")}}],
            "columnWidth": [{"properties": {"value": lv(f"{an}D")}, "selector": {"metadata": q}} for q, an in ws]}


def lit(s):
    return {"expr": {"Literal": {"Value": "'" + s.replace("'", "''") + "'"}}}


def vis(page, key, vtype, x, y, wd, ht, roles=None, title=None, sort=None, objects=None, z=0):
    name = hx(page + key)
    v = {"visualType": vtype}
    if roles:
        v["query"] = {"queryState": {r: {"projections": [proj(f) for f in fs]} for r, fs in roles.items()}}
        if sort:
            v["query"]["sortDefinition"] = {"sort": [{"field": sort[0], "direction": sort[1]}], "isDefaultSort": True}
    if objects:
        v["objects"] = objects
    if title:
        v["visualContainerObjects"] = {"title": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "text": lit(title)}}]}
    if vtype != 'textbox':
        v["drillFilterOtherVisuals"] = True
    obj = {"$schema": f"{S}/definition/visualContainer/2.0.0/schema.json", "name": name,
           "position": {"x": x, "y": y, "z": z, "width": wd, "height": ht, "tabOrder": z}, "visual": v}
    wj(f'{RP}/definition/pages/{hx(page)}/visuals/{name}/visual.json', obj)


def delta(page, key, x, y, wd, base, z):
    """Tarjeta chica y sin caja con la variación, apoyada en la parte baja de la tarjeta principal."""
    L = lambda v: {"expr": {"Literal": {"Value": v}}}
    vis(page, key, 'card', x + 6, y + 82, wd - 12, 32, roles={"Values": [FM(f'Delta {base} (texto)')]},
        objects={"labels": [{"properties": {"fontSize": L("10D"), "color": {"solid": {"color": {"expr": FM(f'Delta {base} (color)')}}}}}],
                 "categoryLabels": [{"properties": {"show": L("false")}}]}, z=z)
    f = f'{RP}/definition/pages/{hx(page)}/visuals/{hx(page + key)}/visual.json'; j = json.load(open(f))
    j['visual']['visualContainerObjects'] = {k: [{"properties": {"show": L("false")}}] for k in ('background', 'border', 'dropShadow', 'title')}
    wj(f, j)


def textbox(page, key, x, y, wd, ht, runs, z=0):
    paras = [{"textRuns": [{"value": t, "textStyle": st} for t, st in para]} for para in runs]
    vis(page, key, 'textbox', x, y, wd, ht, objects={"general": [{"properties": {"paragraphs": paras}}]}, z=z)


B = {"fontWeight": "bold", "fontSize": "20pt", "color": "#252423"}
H = {"fontWeight": "bold", "fontSize": "12pt", "color": "#252423"}
TXTS = {"fontSize": "11pt", "color": "#252423"}
pages = [('p1', '1 · Vender más con menos'), ('pb', '2 · Pedidos y ticket'), ('pd', '3 · El mismo tramo'), ('p2', '4 · Clientes'), ('p3', '5 · Productos')]
for pid, disp in pages:
    wj(f'{RP}/definition/pages/{hx(pid)}/page.json', {"$schema": f"{S}/definition/page/2.0.0/schema.json", "name": hx(pid), "displayName": disp, "displayOption": "FitToPage", "height": 720, "width": 1280})
wj(f'{RP}/definition/pages/pages.json', {"$schema": f"{S}/definition/pagesMetadata/1.0.0/schema.json", "pageOrder": [hx(p) for p, _ in pages], "activePageName": hx('p1')})

INS = dict(met.get('textos', {}))
INS['p1'] = ('De enero a noviembre de 2011 vendió 3,0% más que en 2010 (2,3% si se restan las devoluciones) con 3,7% menos pedidos: el ticket pasó de £ 476 a £ 509. '
             'Creció por el tamaño de cada compra, no por la cantidad de pedidos. Ojo con diciembre: 2011 llega solo al día 9.')
sub_obj = {"labels": [{"properties": {"fontSize": {"expr": {"Literal": {"Value": "10D"}}}, "color": {"solid": {"color": {"expr": {"Literal": {"Value": "'#605E5C'"}}}}}}}],
           "categoryLabels": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}]}

# Página 1 · Resumen
textbox('p1', 'titulo', 24, 12, 880, 64, [[('Vendió más con menos pedidos', B)]])
vis('p1', 'sub', 'card', 912, 16, 344, 56, roles={"Values": [FM('Período (texto)')]}, objects=sub_obj)
cards = [('k1', 'Ventas netas', 'Ventas netas'), ('k2', 'Pedidos', 'Pedidos'), ('k3', 'Ticket promedio', 'Ticket promedio'),
         ('k4', 'Clientes activos', 'Clientes con compra'), ('k5', 'Var ene-nov 2011 vs 2010 %', 'Crecimiento 2011 (ene-nov)')]
for i, (k, meas, t) in enumerate(cards):
    vis('p1', k, 'card', 24 + i * 248, 88, 232, 120, roles={"Values": [FM(meas)]}, title=t, z=i + 1)
    delta('p1', k + 'd', 24 + i * 248, 88, 232, ['ventas netas', 'pedidos', 'ticket', 'clientes', 'crecimiento'][i], 20 + i)
vis('p1', 'mes', 'clusteredColumnChart', 24, 216, 820, 488,
    roles={"Category": [(FC('Calendario', 'InicioMes'), 'Mes')], "Y": [FM('Ventas brutas')]},
    title='Ventas brutas por mes (diciembre 2011 llega al día 9)', z=10)
vis('p1', 'pais', 'clusteredBarChart', 860, 216, 396, 300,
    roles={"Category": [(FC('Paises', 'PaisES'), 'País')], "Y": [FM('Ventas internacionales')]},
    title='Ventas fuera del Reino Unido, por país', sort=(FM('Ventas internacionales'), 'Descending'), z=11)
textbox('p1', 'insight', 860, 532, 396, 172, [[('Lo que muestran los datos', H)], [(INS.get('p1', '(se completa con los datos)'), TXTS)]], z=12)

# Página 2 · Clientes
textbox('p2', 'titulo', 24, 12, 1232, 64, [[('Uno de cada cinco clientes hace el 77%', B)]])
cards2 = [('k1', '% ventas top 20% clientes', 'Ventas del 20% que más compra'),
          ('k2', '% clientes con una sola compra', 'Clientes con una sola compra'),
          ('k3', 'Pedidos por cliente', 'Pedidos por cliente'),
          ('k4', '% ventas sin cliente identificado', 'Ventas sin cliente identificado')]
for i, (k, meas, t) in enumerate(cards2):
    vis('p2', k, 'card', 24 + i * 310, 88, 294, 112, roles={"Values": [FM(meas)]}, title=t, z=i + 1)
vis('p2', 'rfm', 'clusteredBarChart', 24, 216, 520, 300,
    roles={"Category": [FC('Clientes', 'Segmento')], "Y": [FM('% de clientes'), FM('% de ventas')]},
    title='Segmentos RFM: parte de los clientes y de las ventas', sort=(FC('Clientes', 'Segmento'), 'Ascending'), z=10)
vis('p2', 'cohorte', 'pivotTable', 560, 216, 696, 300,
    roles={"Rows": [FC('Clientes', 'Cohorte')], "Columns": [(FC('Pedidos', 'TrimDesdeAlta'), 'Trimestres desde el alta')], "Values": [FM('Retención cohorte %')]},
    title='Retención por cohorte: % que vuelve a comprar N trimestres después del alta', z=11,
    # sin totales: el de abajo divide por todas las cohortes, también las que todavía no llegaron a ese trimestre
    objects={"subTotals": [{"properties": {k: {"expr": {"Literal": {"Value": "false"}}} for k in ('rowSubtotals', 'columnSubtotals')}}]})
vis('p2', 'nuevos', 'columnChart', 24, 532, 820, 172,
    roles={"Category": [(FC('Calendario', 'InicioMes'), 'Mes')], "Y": [FM('Clientes recurrentes'), FM('Clientes nuevos')]},
    title='Clientes con compra cada mes: recurrentes y nuevos', z=12)
textbox('p2', 'insight', 860, 532, 396, 172, [[('Lo que muestran los datos', H)], [(INS.get('p2', '(se completa con los datos)'), TXTS)]], z=13)

# Página 3 · Productos
textbox('p3', 'titulo', 24, 12, 1232, 64, [[('Pocos productos explican casi todo', B)]])
cards3 = [('k1', 'Productos con venta', 'Productos con venta'), ('k2', 'Tasa de devolución %', 'Tasa de devolución'),
          ('k3', 'Devoluciones', 'Importe devuelto')]
for i, (k, meas, t) in enumerate(cards3):
    vis('p3', k, 'card', 24 + i * 208, 88, 192, 112, roles={"Values": [FM(meas)]}, title=t, z=i + 1)
vis('p3', 'abc', 'clusteredColumnChart', 24, 216, 600, 300,
    roles={"Category": [(FC('Productos', 'ClaseABC'), 'Clase ABC')], "Y": [FM('% de productos'), FM('% de ventas producto')]},
    title='Clases ABC: la clase A hace el 80% de las ventas netas', sort=(FC('Productos', 'ClaseABC'), 'Ascending'), z=10)
vis('p3', 'devol', 'clusteredBarChart', 24, 532, 600, 172,
    roles={"Category": [FC('Productos', 'Producto')], "Y": [FM('Devoluciones producto')]},
    title='Productos con más importe devuelto', sort=(FM('Devoluciones producto'), 'Descending'), z=11)
vis('p3', 'tabla', 'tableEx', 640, 88, 616, 444,
    roles={"Values": [FC('Productos', 'Producto'), (FM('Ventas netas producto'), 'Ventas netas'), (FM('Unidades producto'), 'Unidades'), (FM('Tasa de devolución producto %'), 'Devuelto %'), (FM('Pareto % acumulado'), 'Pareto %')]},
    title='Top productos por ventas netas, con devoluciones y Pareto', sort=(FM('Ventas netas producto'), 'Descending'), z=12,
    objects=anchos([('Productos.Producto', 216), ('Medidas.Ventas netas producto', 90), ('Medidas.Unidades producto', 88), ('Medidas.Tasa de devolución producto %', 82), ('Medidas.Pareto % acumulado', 74)]))
textbox('p3', 'insight', 640, 548, 616, 156, [[('Lo que muestran los datos', H)], [(INS.get('p3', '(se completa con los datos)'), TXTS)]], z=13)

# Página 2 · Puente de pedidos y ticket
textbox('pb', 'titulo', 24, 12, 880, 64, [[('Lo hizo el ticket, no los pedidos', B)]])
vis('pb', 'sub', 'card', 912, 16, 344, 56, roles={"Values": [FM('Período (texto)')]}, objects=sub_obj)
for i, (k, meas, t) in enumerate([('e1', 'Efecto pedidos', 'Por menos pedidos'), ('e2', 'Efecto ticket', 'Por ticket más alto'), ('e3', 'Control puente', 'Control (tiene que dar 0)')]):
    vis('pb', k, 'card', 24 + i * 310, 88, 294, 120, roles={"Values": [FM(meas)]}, title=t, z=i + 1)
vis('pb', 'cascada', 'waterfallChart', 24, 224, 920, 480, roles={"Category": [FC('Efectos', 'Efecto')], "Y": [FM('Puente ventas')]},
    title='De las ventas de enero a noviembre de 2010 a las de 2011', sort=(FC('Efectos', 'Efecto'), 'Ascending'), z=10,
    objects={"sentimentColors": [{"properties": {"increaseFill": {"solid": {"color": {"expr": {"Literal": {"Value": "'#0F3828'"}}}}}, "decreaseFill": {"solid": {"color": {"expr": {"Literal": {"Value": "'#A63A2B'"}}}}}, "totalFill": {"solid": {"color": {"expr": {"Literal": {"Value": "'#C7AB6E'"}}}}}}}]})
textbox('pb', 'insight', 960, 88, 296, 616, [[('Cómo leerlo', H)], [('La primera barra son las ventas de enero a noviembre de 2010. La segunda resta los pedidos que faltaron, valuados al ticket de 2010. La tercera suma el ticket más alto sobre los pedidos de 2011. El total son las ventas de 2011.', TXTS)], [('', TXTS)], [('Los pedidos de menos restaron £ 319 mil; el ticket más alto sumó £ 577 mil.', TXTS)]], z=11)

# Página 3 · El mismo tramo
textbox('pd', 'titulo', 24, 12, 880, 64, [[('El diciembre que parecía caer 21%', B)]])
vis('pd', 'sub', 'card', 912, 16, 344, 56, roles={"Values": [FM('Período (texto)')]}, objects=sub_obj)
vis('pd', 'k1', 'card', 24, 88, 450, 120, roles={"Values": [FM('Var dic contra mes completo %')]}, title='Diciembre 2011 contra diciembre 2010 completo', z=1)
vis('pd', 'k2', 'card', 490, 88, 450, 120, roles={"Values": [FM('Var dic contra mismo tramo %')]}, title='Diciembre 2011 contra los mismos 9 días de 2010', z=2)
vis('pd', 'barras', 'clusteredColumnChart', 24, 224, 920, 480, roles={"Category": [FC('Tramos', 'Tramo')], "Y": [FM('Ventas tramo diciembre')]},
    title='Ventas brutas de diciembre, según el tramo que se compara', sort=(FC('Tramos', 'Tramo'), 'Ascending'), z=3)
textbox('pd', 'insight', 960, 88, 296, 616, [[('Lo que muestran los datos', H)], [('Los datos terminan el 9 de diciembre de 2011. Contra el mes completo de 2010, diciembre cae 21%. Contra los mismos 9 días, crece 51%.', TXTS)], [('', TXTS)], [('Antes de comparar dos períodos: ¿están cerrados?, ¿tienen los mismos días?, si uno está abierto, ¿lo comparo contra el mismo tramo del otro?', TXTS)]], z=4)

wj(f'{OUT}/{NAME}.pbip', {"$schema": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json", "version": "1.0", "artifacts": [{"report": {"path": f"{NAME}.Report"}}], "settings": {"enableAutoRecovery": True}})
w(f'{OUT}/.gitignore', '**/.pbi/localSettings.json\n**/.pbi/cache.abf\n')
print('ok', len(M), 'medidas')
