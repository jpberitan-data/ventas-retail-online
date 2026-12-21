"""Limpia UCI Online Retail II y genera los CSV del tablero de Power BI.

Uso:  python clean.py <excel_1.xlsx> [<excel_2.xlsx> ...] <carpeta_datos>

Acepta el Excel original de UCI (online_retail_II.xlsx, con dos hojas) o las dos
hojas guardadas como archivos separados. Lee todas las hojas, limpia, agrega y escribe 6 CSV en
<carpeta_datos>. Al final imprime los controles y guarda metricas.json con los
valores para comprobar en Power BI.
"""
import json
import os
import re
import sys

import numpy as np
import pandas as pd

SRCS, OUT = sys.argv[1:-1], sys.argv[-1]
os.makedirs(OUT, exist_ok=True)

RENOMBRAR = {'InvoiceNo': 'Invoice', 'UnitPrice': 'Price', 'CustomerID': 'Customer ID'}
COLS = ['Invoice', 'StockCode', 'Description', 'Quantity', 'InvoiceDate', 'Price', 'Customer ID', 'Country']

PAISES_ES = {
    'United Kingdom': 'Reino Unido', 'EIRE': 'Irlanda', 'Germany': 'Alemania', 'France': 'Francia',
    'Netherlands': 'Países Bajos', 'Spain': 'España', 'Switzerland': 'Suiza', 'Belgium': 'Bélgica',
    'Portugal': 'Portugal', 'Australia': 'Australia', 'Sweden': 'Suecia', 'Italy': 'Italia',
    'Channel Islands': 'Islas del Canal', 'Norway': 'Noruega', 'Denmark': 'Dinamarca', 'Finland': 'Finlandia',
    'Cyprus': 'Chipre', 'Austria': 'Austria', 'Japan': 'Japón', 'Greece': 'Grecia', 'Poland': 'Polonia',
    'United Arab Emirates': 'Emiratos Árabes Unidos', 'Unspecified': 'Sin especificar', 'USA': 'Estados Unidos',
    'Israel': 'Israel', 'Singapore': 'Singapur', 'Malta': 'Malta', 'Iceland': 'Islandia', 'Canada': 'Canadá',
    'Lithuania': 'Lituania', 'Bahrain': 'Baréin', 'Thailand': 'Tailandia', 'Brazil': 'Brasil',
    'Korea': 'Corea del Sur', 'Lebanon': 'Líbano', 'Nigeria': 'Nigeria', 'West Indies': 'Indias Occidentales',
    'European Community': 'Comunidad Europea', 'Czech Republic': 'República Checa', 'RSA': 'Sudáfrica',
    'Saudi Arabia': 'Arabia Saudita', 'Hong Kong': 'Hong Kong', 'Bermuda': 'Bermudas', 'Latvia': 'Letonia',
    'Slovenia': 'Eslovenia', 'Estonia': 'Estonia', 'Croatia': 'Croacia', 'Romania': 'Rumania',
}

# ---------------------------------------------------------------- 1. Lectura
hojas = {}
for src in SRCS:
    hojas.update(pd.read_excel(src, sheet_name=None, dtype={'Invoice': str, 'InvoiceNo': str, 'StockCode': str,
                                                            'Description': str, 'Country': str}))
partes = []
ctrl = {'filas_por_hoja': {}}
for nombre, h in hojas.items():
    h = h.rename(columns=RENOMBRAR)[COLS].copy()
    ctrl['filas_por_hoja'][nombre] = len(h)
    partes.append(h)
df = pd.concat(partes, ignore_index=True)
ctrl['filas_originales'] = len(df)

df['Invoice'] = df['Invoice'].astype(str).str.strip().str.upper()
df['StockCode'] = df['StockCode'].astype(str).str.strip().str.upper()
df['Description'] = df['Description'].astype('string').str.strip()
df['Country'] = df['Country'].astype(str).str.strip()
df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
df['Quantity'] = pd.to_numeric(df['Quantity'])
df['Price'] = pd.to_numeric(df['Price'])
cid = pd.to_numeric(df['Customer ID'], errors='coerce')
df['CodCliente'] = np.where(cid.isna(), 'Sin ID', cid.fillna(0).astype('int64').astype(str))
df = df.drop(columns='Customer ID')

