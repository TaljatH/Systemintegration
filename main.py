from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, List

#FastAPI-app
app = FastAPI(title="Smart Home Hub API")

#------------------
# Pydantic-modeller
#------------------

class DeviceBase(BaseModel):
    # Basmodell för en enhet
    name: str = Field(..., example="Living Room Lamp")
    type: str = Field(..., pattern="^(light|thermostat|smart_plug)$", example="light")
    location: str = Field(..., example="Kitchen")
    is_on: bool = Field(default=False, example=True)   # Basmodell för en enhet. Har namn, typ (ljus, termostat eller smart plug), plats, 
    value: Optional[float] = Field(None, example=75.0) # om den är på/av och ett valfritt värde som t.ex. ljusstyrka eller temperatur.

class DeviceCreate(DeviceBase):
    """Modell för att skapa en ny enhet (utan ID).""" # Modell för att skapa en ny enhet. 
    pass                                              # Ärver alla fält från DeviceBase men har inget ID eftersom det skapas automatiskt.

class Device(DeviceBase):
    id: int                # Enhet med ID, baserad på DeviceBase.

class DeviceUpdate(BaseModel):
    """Modell för PATCH: alla fält är valfria"""
    name: Optional[str] = None
    type: Optional[str] = Field(None, pattern="^(light|thermostat|smart_plug)$")
    location: Optional[str] = None
    is_on: Optional[bool] = None
    value: Optional[float] = None    # Modell för uppdatering där alla fält är valfria, används för delvis ändring (PATCH).

#---------------------
# "Databas" i minnet
#-----------------------

devices: List[Device] = []
next_id = 1  # ID för nästa enhet

#---------------
# CRUD Endpoints
#---------------

@app.post("/devices/", response_model=Device, status_code=201)
def create_device(device: DeviceCreate):
    """Skapa en ny enhet"""
    global next_id
    new_device = Device(id=next_id, **device.model_dump())
    devices.append(new_device)
    next_id += 1      # Skapar en ny enhet med unikt ID, 
    return new_device # sparar den i listan devices och returnerar den skapade enheten.


@app.get("/devices/", response_model=List[Device])
def list_devices():
    """Lista alla enheter"""
    return devices  # Returnerar en lista med alla sparade enheter.


@app.get("/devices/{device_id}", response_model=Device)
def get_device(device_id: int):
    """Hämta en enhet med ID"""
    for d in devices:
        if d.id == device_id:
            return d                                                # Hämtar en enhet med ett specifikt ID. 
    raise HTTPException(status_code=404, detail="Device not found") # Om enheten inte finns returneras ett 404-fel.

@app.put("/devices/{device_id}", response_model=Device)
def update_device(device_id: int, updated: DeviceCreate):
    """Uppdatera en enhet helt"""
    for i, d in enumerate(devices):
        if d.id == device_id:
            new_device = Device(id=device_id, **updated.model_dump())
            devices[i] = new_device
            return new_device                                       # Uppdaterar en hel enhet med ett specifikt ID. 
    raise HTTPException(status_code=404, detail="Device not found") # Om enheten inte finns returneras ett 404-fel.

@app.patch("/devices/{device_id}", response_model=Device)
def partial_update_device(device_id: int, updates: DeviceUpdate):
    """Uppdatera delar av en enhet"""
    for d in devices:
        if d.id == device_id:
            update_data = updates.model_dump(exclude_unset=True)
            updated_device = d.model_copy(update=update_data)       
            devices[devices.index(d)] = updated_device              # Den här funktionen uppdaterar en befintlig enhet delvis (PATCH). 
            return updated_device                                   # Den tar bara de fält som skickas i updates och ändrar dem, medan övriga fält behålls. 
    raise HTTPException(status_code=404, detail="Device not found") # Om enheten med angivet device_id inte finns, returneras ett 404-fel.

@app.delete("/devices/{device_id}", status_code=204)
def delete_device(device_id: int):
    """Ta bort en enhet"""
    for i, d in enumerate(devices):
        if d.id == device_id:
            devices.pop(i)
            return                                                  # Denna kod skapar en DELETE-endpoint som tar ett enhets-ID, 
    raise HTTPException(status_code=404, detail="Device not found") # tar bort enheten från listan om den finns, och returnerar 404 om enheten inte hittas.
