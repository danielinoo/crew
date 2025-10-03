from pydantic_core import core_schema

class NonEmptyStr(str):
     
    @classmethod
    def __get_pydantic_core_schema__(cls, source_type, handler):
        str_schema = handler(str)
        return core_schema.no_info_after_validator_function(cls.validate, str_schema)
    
    @classmethod
    def validate(cls, value: str) -> str:
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Field must not be empty")
        return value
