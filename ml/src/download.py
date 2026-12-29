"""Download raw datasets to ignored local files. Requires internet; review source terms first."""
from urllib.request import urlretrieve
from pathlib import Path
import zipfile, shutil
from common import *
RAW.mkdir(parents=True,exist_ok=True)
hf='https://huggingface.co/datasets/AnmolNimmala0/KCC-cleaned-english-dataset/resolve/738ca6fc07497fb40fc9299823cce59c3e0db426/train.parquet'
kg='https://www.kaggle.com/api/v1/datasets/download/daskoushik/farmers-call-query-data-qa'
for url,name in [(hf,'kcc.parquet'),(kg,'kaggle.zip')]:
    path=RAW/name
    if not path.exists(): 
        print('Downloading',name,flush=True); urlretrieve(url,path.with_suffix(path.suffix+'.part')); path.with_suffix(path.suffix+'.part').replace(path)
with zipfile.ZipFile(RAW/'kaggle.zip') as z:
    with z.open('questionsv4.csv') as s, (RAW/'kaggle.csv').open('wb') as t: shutil.copyfileobj(s,t)
print('Datasets downloaded.')
