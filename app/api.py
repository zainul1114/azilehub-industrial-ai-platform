import mlflow.pyfunc,pandas as pd
from fastapi import FastAPI,HTTPException
from pydantic import BaseModel
from prometheus_fastapi_instrumentator import Instrumentator
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
app=FastAPI(); Instrumentator().instrument(app).expose(app)
p=TracerProvider(); p.add_span_processor(BatchSpanProcessor(OTLPSpanExporter())); FastAPIInstrumentor.instrument_app(app,tracer_provider=p)
class Sensor(BaseModel):
    temperature:float
    vibration:float
    load:float
    rpm:float
    operating_hours:float
@app.get('/health')
def health(): return {'status':'ok'}
@app.post('/predict/{name}')
def predict(name:str,sensor:Sensor):
    if name not in ['plant-efficiency','energy','asset-health','fault','maintenance']: raise HTTPException(404)
    try: return {'prediction':float(mlflow.pyfunc.load_model(f'models:/{name}@demo').predict(pd.DataFrame([sensor.model_dump()]))[0]),'synthetic':True}
    except Exception as e: raise HTTPException(503,'Model unavailable; run trainer') from e
