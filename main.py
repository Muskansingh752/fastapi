from pydantic import BaseModel,Field,field_validator,EmailStr,model_validator,computed_field
from typing import List , Dict,Optional,Annotated

class Address(BaseModel):
    city : str
    state : str
    pin : int

class patient(BaseModel):
    name : str=Field(max_length=50)
    age:  int=Field(gt=0,lt=120)
    weight : Annotated[float,Field(gt=0,strict=True)]
    married : bool
    height : float
    email  : EmailStr
    allergies :Optional[list[str]] =None   
    contact_details: Dict[str,str]
    address : Address

    @field_validator('email')
    @classmethod
    def email_validator(cls,value):
        valid_domain =['hdfc.com','icici.com']
        #abc@gmail.com
        domain_name = value.split('@')[-1]
        if domain_name in valid_domain:
            return value
        else:
            raise ValueError('not a valid domain')
        
    @field_validator('name')
    @classmethod
    def transform_name(cls,value):
        return  value.upper()
    
    @model_validator(mode='after')
    def validate_emergency_number_contact(cls,model):
        if model.age>60 and 'emergency' not in model.contact_details:
            raise ValueError('they need emergency contact')
        return model
    
    @computed_field
    @property
    def calculate_bmi(self)-> float:
        bmi = round(self.weight/(self.height**2),2)
        return bmi




def insert_data(patient:patient):
    print(patient.name)
    print(patient.age)
    print(patient.weight)
    print(patient.married)
    print(patient.allergies)
    print(patient.contact_details)
    print(patient.height)
    print("bmi",patient.calculate_bmi )
    print(patient.address)
    print(patient.address.city)

    print("data inserted")

def update_data(patient:patient):
    print(patient.name)
    print(patient.age)
    print("data_update")

address_dic={'city':'new Delhi','state':'delhi','pin':110032}
address1=Address(**address_dic)

patient_info= {
    'name':'muskan',
    'age' : 80,
    'weight': 55.4,
    'married' :False,
    'height' : 1.72,
    'allergies' : ['pollen','dust'],
    'contact_details': {'phone_no':'83292243324','emergency':'4533532434'},
    'email' : 'muskan@icici.com',
    'address':address1

}

patient1= patient(**patient_info)
insert_data(patient1)
