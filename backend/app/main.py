from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from .core.config import ORIGINS, ART, DATA, ROOT
from .core.errors import error,ok
from .ml.predictor import Predictor
from .rag.retriever import Retriever
from .routers.routes import router
from .repositories.queries import CsvRepository
import logging, json
log=logging.getLogger('kisan')
@asynccontextmanager
async def lifespan(app):
    app.state.predictor=None; app.state.retriever=None; app.state.csv_repository=None; app.state.kaggle_repository=None
    try: app.state.csv_repository=CsvRepository(); app.state.kaggle_repository=CsvRepository(DATA/'kaggle_queries.csv')
    except Exception: log.error("CSV data not ready; check cleaned_queries.csv and kaggle_queries.csv.")
    try: app.state.predictor=Predictor()
    except Exception: log.error('Predictor not ready; build model artifacts.')
    try: app.state.retriever=Retriever()
    except Exception: log.error('Retriever not ready; build retrieval artifacts.')
    yield
app=FastAPI(title='Kisan Rahnuma API',version='7.0.0',lifespan=lifespan,description='CSV/Pandas farmer-adviser chatbot with ML classification and source-grounded guidance. No farmer requests are stored.')
app.add_middleware(CORSMiddleware,allow_origins=ORIGINS,allow_credentials=False,allow_methods=['GET','POST'],allow_headers=['Content-Type'])
@app.middleware('http')
async def limit_size(request,call_next):
    if request.method=='POST':
        length=request.headers.get('content-length','0')
        if length.isdigit() and int(length)>8192: return JSONResponse(error('REQUEST_TOO_LARGE','Request exceeds 8 KB.'),413)
        if len(await request.body())>8192: return JSONResponse(error('REQUEST_TOO_LARGE','Request exceeds 8 KB.'),413)
    return await call_next(request)
@app.exception_handler(RequestValidationError)
async def validation(request,exc):
    fields=', '.join(sorted({str(e['loc'][-1]) for e in exc.errors()}))
    return JSONResponse(error('VALIDATION_ERROR',f'Check input fields: {fields}.'),422)
@app.exception_handler(HTTPException)
async def http_error(request,exc):
    code={422:'VALIDATION_ERROR',429:'RATE_LIMITED',503:'NOT_READY',404:'NOT_FOUND'}.get(exc.status_code,'HTTP_ERROR')
    return JSONResponse(error(code,str(exc.detail)),exc.status_code,headers=exc.headers)
@app.exception_handler(Exception)
async def generic(request,exc):
    log.error('Unhandled server error (%s)',type(exc).__name__)
    return JSONResponse(error('SERVER_ERROR','Unexpected error. Please try again.'),500)
app.include_router(router,prefix='/api/v1')
DIST=ROOT/'frontend/dist'
if (DIST/'assets').exists():
    app.mount('/assets',StaticFiles(directory=DIST/'assets'),name='frontend-assets')
@app.get('/',include_in_schema=False)
@app.get('/explore',include_in_schema=False)
@app.get('/insights',include_in_schema=False)
@app.get('/overview',include_in_schema=False)
@app.get('/predictions',include_in_schema=False)
@app.get('/about',include_in_schema=False)
def root():
    if (DIST/'index.html').exists(): return FileResponse(DIST/'index.html')
    return ok({'message':'Kisan Rahnuma API','docs':'/docs','frontend':'Start Vite at port 5173.'})
