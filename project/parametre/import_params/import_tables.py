# -*- coding: utf-8 -*-

import os
import json

from project.utils.csv import Csv
from project.utils.db import Db
from config import Config


class ImportTables:

    file = 'repository/export_import_parametre/tables.json'
    
    dctTableColumnsType = {
        'integer': ['integer', 'smallint'],
        'numeric': ['double precision'],
        'date': ['date'],
        'boolean': ['boolean']
    }
    
    lstFieldUsedByPostgres = ['table']

    def __init__(self, srcDir):
        self.db = Db()
        self.srcDir = srcDir
        self.config = Config()
    
    def getRealPathFile(self):
        return os.path.join(os.path.dirname(__file__), '..', self.file)
    
    def getList(self):
        pathFile = self.getRealPathFile()
        if not os.path.exists(pathFile):
            print('no-tables-file')
            return []
        
        try:
            with open(pathFile) as f:
                dctData = json.load(f)
        except Exception as e:
            print(e)
            return []

        return dctData['tables']
    
    def launch(self):
        for table in self.getList():
            pathCsv = os.path.join(self.srcDir, '{}.csv'.format(table))
            if not os.path.exists(pathCsv):
                continue
            
            lstData = self.getDataCsv(pathCsv)
            if not lstData:
                continue

            self.saveData(table, lstData)
        
        return True
    
    def getData(self, table):
        sql = "SELECT * FROM {}".format(table)
        return self.db.selectAsArray(sql)

    def getDataCsv(self, pathCsv):
        oCsv = Csv() 
        return oCsv.read(pathCsv)

    def getPrimaryKey(self, table):
        return self.db.getPrimaryKey(table) 

    def saveData(self, table, lstData):
        dctColumns = self.getColumnsByTable(table)
        if not dctColumns:
            return False
        
        pk = self.getPrimaryKey(table)
        if not pk:
            return False
        
        sql = ""

        for dctData in lstData:
            sql += self.buildSql(table, pk, dctColumns, dctData)
        
        return self.db.query(sql)
    
    def buildSql(self, table, pk, dctColumns, dctData):
        lstFields = []
        lstFieldsExcluded = []
        lstValues = []

        for field, value in dctData.items():
            value = self.formatValue(value, dctColumns[field])
            
            if field in self.lstFieldUsedByPostgres:
                field = '"{}"'.format(field)

            lstFields.append(field)
            lstValues.append(value)

            if field == pk:
                continue

            lstFieldsExcluded.append('{0}=EXCLUDED.{0}'.format(field))
        
        sql = """ 
            INSERT INTO {} (
                {}
            ) VALUES (
                {}
            )
            ON CONFLICT ({}) DO 
            UPDATE SET {} ;
        """.format(
            table,
            ', '.join(lstFields),
            ', '.join(lstValues),
            pk,
            ', '.join(lstFieldsExcluded)
        ) 

        return sql

    def formatValue(self, value, type):
        dctTableColumnsType = self.dctTableColumnsType
        
        if type in dctTableColumnsType['boolean']:
            value = self.db.asBoolTristate(value) 

        elif type in dctTableColumnsType['date']:
            value = self.db.asDate(value)

        elif type in dctTableColumnsType['integer']:
            value = self.db.asInt(value)

        elif type in dctTableColumnsType['numeric']:
            value = self.db.asFloat(value) 

        else:
            value = self.db.asString(value)
        
        return value
    

    def getColumnsByTable(self, table):
        sql = """ 
            SELECT column_name as column, data_type as type 
            FROM information_schema.columns 
            WHERE table_name = '{0}' AND column_name <> '{1}' 
        """.format(table, self.config.getGeomCf())

        res = self.db.selectAsArray(sql)
        if not res:
            return False

        dctData = {}

        for data in res:
            dctData[data['column']] = data['type']
        
        return dctData