# -*- coding: utf-8 -*-
import os
import json

from config import Config
from project.utils.ftp import FTP
from datetime import datetime


class FicheBureau:
    
    debugTable = 'logger_attachment'
    debug = False

    dctTableColumnsType = {
        'integer': ['integer', 'smallint'],
        'numeric': ['double precision'],
        'date': ['date'],
        'boolean': ['boolean']
    }

    tableLoggerInstance = 'logger_instance'
    
    fromProj = '4326'

    ptDistancce = 0.5
    
    debugTable = ''

    def __init__(self, db, dctTablesConfig=None, dctTablesMatchOldNewId=None, tmpDir=None, rootAttachment=None, dctBureau=None):
        self.db = db
        self.dctTablesConfig = dctTablesConfig
        self.dctTablesMatchOldNewId = dctTablesMatchOldNewId
        self.tmpDir = tmpDir
        self.rootAttachment = rootAttachment
        self.dctBureau = dctBureau

        self.config = Config()

        self.matchOldNewId = {}
        self.lstIdsToDelete = {}

        self.toProj = self.config.getSrid()

    def getTableColumnsType(self):
        return self.dctTableColumnsType
    
    def getKoboFormEmptyId(self, fiche_name):
        sql = """
            SELECT
                id
            FROM kobo_form_empty
            WHERE LOWER(UNACCENT(title)) = LOWER(UNACCENT('%s'))
        """ % fiche_name

        return self.db.selectAsArray(sql)
    
    def getListField(self, table):
        sql = """
            SELECT
                COLUMN_NAME, DATA_TYPE
            FROM INFORMATION_SCHEMA.COLUMNS
            WHERE TABLE_SCHEMA = 'public' AND TABLE_NAME = '%s' AND column_name <> '%s' 
        """ % (table, self.config.getGeomCf())

        res = self.db.selectAsArray(sql)
        if not res:
            return False

        dctData = {}

        for data in res:
            dctData[data['column_name']] = data['data_type']
        
        return dctData
        # return self.db.selectAsArray(sql)
    
    def getSysCode(self):
        sql = """
            SELECT 
                code
            FROM sys_code
        """
        res = self.db.selectAsArray(sql)
        return str(res[0]['code'])+'1'
    
    def getIdForKFE(self):
        sql = """
            SELECT 
                id
            FROM kobo_form_empty
        """
        res = self.db.selectAsArray(sql)
        if not res:
            return int(res[-1]['id']) + 1
        else:
            return self.db.getNewId('kobo_form_empty')
        
    def formatValue(self, value, type):
        dctTableColumnsType = self.getTableColumnsType()
        
        if type in dctTableColumnsType['boolean']:
            value = self.db.asBoolTristate(value) 

        elif type in dctTableColumnsType['date']:
            value = self.db.asDate(value)

        elif type in dctTableColumnsType['integer']:
            value = self.db.asInt(value)

        elif type in dctTableColumnsType['numeric']:
            value = self.db.asFloat(value) 
        
        elif type == 'USER-DEFINED':
            pass
        else:
            value = self.db.asString(value)
        
        return value
    
    def returnSqlToCreateKoboFormEmptyandId(self, logger_xform):
        # lstFieldKFE = self.getListField('kobo_form_empty')
        lstValField = []
        lstFields = []
        lstValues = []
        
        # if lstFieldKFE:
        #     for field in lstFieldKFE:
        #         lstValField.append(field['column_name'])

        # print("lstValField: ",lstValField)
        # print(len(lstValField))
        # print("logger_xform: ",logger_xform)

        # if lstValField:
        #     for field in lstValField:
        #         if field in logger_xform.keys():
        #             lstFields.append(field)
        #             lstValues.append(logger_xform[field])

        # print("lstFields: ",lstFields)
        # print(len(lstFields))
        # print("lstValues 1: ",lstValues)
        # print(len(lstValues))

        # new_id_kfe = self.getIdForKFE()
        # print("ID kfe: ",new_id_kfe)
        # if new_id_kfe:
        #     lstValues[0] = new_id_kfe

        # print("lstValues 2: ",lstValues)

        ###################################
        dctColumns = self.getListField('kobo_form_empty')
        # print(dctColumns)

        new_id_kfe = None

        for field, type in dctColumns.items():
            if field in logger_xform.keys():
                value = logger_xform[field]

                if field == 'id':
                    value = self.getIdForKFE()
                    new_id_kfe = value

                lstValues.append(self.formatValue(value, type))
                lstFields.append(field)

        # print("lstFields: ",lstFields)
        # print(len(lstFields))
        # print("lstValues: ",lstValues)
        # print(len(lstValues))

        sql = "INSERT INTO {} ({}) VALUES ({}) ;".format('kobo_form_empty', ", ".join(lstFields), ", ".join(lstValues))
        return sql, new_id_kfe
    

    def createSqlAndReturnId(self, strTable_name, dctData_logger, strPass_id=None, strDir=None):
        dctColumns = self.getListField(strTable_name)
        # print("DCTCOL: ",dctColumns)
        new_id = None
        lstFields = []
        lstValues = []

        for field, type in dctColumns.items():
            if field in dctData_logger.keys():
                value = dctData_logger[field]

                if field == 'id':
                    value = self.db.getNewId(strTable_name)
                    new_id = value

                if field == 'media_file' and strDir is not None:
                    # value = os.path.join(strDir, dctData_logger[field])
                    value = strDir+'/'+dctData_logger[field]

                if value is None:
                    continue

                lstValues.append(self.formatValue(value, type))
                lstFields.append(field)

            if field == 'kobo_form_empty_id' and strPass_id is not None:
                value = strPass_id

                lstValues.append(self.formatValue(value, type))
                lstFields.append(field)

            if field == 'kobo_form_data_id' and strPass_id is not None:
                value = strPass_id

                lstValues.append(self.formatValue(value, type))
                lstFields.append(field)

            
        
        # print("lstFields: ",lstFields)
        # print(len(lstFields))
        # print("lstValues: ",lstValues)
        # print(len(lstValues))

        sql = "INSERT INTO {} ({}) VALUES ({}) ;".format(strTable_name, ", ".join(lstFields), ", ".join(lstValues))
        return sql, new_id
    

    def executeSql(self, sql):
        print("SQL INSERT EXECUTING ....")
        return self.db.query(sql)