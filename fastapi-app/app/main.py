import uvicorn
import os
from typing import Union, Optional
from fastapi import FastAPI, Request
from fastapi import HTTPException
import psycopg2
from pymongo import MongoClient
from fastapi.middleware.cors import CORSMiddleware
import base64
import requests
import  dbConfig 
import serviceMongoOrion
import urbanMovility
import serviceOrionSettings
from confluent_kafka import Producer,Consumer, KafkaError
import json

from sqlalchemy import create_engine

MONGO_URI = os.getenv("MONGO_URI", "mongodb://mongo:27017/")
MONGO_DB = os.getenv("MONGO_DB", "orion")

app = FastAPI()

# Orígenes permitidos via env (coma-separados). Nada de "*" en prod.
def _parse_origins(raw: str) -> list[str]:
    return [o.strip() for o in raw.split(",") if o.strip()]

origins = _parse_origins(os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:89"))

producer = Producer({
    "bootstrap.servers": os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:9092")
})

consumer = Consumer({
    'bootstrap.servers': os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:9092"),
    'group.id': 'postgres-consumer',
    'auto.offset.reset': 'earliest'
})


engine = create_engine(
    f"postgresql://{os.getenv('POSTGRES_USER', 'fiware')}:{os.getenv('POSTGRES_PASSWORD', 'changeme')}"
    f"@{os.getenv('POSTGRES_HOST', 'timescale')}:{os.getenv('POSTGRES_PORT', '5432')}"
    f"/{os.getenv('POSTGRES_DB', 'pamplona')}"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)


### FUNCION PARA CONVERTIR ENTIDADES NGSI A FORMATO PLANO
def ngsi_to_flat(entity,fiware_service,fiware_servicepath):

    flat = {
        "entityid": entity["id"],
        "entitytype": entity["type"],
        "fiware_service": fiware_service,
        "fiware_servicepath": fiware_servicepath
    }

    for key, value in entity.items():

        if key in ["id", "type"]:
            continue

        if (
            isinstance(value, dict)
            and "value" in value
        ):
            flat[key] = value["value"]

    print(f"Flat entity: {json.dumps(flat)}")
    return flat

################ KAFKA NOTIFICATION ENDPOINT ####################
@app.post("/notify")
async def notify(request: Request):
    fiware_service = request.headers.get("fiware-service")
    print(f"Fiware Service: {fiware_service}")
    fiware_servicepath = request.headers.get("fiware-servicepath")
    print(f"Fiware Service Path: {fiware_servicepath}")

    payload = await request.json()
    print(f"Payload received: {json.dumps(payload)}")

    for entity in payload["data"]:
        flat = ngsi_to_flat(entity, fiware_service, fiware_servicepath)
        producer.produce(
            topic=fiware_service + "_" + flat["entitytype"],
            value=json.dumps(flat).encode("utf-8"),
            key=flat["entityid"]
        )
    producer.flush()
    return {"status": "ok"}

############## KAFKA NOTIFICATION ENDPOINT ####################

@app.get("/")
def read_root():
    return {"Hello": "World"}

@app.get("/db-status-postgis")
def db_status():
    try:
        conn = psycopg2.connect(**dbConfig.DB_POSTGIS_CONFIG)
        conn.close()
        return {"status": "PostGIS is connected"}
    except Exception as e:
        return {"status": f"Failed to connect: {e}"}
    
@app.get("/db-status-mongo")
async def db_status():
    try:
        print('Conectando a Mongo')
        client = MongoClient(dbConfig.DB_MONGO_CONFIG)
        databases = client.list_database_names()
        for db in databases: 
            if db.startswith("orion"):
                return f"Mongo is connected - {db.upper()} found"
    except Exception as e:
        return {"status": f"Failed to connect: {e}"}
    
@app.get("/getOrionServices")
def getOrionServices():
    print(f"Obteniendo servicios Orion")
    results = serviceMongoOrion.getOrionServices()
    return results

@app.get("/getOrionServicesWithServicePath/{service}")
def getOrionServicesWithServicePath(servicie: Optional[str] = ''):
    print(f"getOrionServicesWithServicePath")
    if servicie=='':
        return []
    results=serviceMongoOrion.getOrionServicesWithServicePath(servicie)
    return results

@app.post("/setOrionService/{service}")
def setOrionService(service):
    print(f"Creacion servicio {service} en orion")
    if service==[]:
        raise HTTPException(status_code=404, detail="No se encontraron resultados de subservicios de Orion") 
    results = serviceMongoOrion.setOrionService(service)
    if results:
        return results
    else:
        raise HTTPException(status_code=404, detail="No se creo el servicio {service}") 

@app.get("/getOrionServicesPath/")
@app.get("/getOrionServicesPath/{service}")
def getOrionServicesPath(service: Optional[str] = ''):
    print(f"Obteniendo servicios Orion")
    if service=='':
        return []
    results = serviceMongoOrion.getServiceServicePath(service)
    if results:
        return results
    else:
        raise HTTPException(status_code=404, detail="No se encontraron resultados de subservicios de Orion") 

@app.get("/busPositions/")
def BusPoitions():
    print(f"Obteniendo posiciones de urbanMovility")
    results = urbanMovility.getBusPositions()
    if results:
        return results
    else:
        raise HTTPException(status_code=404, detail="No se encontraron posiciones de urbanMovility")

# ORION WEB SETTINGS
@app.get("/getOrionWebSettings")
def getOrionWebSettings():
    print(f"Obteniendo configuracion web de orion")
    results = serviceOrionSettings.getOrionWebSettings()
    if results:
        return results
    else:
        raise HTTPException(status_code=404, detail="No se encontraron configuraciones web de Orion")

@app.get("/setOrionWebSettings/{data}")
def setOrionWebSettings(data: str):
    print(f"Obteniendo configuracion web de orion")
    results = serviceOrionSettings.setOrionWebSettings(data)
    if results:
        return results
    else:
        raise HTTPException(status_code=404, detail="No se encontraron configuraciones web de Orion")


if __name__ == "__main__":
    uvicorn.run(app, host="localhost", port=8001)