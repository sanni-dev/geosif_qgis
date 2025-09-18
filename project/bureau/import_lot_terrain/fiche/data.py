# -*- coding: utf-8 -*-

from config import Config


class DataFiche:

    debugTable = ''
    debug = False

    tableLoggerInstance = 'logger_instance'

    def __init__(self, db, dctTablesConfig=None):
        self.db = db
        self.dctTablesConfig = dctTablesConfig

        self.config = Config()

    def getListFiche(self):
        return self.config.getListFiche()
    
    def getListLoggerXForm(self):
        sql = """
            SELECT
                title
            FROM logger_xform
        """

        return self.db.selectAsArray(sql)
    
    def getLoggerXFormId(self,fiche_name):
        sql = """
            SELECT
                id
            FROM logger_xform
            WHERE LOWER(UNACCENT(title)) = LOWER(UNACCENT('%s'))
        """ % fiche_name

        return self.db.selectAsArray(sql)
    
    def getDataFromLoggerXForm(self,fiche_name):
        sql = """
            SELECT
                *
            FROM logger_xform
            WHERE LOWER(UNACCENT(title)) = LOWER(UNACCENT('%s'))
        """ % fiche_name

        return self.db.selectAsArray(sql)
    
    def getDataFromLoggerInstance(self, fiche_id):
        sql = """
            SELECT
                *
            FROM logger_instance
            WHERE xform_id = '%s'
        """ % fiche_id

        return self.db.selectAsArray(sql)
    
    def getDataFromLoggerAttachment(self, logger_instance_id):
        sql = """
            SELECT
                *
            FROM logger_attachment
            WHERE instance_id = '%s'
        """ % logger_instance_id

        return self.db.selectAsArray(sql)
    
    def isModeDebug(self):
        return self.debug
    
    def isTableLoggerInstance(self, table):
        return self.tableLoggerInstance == table
    
    def deleteData(self, dctData):
        lstTables = list(dctData.keys())
        lstTables.reverse()
        
        if not lstTables:
            return True

        sql = ''

        for table in lstTables:
            for id_field, value in dctData[table].items():
                value = [str(val) for val in value]

                if self.isTableLoggerInstance(table):
                    sql += self.buildSqlUnlinkLoggerInstance(value)

                sql += ' DELETE FROM {} WHERE {} IN ({}) ;'.format(
                    table,
                    id_field,
                    ', '.join(value)
                )
        
        if self.isModeDebug():
            print(sql)
            return True
        
        print("DELETE SQL: ",sql)
    
        return self.db.query(sql)
    
    
    def buildSqlUnlinkLoggerInstance(self, lstIds):
        lstTables = [{
            'table' : 'logger_attachment',
            'fk' : 'instance_id'
        }, {
            'table' : 'logger_instancehistory',
            'fk' : 'xform_instance_id'
        }, {
            'table' : 'viewer_instancemodification',
            'fk' : 'instance_id'
        }, {
            'table' : 'viewer_parsedinstance',
            'fk' : 'instance_id'
        }]

        sql = ""

        for dctTable in lstTables:
            sql += " DELETE FROM {} WHERE {} IN ({}) ; ".format(
                dctTable['table'],
                dctTable['fk'],
                ', '.join(lstIds)
            )

        return sql