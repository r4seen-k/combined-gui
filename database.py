import sqlite3
import os

from pathlib import Path

class Database:
    def __init__(self, table: str, columns: list[tuple]) -> None:
        self.table = table.strip(" ") 
        self.columns = columns
            
        
    def getType(self, dataType) -> str:
        typesToSql = {"int": "INTEGER", "str": "TEXT", "float": "REAL", "char": "TEXT", "bool": "BOOLEAN"}
        
        if dataType not in typesToSql:
            raise ValueError(f"Unsupported data type: {dataType}")

        return typesToSql[dataType]
        
    def connect(self) -> None:
        appData = Path(os.getenv("LOCALAPPDATA")) / "UtilityDashboard"
        appData.mkdir(parents=True, exist_ok=True)

        self.conn = sqlite3.connect(appData / "GuiDatabase.sqlite")
        self.cursor = self.conn.cursor()
        
        columnsQuery = [f"{name} {self.getType(dataType)}" for name, dataType in self.columns]
        
        query = f"""CREATE TABLE IF NOT EXISTS {self.table} (
            ID INTEGER PRIMARY KEY AUTOINCREMENT,
            {", ".join(columnsQuery)}
            )"""
            
        try:
            self.cursor.execute(query)
            self.conn.commit()
            
        except sqlite3.Error as err:
            raise err
        
    def insert(self, values: tuple) -> None:
        if len(values) != len(self.columns):
            raise ValueError("Incorrect number of values")

        columns = [f"{column}" for column, type in self.columns]        
        placeHolders = ", ".join(["?"] * len(columns))
        
        query = f"INSERT INTO {self.table} ({", ".join(columns)}) VALUES ({placeHolders})"
        
        try:
            self.cursor.execute(query, values)
            self.conn.commit()
            
        except sqlite3.Error as err:
            raise err
        
    def delete(self, column, val) -> None:
        query = f"DELETE FROM {self.table} WHERE ({column} = ?)"
        try:
            self.cursor.execute(query, (val,))
            self.conn.commit()
            
        except sqlite3.Error as err:
            raise err
        
    def read(self, column, value) -> tuple:
        query = f"SELECT * FROM {self.table} WHERE ({column} = ?)"
        try:
            self.cursor.execute(query, (value,))
            return self.cursor.fetchone()
        
        except sqlite3.Error as err:
            raise err
        
    def readAll(self) -> list[tuple]:
        query = f"SELECT * FROM {self.table}"
        try:
            self.cursor.execute(query)
            return self.cursor.fetchall()
        
        except sqlite3.Error as err:
            raise err
        
    def readAllConditional(self, column) -> list[tuple]:
        query = f"SELECT {column} FROM {self.table}"
        try:
            self.cursor.execute(query)
            return self.cursor.fetchall()
        
        except sqlite3.Error as err:
            raise err
    
    def update(self, key, columnToUpdate, value, column) -> None:
        query = f"UPDATE {self.table} SET {columnToUpdate} = ? WHERE ({column} = ?)"
        try:
            self.cursor.execute(query, (value, key))
            self.conn.commit()
            
        except sqlite3.Error as err:
            raise err
        
    def fullUpdate(self, column, values: tuple, key) -> None:
        if len(values) != len(self.columns):
            raise ValueError("Incorrect number of values")
        
        columns = [f"{column}" for column, type in self.columns]
        setClause = ", ".join([f"{col} = ?" for col in columns])
        
        query = f"UPDATE {self.table} SET {setClause} WHERE ({column} = ?)"
        
        try:
            self.cursor.execute(query, (*values, key))
            self.conn.commit()
            
        except sqlite3.Error as err:
            raise err
        
    def drop(self) -> None:
        query = f"DROP TABLE {self.table}"
        try:
            self.cursor.execute(query)
            self.conn.commit()
            
        except sqlite3.Error as err:
            raise err
        
    def getNumberOfVals(self) -> int:
        query = f"SELECT COUNT(*) FROM {self.table}"
        try:
            self.cursor.execute(query)
            return self.cursor.fetchone()[0]
            
        except sqlite3.Error as err:
            raise err
        
    def disconnect(self) -> None:
        self.conn.close()
        