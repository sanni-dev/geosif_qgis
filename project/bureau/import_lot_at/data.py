 # -*- coding: utf-8 -*-

from project.utils.db import Db
from config import Config


class DataImportLotAT:
    
    lstTableNotInSystem = ['lot', 'parcelle']
    
    dctTableColumnsType = {
        'integer': ['integer', 'smallint'],
        'numeric': ['double precision'],
        'date': ['date'],
        'boolean': ['boolean']
    }

    def __init__(self, dctTablesConfig=False):
        self.dctTablesConfig = dctTablesConfig
        self.db = Db() 
        self.config = Config()
        self.srid = self.config.getSrid()
    
    def setAll(self, bAll):
        self.bAll = bAll
    
    def isAll(self):
        return self.bAll
    
    def getCodeApplication(self):
        sql = "SELECT code FROM sys_code LIMIT 1"
        res = self.db.fetchRow(sql)
        return res[0] if res else False

    def getListTableSystem(self):
        sql = """
            SELECT c.column_name as pk, sct.sys_tablename as table
            FROM information_schema.table_constraints tc 
            INNER JOIN information_schema.constraint_column_usage ccu USING (constraint_schema, constraint_name) 
            INNER JOIN information_schema.columns c ON c.table_schema = tc.constraint_schema AND tc.table_name = c.table_name AND ccu.column_name = c.column_name 
            INNER JOIN sys_configuration_table sct ON tc.table_name = sct.sys_tablename
            WHERE constraint_type = 'PRIMARY KEY' 
            AND sct.sys_tablename NOT IN ('{}')
        """.format(
            "', '".join(self.lstTableNotInSystem)
        )

        return self.db.selectAsArray(sql)
    
    def getListTableDynamic(self):
        sql = """
            SELECT sys_tablename FROM
            public.sys_configuration_table
        """
        return self.db.selectAsArray(sql)

    def getConfigByTable(self, table):
        dctData = self.getTablesConfig()
        return dctData[table] if table in dctData else False
    
    def getTablesConfig(self):
        return self.dctTablesConfig
    
    def setTablesConfig(self, dctTablesConfig):
        self.dctTablesConfig = dctTablesConfig
    
    def getIdFieldByTable(self, table):
        dctData = self.getConfigByTable(table)
        return dctData['id_field'] if dctData else False
    
    def save(self, table, lstData):
        dctColumns = self.getColumnsByTable(table)
        if not dctColumns:
            return False 

        sql = ''
        lstUpdatedPrimaryKey = []

        for dctData in lstData:
            dctUpdatedPrimarykey = self.isExist(table, dctData, dctColumns)
            if dctUpdatedPrimarykey is None:
                continue

            if isinstance(dctUpdatedPrimarykey, dict):
                sql += self.buildSqlUpdate(table, dctData, dctColumns)

                lstUpdatedPrimaryKey.append(dctUpdatedPrimarykey)
            else:
                sql += self.buildSqlInsert(table, dctData, dctColumns)
            
        if not sql.strip():
            return (True, lstUpdatedPrimaryKey)

        return (self.db.query(sql), lstUpdatedPrimaryKey)
    
    def createTableHistory(self, table):
        # CREATE SEQUENCE FOR HISTORY IF NOT EXISTS
        sql = """
            CREATE SEQUENCE IF NOT EXISTS historique.sys_id_hist_%s
                INCREMENT 1
                START 1
                MINVALUE 1
                MAXVALUE 9223372036854775807
                CACHE 1;
        """ % table

        # CREATE TABLE FOR HISTORY IF NOT EXISTS
        sql = sql + """
            CREATE TABLE IF NOT EXISTS historique.hist_%s
            (
                id character varying(25) COLLATE pg_catalog."default" NOT NULL DEFAULT historique.getkey('hist_%s'::character varying),
                id_object character varying(25) COLLATE pg_catalog."default" NOT NULL,
                user_name character varying(254) COLLATE pg_catalog."default" NOT NULL,
                created_at timestamp with time zone NOT NULL,
                action character varying(254) COLLATE pg_catalog."default" NOT NULL,
                json_value json NOT NULL,
                geom geometry(MultiLineString,%s),
                version integer NOT NULL,
                CONSTRAINT pk_hist_%s PRIMARY KEY (id)
            )
            TABLESPACE pg_default;
        """ % (table, table, self.srid, table)


        return self.db.query(sql)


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
    
    def isExist(self, table, dctData, dctColumns):
        pk = self.getIdFieldByTable(table)
        if not pk:
            return None

        lstPk = pk.split(';')
        lsWherePk = ['{}={}'.format(primaryKey,  self.formatValue(dctData[primaryKey], dctColumns[primaryKey])) for primaryKey in lstPk]

        sql = """
            SELECT count(*) as total 
            FROM {}
            WHERE {}
        """.format(
            table,
            ' AND '.join(lsWherePk)
        )

        res = self.db.selectAsArray(sql)
        if not res:
            return None
        
        if int(res[0]['total']) == 0:
            return False
        
        dctDataPrimarykey = {}

        for primaryKey in lstPk:
            dctDataPrimarykey[primaryKey] = dctData[primaryKey]
        
        return dctDataPrimarykey
    
    def getDataByKey(self, dctData, key):
        return dctData[key] if isinstance(dctData, dict) and key in dctData else False

    def formatValue(self, value, type):
        dctTableColumnsType = self.getTableColumnsType()
        
        if type in dctTableColumnsType['boolean']:
            value = self.db.asBoolTristate(value) 

        # elif type in dctTableColumnsType['date']:
            # value = self.db.asDate(value)

        elif type in dctTableColumnsType['integer']:
            value = self.db.asInt(value)

        elif type in dctTableColumnsType['numeric']:
            value = self.db.asFloat(value) 

        else:
            value = self.db.asString(value)
        
        return value
    
    def getTableColumnsType(self):
        return self.dctTableColumnsType
    
    def buildSqlUpdate(self, table, dctData, dctColumns):
        if not self.isAll():
            return ''
        
        pk = self.getIdFieldByTable(table)
        lstPk = pk.split(';')
        sql = ''
        lstData = []

        for key, value in dctData.items():
            dataType = self.getDataByKey(dctColumns, key)
            if not dataType:
                continue

            lstData.append('{}={}'.format(
                key, 
                self.formatValue(value, dataType)
            ))

        lsWherePk = ['{}={}'.format(primaryKey,  self.formatValue(dctData[primaryKey], dctColumns[primaryKey])) for primaryKey in lstPk]

        sql += "UPDATE {} SET {} WHERE {} ;".format(
            table,
            ', '.join(lstData),
            ' AND '.join(lsWherePk)
        )
        
        return sql
    
    def buildSqlInsert(self, table, dctData, dctColumns):
        sql = ''
        lstkeys = []
        lstValues = []

        for key, value in dctData.items():
            dataType = self.getDataByKey(dctColumns, key)
            if not dataType:
                continue
            
            lstkeys.append(key)
            lstValues.append(self.formatValue(value, dataType))


        sql += "INSERT INTO {} ({}) VALUES ({}) ;".format(
            table,
            ', '.join(lstkeys),
            ', '.join(lstValues)
        )
        
        return sql