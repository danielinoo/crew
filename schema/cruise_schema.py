from enum import Enum
from schema.base_schema import ModelBaseInfo

class TipoCrociera(str, Enum):
    bambini = "Per famiglia e bambini"
    tradizionale = "Luna di miele tradizionale"
    famiglia = "Per famiglia"
    alternativa = "Luna di miele alternativa"

class CruiseSchema(ModelBaseInfo):
    
    def __init__(self, value, date_start, date_end, type_cruise):
        super().__init__(value)
        self.date_start = date_start
        self.date_end = date_end
        #accetta sia 
        # - type_cruise=TipoCrociera.enumValue come type_cruise=TipoCrociera.bambini 
        #sia
        # -type_cruise=string come type_cruise="Per famiglia e bambini"
        #da decidere come glielo passiamo?
        if isinstance(type_cruise, str):
            self.type_cruise = TipoCrociera(type_cruise)
        elif isinstance(type_cruise, TipoCrociera):
            self.type_cruise = type_cruise
        else:
            raise ValueError(f"Invalid type_cruise: {type_cruise}")


