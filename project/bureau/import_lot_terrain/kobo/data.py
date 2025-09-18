# -*- coding: utf-8 -*-

from config import Config


class DataKobo:

    debugTable = ''
    debug = False

    tableLoggerInstance = 'logger_instance'

    def __init__(self, db, dctTablesConfig=None):
        self.db = db
        self.dctTablesConfig = dctTablesConfig

        self.config = Config()
    
    def getTablesConfig(self):
        return self.dctTablesConfig

    def isTableInDebug(self, table):
        return self.debugTable == table

    def isModeDebug(self):
        return self.debug
    
    def get(self, table, idBureau, bTotal=False):
        sql = self.buildSql(table, idBureau, bTotal)

        if self.isModeDebug() and self.isTableInDebug(table):
            print(sql)

        return self.db.selectAsArray(sql)     

    def buildSql(self, table, idBureau, bTotal):
        sql = """
            SELECT {}
            FROM {}
            {}
            {}
        """.format(
            self.buildFields(table, bTotal),
            table,
            self.buildSqlJoinTable(table),
            self.buildSqlWhere(table, idBureau)
        )

        return sql
    
    def buildFields(self, table, bTotal):
        if bTotal:
            return 'count(*) as total'
        
        dctDatatbl = self.getConfigByTable(table)

        lstFields = ['{}.*'.format(table)]

        if 'select_fields' in dctDatatbl and isinstance(dctDatatbl['select_fields'], list) and dctDatatbl['select_fields']:
            lstSelectFields = dctDatatbl['select_fields']
            lstSelectFields = [self.buildSqlSelectIdParcelle() if field == '[id_parcelle]' else field for field in lstSelectFields]
            lstFields.extend(lstSelectFields)

        return ", ".join(lstFields)

    def buildSqlJoinTable(self, table):
        dctData = self.getConfigByTable(table)
        
        if 'join_tables' not in dctData:
            return ''
        
        return ' INNER JOIN {}'.format(
            ' INNER JOIN '.join(dctData['join_tables'])
        )
    
    def getConfigByTable(self, table):
        dctData = self.getTablesConfig()
        return dctData[table] if table in dctData else False
    
    def buildSqlWhere(self, table, idBureau):
        dctData = self.getConfigByTable(table)
        if 'where' not in dctData:
            return ''
        
        dctFilter = self.getFilter(idBureau)
        sqlWhere = dctData['where']

        for key, value in dctFilter.items():
            sqlWhere = sqlWhere.replace('[{}]'.format(key), value)
        
        return sqlWhere
    
    def getFilter(self, idBureau):
        # "parcelle" : self.buildSqlWhereIdParcelle(idBureau),
        # "logger_xform_by_parcelle" : """
        #     logger_xform.id IN (
        #         SELECT DISTINCT xform_id FROM 
        #         logger_instance 
        #         WHERE {}
        #     )
        # """.format(
        #     self.buildSqlWhereIdParcelle(idBureau),
        # )

        dctFilter = {
            "logger_xform_by_bureau" : """
                logger_xform.id IN (
                    SELECT DISTINCT xform_id FROM 
                    logger_instance 
                    WHERE {}
                )
            """.format(
                self.buildSqlWherePartOfIdParcelle(1, 5, idBureau)
            ),
            "bureau" : self.buildSqlWherePartOfIdParcelle(1, 5, idBureau),
        }

        return dctFilter
    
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

    def getListFieldsParcelleInJson(self):
        return self.config.getListFieldsParcelleInJsonDataKobo()
    
    def buildSqlWherePartOfIdParcelle(self, start, end, value):
        lstWhere = []

        for field in self.getListFieldsParcelleInJson():
            lstWhere.append(
                "substring(logger_instance.json::json->>'{}', {}, {}) = '{}'".format(
                    field,
                    start,
                    end,
                    value
                )
            ) 

        return ' OR '.join(lstWhere)
    
    def buildSqlWhereIdParcelle(self, lstIdParcelle):
        lstWhere = []

        for field in self.getListFieldsParcelleInJson():
            lstWhere.append(
                "logger_instance.json::json->>'{}' IN ('{}')".format(field, "', '".join(lstIdParcelle))
            ) 

        return ' OR '.join(lstWhere)

    def buildSqlSelectLot(self):
        lstFields = self.getListFieldsParcelleInJson()
        countFields = len(lstFields) 
        lasIndice = countFields - 1

        lstCase = []

        for i in range(countFields):
            value = "substring(logger_instance.json::json->>'{}', 1, 9)".format(lstFields[i])

            if i == lasIndice:
                lstCase.append(
                    "ELSE {}".format(value)
                )
            else:
                lstCase.append(
                    "WHEN logger_instance.json::json->>'{}' IS NOT NULL THEN {}".format(
                        lstFields[i],
                        value
                    )
                )

        sqlSelect = "CASE {} END as id_lot".format(
            ' '.join(lstCase)
        )
        return sqlSelect

    def buildSqlSelectIdParcelle(self):
        lstFields = self.getListFieldsParcelleInJson()
        countFields = len(lstFields) 
        lasIndice = countFields - 1

        lstCase = []

        for i in range(countFields):
            value = "logger_instance.json::json->>'{}'".format(lstFields[i])

            if i == lasIndice:
                lstCase.append(
                    "ELSE {}".format(value)
                )
            else:
                lstCase.append(
                    "WHEN logger_instance.json::json->>'{}' IS NOT NULL THEN {}".format(
                        lstFields[i],
                        value
                    )
                )

        sqlSelect = "CASE {} END as id_parcelle".format(
            ' '.join(lstCase)
        )
        return sqlSelect
    
    def getListIdLotByCode(self, code):
        sql = """ 
            SELECT DISTINCT {}
            FROM logger_instance 
            WHERE {}
        """.format(
            self.buildSqlSelectLot(),
            self.buildSqlWherePartOfIdParcelle(1, 5, code)
        )

        return self.db.selectAsArray(sql)

    def getResumeByLot(self):
        sql = """ 
            SELECT 
                count(*) as total,
				logger_xform.json::json->>'title' as title,
				logger_xform.id as logger_xform_id
            FROM logger_instance 
            INNER JOIN logger_xform ON logger_xform.id = logger_instance.xform_id
            WHERE {}
            GROUP BY logger_xform.id
        """.format(
            self.buildSqlWherePartOfIdParcelle(1, 9, self.idLot)
        )

        return self.db.selectAsArray(sql)
    
    def getRootAttachment(self):
        sql = "SELECT media_file FROM logger_attachment LIMIT 1"
        res = self.db.selectAsArray(sql)
        if not res:
            return False
        
        mediaFile = res[0]['media_file']
        lstMediaFile = mediaFile.split('/')
        return lstMediaFile[0]

    def getResume(self, idBureau):
        sql = """ 
            SELECT 
                count(*) as total,
				logger_xform.json::json->>'title' as title,
				logger_xform.id as logger_xform_id
            FROM logger_instance 
            INNER JOIN logger_xform ON logger_xform.id = logger_instance.xform_id
            WHERE {}
            GROUP BY logger_xform.id
        """.format(
            self.buildSqlWherePartOfIdParcelle(1, 5, idBureau)
        )

        return self.db.selectAsArray(sql) 