# ---------------------------------------------------------------- 2. Duplicados
# Las dos hojas se superponen (1 al 9 de diciembre de 2010 aparece en ambas) y hay
# líneas repetidas exactas dentro de cada hoja. Se dejan una sola vez.
n0 = len(df)
df = df.drop_duplicates()
ctrl['duplicados_exactos_quitados'] = n0 - len(df)

# ---------------------------------------------------------------- 3. Tipo de línea
es_c = df['Invoice'].str.startswith('C')
es_a = df['Invoice'].str.startswith('A')
df['Tipo'] = np.where(es_c, 'Devolución', np.where(es_a, 'Ajuste', 'Venta'))

# ---------------------------------------------------------------- 4. Códigos que no son productos
patron = re.compile(r'^\d{5}[A-Z]{0,2}$')
cods = df['StockCode'].drop_duplicates()
no_patron = cods[~cods.map(lambda c: bool(patron.match(c)))]
# DCGS... y SP... son productos reales con código no estándar; el resto son servicios
# (envío, comisiones, descuentos, ajustes, vales, pruebas).
def es_producto(c):
    return bool(patron.match(c)) or c.startswith('DCGS') or bool(re.match(r'^SP\d{4}$', c))
df['EsProducto'] = df['StockCode'].map(es_producto)
serv = df[~df['EsProducto']]
ctrl['codigos_no_estandar'] = sorted(no_patron.tolist())
ctrl['servicios_quitados'] = {
    'filas': int(len(serv)),
    'importe': round(float((serv['Quantity'] * serv['Price']).sum()), 2),
    'por_codigo': (serv.assign(I=serv['Quantity'] * serv['Price']).groupby('StockCode')
                   .agg(filas=('I', 'size'), importe=('I', 'sum')).round(2)
                   .sort_values('filas', ascending=False).head(25).to_dict('index')),
}

# ---------------------------------------------------------------- 5. Filtros
antes = len(df)
f_ajuste = df['Tipo'] == 'Ajuste'
f_serv = ~df['EsProducto']
f_precio = df['Price'] <= 0
f_venta_mal = (df['Tipo'] == 'Venta') & (df['Quantity'] <= 0)
f_dev_mal = (df['Tipo'] == 'Devolución') & (df['Quantity'] >= 0)
ctrl['quitadas'] = {
    'ajustes_deuda_incobrable (factura A)': int(f_ajuste.sum()),
    'servicios_no_producto': int((f_serv & ~f_ajuste).sum()),
    'precio_cero_o_negativo': int((f_precio & ~f_serv & ~f_ajuste).sum()),
    'venta_con_cantidad_<=0 (ajustes de stock)': int((f_venta_mal & ~f_precio & ~f_serv).sum()),
    'devolucion_con_cantidad_>=0': int((f_dev_mal & ~f_precio & ~f_serv).sum()),
}
df = df[~(f_ajuste | f_serv | f_precio | f_venta_mal | f_dev_mal)].copy()
ctrl['filas_limpias'] = len(df)
ctrl['filas_quitadas_filtros'] = antes - len(df)

df['Importe'] = (df['Quantity'] * df['Price']).round(2)
df['Fecha'] = df['InvoiceDate'].dt.normalize()
df['Mes'] = df['Fecha'].values.astype('datetime64[M]')

# ---------------------------------------------------------------- 6. Pedidos (una fila por factura)
g = df.groupby('Invoice', sort=False)
chk = g.agg(nc=('CodCliente', 'nunique'), np_=('Country', 'nunique'), nf=('Fecha', 'nunique'))
ctrl['facturas_con_mas_de_un_cliente_pais_o_dia'] = int(((chk.nc > 1) | (chk.np_ > 1) | (chk.nf > 1)).sum())
ped = g.agg(Fecha=('Fecha', 'min'), CodCliente=('CodCliente', 'first'), Pais=('Country', 'first'),
            Tipo=('Tipo', 'first'), Lineas=('StockCode', 'size'), Unidades=('Quantity', 'sum'),
            Importe=('Importe', 'sum')).reset_index()
