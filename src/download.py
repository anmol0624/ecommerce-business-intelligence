from pathlib import Path
import urllib.request,zipfile,tempfile
root=Path(__file__).resolve().parents[1]; data=root/'data'; data.mkdir(exist_ok=True)
url='https://www.kaggle.com/api/v1/datasets/download/olistbr/brazilian-ecommerce'
with tempfile.TemporaryDirectory() as temp:
 p=Path(temp)/'olist.zip'; urllib.request.urlretrieve(url,p)
 with zipfile.ZipFile(p) as z:
  for name in z.namelist():
   if name.endswith('.csv') and 'geolocation' not in name:
    (data/Path(name).name).write_bytes(z.read(name))
print('Downloaded Olist data.')
