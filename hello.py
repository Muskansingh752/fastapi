from fastapi import FastAPI, Path, HTTPException, Query
from fastapi.responses import JSONResponse
import json
from pydantic import BaseModel,Field,computed_field
from typing import Annotated,Literal,Optional
app = FastAPI()

class patient(BaseModel):
    id :Annotated[str,Field(..., description='id of the patient',examples=['P001'])]
    name : Annotated[str,Field(..., description='name of the person', examples=['muskan'])]
    city: Annotated[str,Field(...,description='city name',examples=['delhi'])]
    height_cm: Annotated[float,Field(..., gt=0, description='height in cm')]
    weight_kg: Annotated[float,Field(...,gt =0, description='weight in kg')]
    age:Annotated[int,Field(..., gt=0,lt=120, description=('enter your age'))]
    gender: Annotated[Literal['male','female','other'],Field(..., description='gender of patient')]

    @computed_field
    @property
    def bmi(self)-> float:
        height_m=self.height_cm/100
        bmi = round(self.weight_kg/(height_m**2),2)
        return bmi
    @computed_field
    @property
    def verdict(self)-> str:
        if self.bmi< 18.5:
            return 'Underweight'
        elif self.bmi<25:
            return 'Healthy'
        elif self.bmi<30:
            return 'Healthy'
        else:
            return 'Overweight'
class patientupdate(BaseModel):
    name: Annotated[Optional[str],Field(default=None)]
    city : Annotated[Optional[str],Field(default=None)]
    height_cm: Annotated[Optional[float],Field(default=None,gt=0)]
    weight_kg: Annotated[Optional[float],Field(default=None,gt=0)]
    age: Annotated[Optional[int],Field(default=None,gt=0)]
    gender : Annotated[Optional[Literal['male','female']], Field(default=None)]



def load_data():
    with open("patients.json", "r") as f:
        data = json.load(f)
    return data

def save_data(data):
    with open("patient.json",'w') as f:
        json.dump(data,f)

@app.get("/")
def hello():
    return {"hello"}

@app.get("/patient/{patient_id}")
def view_patient(patient_id: str = Path(..., description="enter the patient_id", examples=["P001"])):
    data = load_data()
    if patient_id in data:
        return data[patient_id]
    raise HTTPException(status_code=404, detail='patient not found')

@app.get('/sort')
def sort_patient(
    sort_by: str = Query(..., description="sort on the basis of height_cm, weight_kg, bmi"), 
    order: str = Query('asc', description="sort in asc or desc order")
):
    valid_fields = ['height_cm', 'weight_kg', 'bmi']

    if sort_by not in valid_fields:
        raise HTTPException(status_code=400, detail=f'invalid field select from {valid_fields}')
    
    if order not in ['asc', 'desc']:
        raise HTTPException(status_code=400, detail='invalid order select between asc and desc')
    
    data = load_data()
    sort_order = True if order == 'desc' else False

    sort_data = sorted(data.values(), key=lambda x: x.get(sort_by, 0), reverse=sort_order)
    return sort_data

@app.post('/create')
def create_patient(patient:patient):
    data =load_data()
    if patient.id in data:
        raise HTTPException(status_code=400, detail='patient already exists')
    data[patient.id]=patient.model_dump(exclude=['id'])

    save_data(data)

    return JSONResponse(status_code=201, content={'message':'patient created successfully'})

@app.put('/edit/{patient_id}')
def update_patient(patient_id:str, patient_update:patientupdate):
    data = load_data()

    if patient_id not in data:
        raise HTTPException(status_code=404 ,detail='patient not found')
    existing_patient_info  = data[patient_id]
    update_patient_info =patient_update.model_dump(exclude_unset=True)

    for key, value in update_patient_info.items():
        existing_patient_info[key]= value
    existing_patient_info['id']= patient_id
    patient_pydantic_obj = patient(**existing_patient_info)

    existing_patient_info =patient_pydantic_obj.model_dump(exclude='id')

    data[patient_id] = existing_patient_info

    save_data(data)  

    return JSONResponse(status_code=200 ,content={'message':'patient updated'}) 

@app.delete('/delete/{patient_id}')
def delete_patient(patient_id:str):
    data=load_data()
    if patient_id not in data:
        raise HTTPException(status_code=404 , detail="patient not found")
    del data[patient_id]
    save_data(data)
    return JSONResponse(status_code=200 , content={"message":"patient_id deleted"})