ped['Importe'] = ped['Importe'].round(2)

# Cohorte: primer trimestre con una compra (solo clientes identificados)
vent_id = ped[(ped.Tipo == 'Venta') & (ped.CodCliente != 'Sin ID')]
primera = vent_id.groupby('CodCliente')['Fecha'].min()
def idx_trim(f):
    return f.dt.year * 4 + (f.dt.month - 1) // 3
ped['TrimDesdeAlta'] = pd.array([pd.NA] * len(ped), dtype='Int64')
m = (ped.Tipo == 'Venta') & (ped.CodCliente != 'Sin ID')
pf = ped.loc[m, 'CodCliente'].map(primera)
ped.loc[m, 'TrimDesdeAlta'] = (idx_trim(ped.loc[m, 'Fecha']) - idx_trim(pf)).astype('Int64')
ped = ped.rename(columns={'Invoice': 'Factura'})
ped = ped[['Factura', 'Fecha', 'CodCliente', 'Pais', 'Tipo', 'Lineas', 'Unidades', 'Importe', 'TrimDesdeAlta']]

# ---------------------------------------------------------------- 7. Ventas por producto y mes
pm = (df.groupby(['Mes', 'StockCode', 'Tipo'])
        .agg(Unidades=('Quantity', 'sum'), Importe=('Importe', 'sum'), Lineas=('Invoice', 'size'),
             Pedidos=('Invoice', 'nunique')).reset_index())
pm['Importe'] = pm['Importe'].round(2)
pm = pm.rename(columns={'StockCode': 'CodProducto'})

# ---------------------------------------------------------------- 8. Dimensión producto
ventas_l = df[df.Tipo == 'Venta']
desc = (df.dropna(subset=['Description']).assign(pri=lambda d: (d.Tipo == 'Venta').astype(int))
          .groupby(['StockCode', 'Description']).agg(n=('pri', 'size'), pri=('pri', 'max')).reset_index()
          .sort_values(['StockCode', 'pri', 'n'], ascending=[True, False, False])
          .drop_duplicates('StockCode').set_index('StockCode')['Description'])
prod = pd.DataFrame({'CodProducto': sorted(df['StockCode'].unique())})
prod['Descripcion'] = prod['CodProducto'].map(desc).fillna('(sin descripción)')
def bonito(s):
    s = s.title()
    return re.sub(r"(\w)'(\w)", lambda mm: mm.group(1) + "'" + mm.group(2).lower(), s)
prod['Producto'] = prod['Descripcion'].map(bonito)
dup = prod['Producto'].duplicated(keep=False)
prod.loc[dup, 'Producto'] = prod.loc[dup, 'Producto'] + ' (' + prod.loc[dup, 'CodProducto'] + ')'
vb = ventas_l.groupby('StockCode')['Importe'].sum()
vd = df[df.Tipo == 'Devolución'].groupby('StockCode')['Importe'].sum()   # negativo
prod['VentasBrutas'] = prod['CodProducto'].map(vb).fillna(0).round(2)
prod['VentasNetas'] = (prod['VentasBrutas'] + prod['CodProducto'].map(vd).fillna(0)).round(2)
# Ranking y clases ABC por ventas NETAS: un pedido gigante devuelto entero (pasa en
# este dataset) no debe aparecer como producto estrella.
base = prod['VentasNetas'].clip(lower=0)
prod = prod.assign(_b=base).sort_values(['_b', 'VentasBrutas'], ascending=False).drop(columns='_b').reset_index(drop=True)
base = prod['VentasNetas'].clip(lower=0)
acum = base.cumsum() / base.sum()
prev = acum.shift(fill_value=0)
prod['ClaseABC'] = np.where(prev < 0.80, 'A', np.where(prev < 0.95, 'B', 'C'))
prod.loc[base <= 0, 'ClaseABC'] = 'C'
prod['RankingVentas'] = np.arange(1, len(prod) + 1)
prod = prod[['CodProducto', 'Producto', 'Descripcion', 'ClaseABC', 'RankingVentas', 'VentasBrutas', 'VentasNetas']]

