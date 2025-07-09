from sqlalchemy import Enum

class DatabaseType (Enum) :
    POSTGRESQL = "postgresql"
    MYSQL = "mysql"
