 # -*- coding: utf-8 -*-

from project.utils.db import Db
import os
import json
from config import Config

class DataExportLot:
    
    lstTableNotInSystem = ['lot', 'parcelle']
    lstTableColumnTypeJson = ['json', 'jsonb']
    list_parcelle_key = "code_barre/parcelle"
    parcelle_key = "code_barre/parcelle/liste/code_id"

    def __init__(self, dctTablesConfig=False):
        self.dctTablesConfig = dctTablesConfig
        self.db = Db()
        self.conf = Config()

    def getListBureau(self):
        sql = """ 
            SELECT CONCAT(id, ':-:', REPLACE(UNACCENT(nom), ' ', '_')) as id, nom as label 
            FROM bureau 
            WHERE id like (
                SELECT CONCAT(code, '%') 
                FROM sys_code 
                LIMIT 1
            )
            ORDER BY label
        """
        return self.db.selectAsArray(sql)
    
    def getLotName(self, id):
        sql = """
            SELECT
                nom
            FROM lot
            WHERE id = '%s'
        """ % id

        res =  self.db.selectAsArray(sql)

        if not res:
            return "Lot_inconnu"
        
        return res[0]['nom']
    
    def getBureauName(self):
        sql = """
            SELECT
                nom
            FROM bureau
            WHERE id LIKE (
                SELECT
                    code
                FROM sys_code
                LIMIT 1
            )
        """

        res =  self.db.selectAsArray(sql)

        if not res:
            return "Bureau_inconnu"
        
        return res[0]['nom']
    

    def getListLot(self, idBureau):
        if not idBureau:
            return []
        
        sql = """ 
            SELECT CONCAT(id, ':-:', REPLACE(UNACCENT(nom), ' ', '_')) as id, nom as label 
            FROM lot 
            WHERE id like '{}%'
            ORDER BY label
        """.format(idBureau)

        return self.db.selectAsArray(sql)
    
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
    
    def getIdKoboFormData(self):
        sql = """
            SELECT 
                id 
            FROM kobo_form_data 
            WHERE kobo_form_data.id_parcelle is null
        """
        return self.db.selectAsArray(sql)
    
    def getListDocAttachement(self, koboformdata_id):
        sql = """
            SELECT DISTINCT 
                kobo_doc_attachment.id, kobo_doc_attachment.kobo_form_data_id, kobo_doc_attachment.media_file, kobo_doc_attachment.mimetype, kobo_doc_attachment.media_file_basename
            FROM kobo_doc_attachment
            WHERE kobo_doc_attachment.kobo_form_data_id = '%s'
        """ % koboformdata_id
        # print("SQL DOCCCCCCC:",sql)
        return self.db.selectAsArray(sql)
    
    def getDataDocAttachment(self):
        lstIdKFD = self.getIdKoboFormData()
        lstDoc = []
        if lstIdKFD:
            for id_kfd in lstIdKFD:
                lst_docs = self.getListDocAttachement(id_kfd['id'])
                if lst_docs:
                    lstDoc.extend(lst_docs)
        
        return lstDoc

    
    def getDataFiche(self):
        sql = """
            SELECT DISTINCT 
                kobo_form_data.id, kobo_form_data.id_parcelle, kobo_form_data.kobo_form_data_status_id, kobo_form_data.kobo_form_empty_id, kobo_form_data.json::text as json, kobo_form_data.xml, kobo_form_data.date_created, kobo_form_data.date_modified, kobo_form_data.deleted_at, kobo_form_data.status, kobo_form_data.uuid, kobo_form_data.geom, kobo_form_data.xml_hash, kobo_form_data.validation_status::text as validation_status, kobo_form_data.is_syncedgo, kobo_form_data.posted_to_kpi, kobo_form_data.controlled
            FROM kobo_form_data
            INNER JOIN kobo_form_empty ON kobo_form_empty.id = kobo_form_data.kobo_form_empty_id
            WHERE kobo_form_data.id_parcelle is null
        """
        return self.db.selectAsArray(sql)
    
    def getDataByTable(self, table):
        dctColumns = self.getColumnsByTable(table)
        if not dctColumns:
            return (False, False)

        sql = self.buildSql(table, dctColumns)
        # print("SQL: ",sql)

        return (
            dctColumns.keys(),
            self.db.selectAsArray(sql)
        )
    
    def buildFields(self, table, dctColumns):
        lstFields = []

        for column, type in dctColumns.items():
            if type in self.lstTableColumnTypeJson:
                field = '{0}.{1}::text as {1}'.format(table, column)
            else:
                field = '{}.{}'.format(table, column)
            
            lstFields.append(field)
        
        return ", ".join(lstFields)

    def buildSql(self, table, dctColumns):
        dctData = self.getConfigByTable(table)
        if not dctData:
            return False
        
        sql = """
            SELECT DISTINCT {0}
            FROM {1}
            {2}
            {3}
        """.format(
            self.buildFields(table, dctColumns),
            table,
            self.buildSqlJoinTable(table),
            self.buildSqlWhere(table)
        )

        return sql
    
    def buildSqlJoinTable(self, table, is_left_join=None):
        dctData = self.getConfigByTable(table)
        if not dctData:
            return ''
        
        if 'foreign_keys_in' not in dctData and 'foreign_keys_to' not in dctData:
            return ''
        
        if is_left_join is not None:
            dctData['is_left_join'] = is_left_join

        if 'is_left_join' in dctData and dctData['is_left_join']:
            strJoin = ' LEFT JOIN '  
            is_left_join = True
        else:
            strJoin = ' INNER JOIN '
            is_left_join = False

        if 'foreign_keys' in dctData:
            dctJoinTable = dctData['foreign_keys_in']
            return '{0} {1} ON {1}.{2} = {3}.{4}'.format(
                strJoin,
                dctJoinTable['table'],
                self.getIdFieldByTable(dctJoinTable['table']),
                table,
                dctJoinTable['fk_field']
            )
        
        if 'foreign_keys_in' in dctData:
            dctJoinTable = dctData['foreign_keys_in']
            return '{0} {1} ON {1}.{2} = {3}.{4} {5}'.format(
                strJoin,
                dctJoinTable['table'],
                self.getIdFieldByTable(dctJoinTable['table']),
                table,
                dctJoinTable['fk_field'],
                self.buildSqlJoinTable(dctJoinTable['table'], is_left_join)
            )

        if 'foreign_keys_to' in dctData:
            dctJoinTable = dctData['foreign_keys_to']
            return '{0} {1} ON {1}.{2} = {3}.{4} {5}'.format(
                strJoin,
                dctJoinTable['table'],
                dctJoinTable['fk_field'],
                table,
                dctData['id_field'],
                self.buildSqlJoinTable(dctJoinTable['table'], is_left_join)
            )
        
        return ''
    
    def getFilter(self, table):
        dctFilter = {
            "lot" : "lot.id='{}'".format(self.getIdLot()),
            "lot_intersects" : "({0}.id_parcelle IS NULL AND ST_Intersects({0}.geom, (SELECT geom FROM lot WHERE lot.id='{1}')))".format(table, self.getIdLot()),
            "bureau_lot" : "id='{}'".format(self.getIdLot()[0:5]),
        }

        return dctFilter
    
    def setIdLot(self, idLot):
        self.idLot = idLot
    
    def getIdLot(self):
        return self.idLot

    def buildSqlWhere(self, table):
        dctData = self.getConfigByTable(table)
        if not dctData or 'where' not in dctData:
            return ''
        
        dctFilter = self.getFilter(table)
        sqlWhere = dctData['where']

        for key, value in dctFilter.items():
            sqlWhere = sqlWhere.replace('[{}]'.format(key), value)
        
        return sqlWhere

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
    
    def getListTableSystem(self):
        sql = """
            SELECT DISTINCT c.column_name as pk, sct.sys_tablename as table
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
    
    def getRootAttachment(self):
        sql = "SELECT media_file FROM kobo_doc_attachment LIMIT 1"
        res = self.db.selectAsArray(sql)
        if not res:
            return False
        
        mediaFile = res[0]['media_file']
        lstMediaFile = mediaFile.split('/')
        return lstMediaFile[0]

    def getFichename(self):
        return "fiche.json"

    def getRealFichePath(self):
        return os.path.join(os.path.dirname(__file__), 'repository', self.getFichename())
    
    def getDctFiche(self):
        realpath = self.getRealFichePath()
        if not os.path.exists(realpath):
            print('file-config-not-found')
            return False
        
        try:
            with open(realpath) as f:
                dctData = json.load(f)
        except Exception as e:
            print(e)
            return False

        return dctData    
    
    def getLstFicheName(self):
        data = self.getDctFiche()
    
        if not data:    
            return False
        else:
            return data['fiches']
        
    def getLstIdKFE(self):
        lstFicheName = self.getLstFicheName()
        lstId = []
        if lstFicheName:
            for fiche in lstFicheName:
                sql = """
                    SELECT DISTINCT
                        id
                    FROM kobo_form_empty
                    WHERE LOWER(UNACCENT(title)) LIKE LOWER('%{}%')
                """.format(fiche)
                res = self.db.selectAsArray(sql)
                if res:
                    lstRes = []
                    for r in res:
                        lstRes.append(r['id'])
                    lstId.append(lstRes)
        
        return lstId
    
    def getListParcelleInJson(self, json):
        lstParcelle = []
       
        if json.items():
            for key, value in json.items():
                if key == self.list_parcelle_key and type(value) is list:
                    for elt in value:
                        if self.parcelle_key in elt:
                            lstParcelle.append(elt[self.parcelle_key])

                                
        # print("JSON FORMAT: ",new_json)
        return lstParcelle
    
    def getListDataFiche(self, isDoc=False):
        lstIdKFE = self.getLstIdKFE()
        # print(lstIdKFE)
        lstParcelles = []
        lstIdKFD = []
        lstData = []
        lstDoc = []
        if lstIdKFE:
            for id_kfe in lstIdKFE:
                sql = """
                    SELECT
                        id,json
                    FROM kobo_form_data
                    WHERE kobo_form_empty_id IN ('{}')
                """.format("', '".join(id_kfe))

                res = self.db.selectAsArray(sql)
                # print("RES: ",res)

                if res:
                    for data in res:
                        id = data['id']
                        lstIdKFD.append(id)

                        json = data['json']
                        lstParcelle = self.getListParcelleInJson(json)

                        if lstParcelle:
                            lstParcelles.append(lstParcelle)

                            sql_lot = """ 
                                SELECT *
                                FROM lot_parcelle 
                                WHERE id_lot = '{}'
                                AND id_parcelle IN ('{}')
                            """.format(self.getIdLot(),"', '".join(lstParcelle))
                            # print("SQLLLLLLLLLLL LOT PARC")
                            # print(sql_lot)

                            rsl = self.db.selectAsArray(sql_lot)

                            if len(rsl) > 0:
                                sql_data = """
                                    SELECT DISTINCT 
                                        kobo_form_data.id, kobo_form_data.id_parcelle, kobo_form_data.kobo_form_data_status_id, kobo_form_data.kobo_form_empty_id, kobo_form_data.json::text as json, kobo_form_data.xml, kobo_form_data.date_created, kobo_form_data.date_modified, kobo_form_data.deleted_at, kobo_form_data.status, kobo_form_data.uuid, kobo_form_data.geom, kobo_form_data.xml_hash, kobo_form_data.validation_status::text as validation_status, kobo_form_data.is_syncedgo, kobo_form_data.posted_to_kpi, kobo_form_data.controlled
                                    FROM kobo_form_data
                                    WHERE kobo_form_data.id = '%s'
                                """ % id

                                lstData.extend(self.db.selectAsArray(sql_data))

                                sql_doc = """
                                    SELECT DISTINCT 
                                        kobo_doc_attachment.id, kobo_doc_attachment.kobo_form_data_id, kobo_doc_attachment.media_file, kobo_doc_attachment.mimetype, kobo_doc_attachment.media_file_basename
                                    FROM kobo_doc_attachment
                                    WHERE kobo_doc_attachment.kobo_form_data_id = '%s'
                                """ % id

                                lstDoc.extend(self.db.selectAsArray(sql_doc))
    
        if isDoc:
            return lstDoc
        else:
            return lstData