"""Reproducible Olist analysis, finite and auditable order/item grains."""
from pathlib import Path
import pandas as pd, numpy as np, sqlite3, json
ROOT=Path(__file__).resolve().parents[1]; DATA=ROOT/'data'; OUT=ROOT/'outputs'; OUT.mkdir(exist_ok=True)
def load(name): return pd.read_csv(DATA/name)
orders=load('olist_orders_dataset.csv'); customers=load('olist_customers_dataset.csv'); items=load('olist_order_items_dataset.csv'); products=load('olist_products_dataset.csv'); trans=load('product_category_name_translation.csv'); payments=load('olist_order_payments_dataset.csv'); reviews=load('olist_order_reviews_dataset.csv')
assert orders.order_id.is_unique and customers.customer_id.is_unique and products.product_id.is_unique
for c in ['order_purchase_timestamp','order_delivered_customer_date','order_estimated_delivery_date']: orders[c]=pd.to_datetime(orders[c],errors='coerce')
orders=orders.merge(customers[['customer_id','customer_unique_id','customer_state']],on='customer_id',validate='many_to_one')
items=items.merge(products[['product_id','product_category_name']],on='product_id',how='left',validate='many_to_one').merge(trans,on='product_category_name',how='left',validate='many_to_one')
items['category']=items.product_category_name_english.fillna(items.product_category_name).fillna('Unknown')
assert not items.duplicated(['order_id','order_item_id']).any()
ig=items.groupby('order_id').agg(gmv=('price','sum'),freight=('freight_value','sum'),units=('order_item_id','size')).reset_index()
pg=payments.groupby('order_id').payment_value.sum().rename('paid').reset_index()
reviews['review_creation_date']=pd.to_datetime(reviews.review_creation_date,errors='coerce')
rg=reviews.sort_values(['review_creation_date','review_id']).drop_duplicates('order_id',keep='last')[['order_id','review_score']]
f=orders.merge(ig,on='order_id',how='left',validate='one_to_one').merge(pg,on='order_id',how='left',validate='one_to_one').merge(rg,on='order_id',how='left',validate='one_to_one')
f['month']=f.order_purchase_timestamp.dt.strftime('%Y-%m'); f['state']=f.customer_state
f['delivered']=f.order_status.eq('delivered')
f['delivery_eligible']=f.delivered & f.order_delivered_customer_date.notna() & f.order_estimated_delivery_date.notna()
f['late']=f.delivery_eligible & (f.order_delivered_customer_date.dt.normalize()>f.order_estimated_delivery_date.dt.normalize())
f['delivery_days']=(f.order_delivered_customer_date-f.order_purchase_timestamp).dt.total_seconds()/86400
f.loc[~f.delivered | f.delivery_days.lt(0),'delivery_days']=np.nan
f['cancelled']=f.order_status.eq('canceled'); f['delivered_gmv']=f.gmv.fillna(0)*f.delivered
f['review_count']=f.review_score.notna().astype(int); f['review_sum']=f.review_score.fillna(0)
f['days_count']=f.delivery_days.notna().astype(int); f['days_sum']=f.delivery_days.fillna(0)
assert len(f)==len(orders)
f['date']=f.order_purchase_timestamp.dt.strftime('%Y-%m-%d')
export=f[['order_id','customer_unique_id','month','date','state','order_status','gmv','freight','paid','units','delivered','delivery_eligible','late','delivery_days','cancelled','delivered_gmv','review_score']]
export.to_csv(OUT/'order_facts.csv',index=False)
a=f.groupby(['month','state']).agg(orders=('order_id','size'),delivered=('delivered','sum'),gmv=('delivered_gmv','sum'),eligible=('delivery_eligible','sum'),late=('late','sum'),cancelled=('cancelled','sum'),days_sum=('days_sum','sum'),days_count=('days_count','sum'),review_sum=('review_sum','sum'),review_count=('review_count','sum')).reset_index()
i=items.merge(f[['order_id','month','state','delivered']],on='order_id',validate='many_to_one'); i=i[i.delivered]
b=i.groupby(['month','state','category']).agg(gmv=('price','sum'),units=('order_item_id','size')).reset_index()
# reconciliation: delivered item value equals delivered order value
assert np.isclose(a.gmv.sum(),b.gmv.sum())
assert a.orders.sum()==len(orders) and (a.late<=a.eligible).all()
a.to_csv(OUT/'monthly_state_kpis.csv',index=False); b.to_csv(OUT/'category_kpis.csv',index=False)
# SQLite SQL examples execute against a clean order-grain and item aggregate.
con=sqlite3.connect(':memory:'); export.to_sql('order_facts',con,index=False); b.to_sql('category_kpis',con,index=False)
sql=(ROOT/'src/analysis.sql').read_text()
sql_results=[]
for statement in sql.split(';'):
 if statement.strip():
  result=pd.read_sql_query(statement,con); sql_results.append(result.to_dict('records'))
(OUT/'sql_results.json').write_text(json.dumps(sql_results,indent=2))
totals={k:float(a[k].sum()) for k in ['orders','delivered','gmv','eligible','late','cancelled','days_sum','days_count','review_sum','review_count']}
totals['late_rate']=totals['late']/totals['eligible']; totals['avg_order_value']=totals['gmv']/totals['delivered']
totals['avg_delivery_days']=totals['days_sum']/totals['days_count']
totals['avg_review']=totals['review_sum']/totals['review_count']
totals['monthly_range']=[a.month.min(),a.month.max()]
(OUT/'metrics.json').write_text(json.dumps(totals,indent=2))
(OUT/'dashboard_data.json').write_text(json.dumps({'monthly':a.round(3).to_dict('records'),'categories':b.round(3).to_dict('records')},separators=(',',':')))
print(json.dumps(totals,indent=2))
