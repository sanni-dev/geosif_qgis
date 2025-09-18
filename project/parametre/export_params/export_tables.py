# -*- coding: utf-8 -*-

import os
import json

from project.utils.csv import Csv
from project.utils.db import Db
from config import Config


class ExportTables:

    file = 'repository/export_import_parametre/tables.json'
    
    lstTableColumnTypeJson = ['json', 'jsonb']
    lstFieldUsedByPostgres = ['table']

    def __init__(self, destDir):
        self.db = Db()
        self.destDir = destDir
        self.conf = Config()
    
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
            dctColumns = self.getColumnsByTable(table)
            if not dctColumns:
                continue

            lstData = self.getData(table, dctColumns)
            if not lstData:
                continue

            self.writeInCsv(table, lstData) 
        
        return True
    
    def getData(self, table, dctColumns):
        sql = "SELECT {} FROM {}".format(
            self.buildFields(dctColumns),
            table
        )
        return self.db.selectAsArray(sql)

    def writeInCsv(self, table, lstData):
        oCsv = Csv()
        return oCsv.write(os.path.join(self.destDir, '{}.csv'.format(table)), lstData[0].keys(), lstData) 

    def getColumnsByTable(self, table):
        sql = """ 
            SELECT column_name as column, data_type as type 
            FROM information_schema.columns 
            WHERE table_name = '{0}' AND column_name <> '{1}'
        """.format(table, self.conf.getGeomCf())

        res = self.db.selectAsArray(sql)
        if not res:
            return False

        dctData = {}

        for data in res:
            dctData[data['column']] = data['type']
        
        return dctData
    
    def buildFields(self, dctColumns):
        lstFields = []

        for field, type in dctColumns.items():
            if type in self.lstTableColumnTypeJson:
                field = '{0}::text as {0}'.format(field)
            elif field in self.lstFieldUsedByPostgres:
                field = '"{}"'.format(field)

            lstFields.append(field)
        
        return ", ".join(lstFields)