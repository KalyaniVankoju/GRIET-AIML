from pathlib import Path

import pandas as pd  # type: ignore[import-not-found]

#ROOT = Path(__file__).resolve().parent
#DATA_DIR = ROOT / "data" / "roll_25"

#df1 = pd.read_csv(DATA_DIR / "sales.csv")
#df2 = pd.read_csv(DATA_DIR / "products.csv")
df1=pd.read_csv('C:\Users\kalya\OneDrive\Desktop\PROJECTS\Sales_Data_Analysis\data\roll_25\sales.csv')
df2=pd.read_csv('C:\Users\kalya\OneDrive\Desktop\PROJECTS\Sales_Data_Analysis\data\roll_25\products.csv')
units1 = df1.groupby("product_id")['units'].sum()
rows=[]
df=df1.merge(df2,on='product_id',how='left')
validate='many-to-one'

print(units1)
revenue=[]
for _,row in df2.iterrows():
    product_id=row['product_id']
    rev=(units1.loc[product_id])*row['unit_price']
    revenue.append([product_id,rev])
print(revenue)