# ---------------------------------------------------------------- 9. Dimensión cliente y RFM
fin = df['Fecha'].max()
corte = fin + pd.Timedelta(days=1)
cli_v = vent_id.groupby('CodCliente').agg(PrimeraCompra=('Fecha', 'min'), UltimaCompra=('Fecha', 'max'),
                                          Pedidos=('Invoice', 'size'),
                                          VentasBrutas=('Importe', 'sum'))
todos = sorted(set(ped.loc[ped.CodCliente != 'Sin ID', 'CodCliente']))
pais_cli = (df[df.CodCliente != 'Sin ID'].groupby(['CodCliente', 'Country']).size().reset_index(name='n')
              .sort_values(['CodCliente', 'n'], ascending=[True, False]).drop_duplicates('CodCliente')
              .set_index('CodCliente')['Country'])
cli = pd.DataFrame({'CodCliente': todos}).set_index('CodCliente').join(cli_v)
cli['Pais'] = pais_cli.reindex(cli.index)
cli['Identificado'] = True
cli['RecenciaDias'] = (corte - cli['UltimaCompra']).dt.days
con = cli['Pedidos'].notna()
def quintil(s, asc=True):
    r = s.rank(method='first', ascending=asc)
    return pd.qcut(r, 5, labels=[1, 2, 3, 4, 5]).astype(int)
cli['R'] = pd.array([pd.NA] * len(cli), dtype='Int64')
cli['F'] = pd.array([pd.NA] * len(cli), dtype='Int64')
cli['M'] = pd.array([pd.NA] * len(cli), dtype='Int64')
cli.loc[con, 'R'] = quintil(cli.loc[con, 'RecenciaDias'], asc=False).values
cli.loc[con, 'F'] = quintil(cli.loc[con, 'Pedidos']).values
cli.loc[con, 'M'] = quintil(cli.loc[con, 'VentasBrutas']).values
def segmento(r, f):
    if pd.isna(r):
        return 'Solo devoluciones'
    if r >= 4 and f >= 4: return 'Campeones'
    if r >= 3 and f >= 3: return 'Leales'
    if r >= 4: return 'Nuevos'
    if r == 3: return 'Necesitan atención'
    if f >= 3: return 'En riesgo'
    return 'Perdidos'
ORDEN = {'Campeones': 1, 'Leales': 2, 'Nuevos': 3, 'Necesitan atención': 4, 'En riesgo': 5, 'Perdidos': 6,
         'Solo devoluciones': 7, 'Sin identificar': 8}
