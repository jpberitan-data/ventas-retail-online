import sys, pandas as pd
fs=sys.argv[1:]
a=[pd.read_excel(f,dtype={'Invoice':str,'StockCode':str}) for f in fs]
print('rangos', [(x.InvoiceDate.min(), x.InvoiceDate.max(), len(x)) for x in a])
ov=pd.merge(a[0][a[0].InvoiceDate>='2010-12-01'], a[1][a[1].InvoiceDate<'2010-12-10'], how='inner')
print('filas en ambas hojas (1-9 dic 2010):', len(a[0][a[0].InvoiceDate>='2010-12-01']), len(a[1][a[1].InvoiceDate<'2010-12-10']))
d=pd.concat(a).drop_duplicates()
d['Invoice']=d.Invoice.astype(str); d['StockCode']=d.StockCode.astype(str).str.strip().str.upper()
d['imp']=d.Quantity*d.Price
ok=d.StockCode.str.match(r'^\d{5}[A-Z]{0,2}$')|d.StockCode.str.startswith('DCGS')|d.StockCode.str.match(r'^SP\d{4}$')
v=d[ok&~d.Invoice.str.startswith(('C','A'))&(d.Price>0)&(d.Quantity>0)]
c=d[ok&d.Invoice.str.startswith('C')&(d.Price>0)&(d.Quantity<0)]
print('ventas brutas', round(v.imp.sum(),2), 'devol', round(-c.imp.sum(),2), 'pedidos', v.Invoice.nunique(), 'clientes', v['Customer ID'].dropna().nunique())
g=v.groupby('Customer ID').imp.sum().sort_values(ascending=False); n=int(-(-len(g)*0.2//1))
print('top20%', round(g.head(n).sum()/g.sum(),4), 'una compra', round((v.groupby('Customer ID').Invoice.nunique()==1).mean(),4))
v=v.assign(m=pd.to_datetime(v.InvoiceDate).dt.to_period('M'))
s=v.groupby('m').imp.sum(); print('sep-nov 2011 / ene-nov 2011', round(s['2011-09':'2011-11'].sum()/s['2011-01':'2011-11'].sum(),4), 'sep-nov 2010 / ene-nov 2010', round(s['2010-09':'2010-11'].sum()/s['2010-01':'2010-11'].sum(),4))
