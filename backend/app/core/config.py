from pathlib import Path
import os
from dotenv import load_dotenv
ROOT=Path(__file__).resolve().parents[3]
load_dotenv(ROOT/'.env')
ART=ROOT/'backend/artifacts'; DATA=ROOT/'backend/data'
CROPS=['wheat','rice','cotton']
ORIGINS=os.getenv('ALLOWED_ORIGINS','http://localhost:5173,http://127.0.0.1:5173,http://localhost:4173,http://127.0.0.1:4173').split(',')