cli['Segmento'] = [segmento(r, f) for r, f in zip(cli['R'], cli['F'])]
cli['SegmentoOrden'] = cli['Segmento'].map(ORDEN)
cli['RFM'] = np.where(con, cli['R'].astype(str) + cli['F'].astype(str) + cli['M'].astype(str), '')
# Top 20% de clientes por ventas brutas
rk = cli.loc[con, 'VentasBrutas'].rank(method='first', ascending=False)
cli['Top20'] = False
cli.loc[con, 'Top20'] = (rk <= np.ceil(con.sum() * 0.20)).values
q = cli['PrimeraCompra']
cli['CohorteOrden'] = (q.dt.year * 10 + (q.dt.month - 1) // 3 + 1).astype('Int64')
cli['Cohorte'] = np.where(q.notna(), q.dt.year.astype('Int64').astype(str) + '-T' +
                          ((q.dt.month - 1) // 3 + 1).astype('Int64').astype(str), '')
cli = cli.reset_index()
sin = {'CodCliente': 'Sin ID', 'Identificado': False, 'Segmento': 'Sin identificar', 'SegmentoOrden': 8,
       'Top20': False, 'Cohorte': '', 'RFM': '', 'Pais': ''}
cli = pd.concat([cli, pd.DataFrame([sin])], ignore_index=True)
cli['VentasBrutas'] = cli['VentasBrutas'].round(2)
cli = cli[['CodCliente', 'Identificado', 'Pais', 'PrimeraCompra', 'UltimaCompra', 'Cohorte', 'CohorteOrden',
           'Pedidos', 'VentasBrutas', 'RecenciaDias', 'R', 'F', 'M', 'RFM', 'Segmento', 'SegmentoOrden', 'Top20']]

# ---------------------------------------------------------------- 10. Dimensión país
paises = sorted(df['Country'].unique())
dpais = pd.DataFrame({'Pais': paises})
dpais['PaisES'] = dpais['Pais'].map(PAISES_ES).fillna(dpais['Pais'])
dpais['Mercado'] = np.where(dpais['Pais'] == 'United Kingdom', 'Reino Unido', 'Internacional')
sin_trad = [p for p in paises if p not in PAISES_ES]

# ---------------------------------------------------------------- 11. Escritura
def fecha(s):
    return pd.to_datetime(s).dt.strftime('%Y-%m-%d')
ped_o = ped.copy(); ped_o['Fecha'] = fecha(ped_o['Fecha'])
pm_o = pm.copy(); pm_o['Mes'] = fecha(pm_o['Mes'])
cli_o = cli.copy()
for c in ['PrimeraCompra', 'UltimaCompra']:
    cli_o[c] = fecha(cli_o[c]).fillna('')
for c in ['Pedidos', 'RecenciaDias', 'R', 'F', 'M', 'CohorteOrden', 'SegmentoOrden']:
    cli_o[c] = cli_o[c].astype('Int64')
ped_o.to_csv(f'{OUT}/pedidos.csv', index=False, encoding='utf-8', lineterminator='\n')
pm_o.to_csv(f'{OUT}/ventas_producto_mes.csv', index=False, encoding='utf-8', lineterminator='\n')
prod.to_csv(f'{OUT}/dim_producto.csv', index=False, encoding='utf-8', lineterminator='\n')
cli_o.to_csv(f'{OUT}/dim_cliente.csv', index=False, encoding='utf-8', lineterminator='\n')
dpais.to_csv(f'{OUT}/dim_pais.csv', index=False, encoding='utf-8', lineterminator='\n')

# ---------------------------------------------------------------- 12. Controles y métricas
v = ped[ped.Tipo == 'Venta']; d = ped[ped.Tipo == 'Devolución']
bruto, devol = v.Importe.sum(), -d.Importe.sum()
assert abs(ped.Importe.sum() - df.Importe.sum()) < 1, 'pedidos no cuadra con líneas'
assert abs(pm.Importe.sum() - df.Importe.sum()) < 1, 'producto-mes no cuadra con líneas'
assert abs(cli.VentasBrutas.sum() - v[v.CodCliente != 'Sin ID'].Importe.sum()) < 1, 'clientes no cuadra'
assert ped.Factura.is_unique and prod.CodProducto.is_unique and cli.CodCliente.is_unique
assert set(ped.CodCliente) <= set(cli.CodCliente) and set(pm.CodProducto) <= set(prod.CodProducto)
assert set(ped.Pais) <= set(dpais.Pais)

met = {}
met['periodo'] = [str(df.Fecha.min().date()), str(fin.date())]
met['ventas_brutas'] = round(bruto, 2)
met['devoluciones'] = round(devol, 2)
met['ventas_netas'] = round(bruto - devol, 2)
met['tasa_devolucion'] = round(devol / bruto, 4)
met['pedidos'] = int(len(v))
met['ticket_promedio'] = round(bruto / len(v), 2)
met['clientes_compradores'] = int(v.loc[v.CodCliente != 'Sin ID', 'CodCliente'].nunique())
met['pct_ventas_sin_id'] = round(v.loc[v.CodCliente == 'Sin ID', 'Importe'].sum() / bruto, 4)
met['productos_con_venta'] = int((prod.VentasBrutas > 0).sum())
met['paises'] = int(v.Pais.nunique())
met['pct_ventas_reino_unido'] = round(v.loc[v.Pais == 'United Kingdom', 'Importe'].sum() / bruto, 4)
vm = v.assign(Mes=v.Fecha.values.astype('datetime64[M]')).groupby('Mes').Importe.sum()
met['ventas_por_mes'] = {str(k.date())[:7]: round(x, 2) for k, x in vm.items()}
y10 = v[(v.Fecha.dt.year == 2010) & (v.Fecha.dt.month <= 11)].Importe.sum()
y11 = v[(v.Fecha.dt.year == 2011) & (v.Fecha.dt.month <= 11)].Importe.sum()
met['ventas_ene_nov_2010'] = round(y10, 2); met['ventas_ene_nov_2011'] = round(y11, 2)
met['var_ene_nov_2011_vs_2010'] = round(y11 / y10 - 1, 4) if y10 else None
for anio in (2010, 2011):
    va = v[(v.Fecha.dt.year == anio) & (v.Fecha.dt.month <= 11)]
    met[f'ticket_ene_nov_{anio}'] = round(va.Importe.sum() / max(len(va), 1), 2)
    met[f'pedidos_ene_nov_{anio}'] = int(len(va))
    met[f'clientes_ene_nov_{anio}'] = int(va.loc[va.CodCliente != 'Sin ID', 'CodCliente'].nunique())
ci = cli[cli.Pedidos.notna()]
met['pct_ventas_top20_clientes'] = round(ci.loc[ci.Top20, 'VentasBrutas'].sum() / ci.VentasBrutas.sum(), 4)
met['pct_clientes_una_sola_compra'] = round((ci.Pedidos == 1).mean(), 4)
met['pct_clientes_recompra'] = round((ci.Pedidos >= 2).mean(), 4)
seg = ci.groupby('Segmento').agg(clientes=('CodCliente', 'size'), ventas=('VentasBrutas', 'sum'),
                                 recencia_mediana=('RecenciaDias', 'median'))
seg['pct_clientes'] = (seg.clientes / seg.clientes.sum()).round(4)
seg['pct_ventas'] = (seg.ventas / seg.ventas.sum()).round(4)
met['segmentos'] = seg.round(2).to_dict('index')
pa = prod[prod.VentasBrutas > 0]
met['productos_clase_A'] = int((pa.ClaseABC == 'A').sum())
met['pct_productos_clase_A'] = round((pa.ClaseABC == 'A').mean(), 4)
met['top10_productos_netas'] = prod.head(10)[['Producto', 'VentasNetas']].round(0).values.tolist()
pdv = pm[pm.Tipo == 'Devolución'].groupby('CodProducto').Importe.sum().mul(-1)
pvb = pm[pm.Tipo == 'Venta'].groupby('CodProducto').Importe.sum()
td = (pdv / pvb).dropna()
td = td[pvb.reindex(td.index) >= 5000].sort_values(ascending=False)
met['top_tasa_devolucion_productos_ventas>=5000'] = [[prod.set_index('CodProducto').Producto[k], round(x, 4)]
                                                    for k, x in td.head(10).items()]
# Retención por cohorte (trimestres después del alta)
pv = ped[(ped.Tipo == 'Venta') & (ped.CodCliente != 'Sin ID')].merge(cli[['CodCliente', 'Cohorte']], on='CodCliente')
tam = cli[cli.Cohorte != ''].groupby('Cohorte').size()
act = pv.groupby(['Cohorte', 'TrimDesdeAlta']).CodCliente.nunique().unstack()
ret = act.div(tam, axis=0).round(4)
met['retencion_cohortes'] = {c: {int(k): x for k, x in r.dropna().items()} for c, r in ret.iterrows()}
met['tamano_cohortes'] = tam.to_dict()

json.dump({'controles': ctrl, 'metricas': met, 'paises_sin_traduccion': sin_trad},
          open(f'{OUT}/metricas.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
for n, t in [('pedidos', ped), ('ventas_producto_mes', pm), ('dim_producto', prod), ('dim_cliente', cli),
             ('dim_pais', dpais)]:
    print(f'{n}.csv: {len(t):,} filas')
print(json.dumps(ctrl, ensure_ascii=False, indent=1, default=str))
print(json.dumps({k: met[k] for k in met if k not in ('ventas_por_mes', 'retencion_cohortes', 'segmentos')},
                 ensure_ascii=False, indent=1, default=str))
