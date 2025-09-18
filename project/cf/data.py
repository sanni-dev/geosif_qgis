# -*- coding: utf-8 -*-
import os 
import json 

from PyQt5.QtCore import (
    QDate
)

from project.utils.db import Db
from config import Config


class RegistreData:

    jsonDefaultValues = "print_registre/repository/default_value.json" 
    statusCertifiable = "certifiable"

    def __init__(self):
        self.db = Db()
        self.config = Config()
    
    def isAtelier(self):
        return self.config.isAtelier() 

    # def getDataAtelier(self):
    #     sql = self.buildSqlDataAtelier()
    #     res = self.db.selectAsArray(sql)

    #     if res == False or len(res) == 0:
    #         return []

    #     return res
    
    def getDataAtelier(self):
        sql = """
            SELECT id, nom as val
            FROM entite_admin
            WHERE type = 'region'
            ORDER BY val
        """
        res = self.db.selectAsArray(sql)

        if res == False or len(res) == 0:
            return []

        return res
    
    def buildSqlDataAtelierAT(self):
        return """
            SELECT DISTINCT LEFT (id, 2) as val, LEFT (id, 2) as id 
            FROM bureau
            ORDER BY val
        """ 

    def buildSqlDataAtelierBL(self):
        return """
            SELECT DISTINCT LEFT (code, 2) as val, LEFT (code, 2) as id 
            FROM sys_code
            ORDER BY val
        """  
    
    def buildSqlDataAtelier(self):
        return self.buildSqlDataAtelierAT() if self.isAtelier() else self.buildSqlDataAtelierBL()

    def buildSqlDataBureauAT(self, codeAtelier):
        return """
            SELECT id, nom as val FROM bureau 
            WHERE id LIKE '{}%'
            ORDER BY val   
        """.format(codeAtelier)

    def buildSqlDataBureauBL(self, codeAtelier):
        return """
            SELECT id, nom as val FROM bureau 
            WHERE id = (SELECT code FROM sys_code LIMIT 1)
            ORDER BY val   
        """ 
    
    def buildSqlDataBureau(self, codeAtelier):
        return self.buildSqlDataBureauAT(codeAtelier) if self.isAtelier() else self.buildSqlDataBureauBL(codeAtelier)
    
    # def getDataBureau(self, codeAtelier):
    #     if not codeAtelier:
    #         return []
        
    #     sql = self.buildSqlDataBureau(codeAtelier) 

    #     res = self.db.selectAsArray(sql)

    #     if res == False or len(res) == 0:
    #         return []

    #     return res

    def getDataBureau(self, codeAtelier):
        if not codeAtelier:
            return []
        
        sql = """
            SELECT id, nom as val FROM entite_admin
            WHERE type = 'district' AND decoupage =  '{}'
            ORDER BY val   
        """.format(codeAtelier)

        res = self.db.selectAsArray(sql)

        if res == False or len(res) == 0:
            return []

        return res
    
    # def getDataLot(self, idBureau):
    #     if not idBureau:
    #         return []
        
    #     sql = """
    #         SELECT id, nom as val FROM lot 
    #         WHERE id LIKE '{}%'
    #         ORDER BY val   
    #     """.format(idBureau)

    #     res = self.db.selectAsArray(sql)

    #     if res == False or len(res) == 0:
    #         return []

    #     return res

    def getDataLot(self, idBureau):
        if not idBureau:
            return []
        
        sql = """
            SELECT id, nom as val FROM entite_admin
            WHERE type = 'commune' AND decoupage =  '{}'
            ORDER BY val
        """.format(idBureau)

        res = self.db.selectAsArray(sql)

        if res == False or len(res) == 0:
            return []

        return res
    
    def getRealPath(self, file):
        dirname, filename = os.path.split(os.path.abspath(__file__))
        path = os.path.join(dirname, file)
        return path if os.path.exists(path) else False

    def readJson(self, file):
        path = self.getRealPath(file)
        if not path:
            return False
        
        try:
            file = open(path, "r")
            strData = file.read()
            file.close()

            return json.loads(strData)
        except Exception as e:
            print(e)
            return False

    def getKeyValue(self, dctData, key):
        return dctData[key] if isinstance(dctData, dict) and key in dctData.keys() else False

    def getDefaultValue(self, idCom):
        dctData = self.readJson(self.jsonDefaultValues)
        if not dctData:
            return False

        dctCom = self.getKeyValue(dctData, idCom)
        if not dctCom:
            return False 
        
        dctCom['date_demande'] = QDate(dctCom['date_demande']['year'],  dctCom['date_demande']['month'],  dctCom['date_demande']['day'])
        return dctCom

    def getListParcelle(self, dctFilter):
        filter = self.buildFilterParcelle(dctFilter)
        if not filter:
            return []
        if self.config.getMode() == 'DEV':
            sql = """ 
            SELECT DISTINCT p.id, kfd.id as kobo_form_data_id
            FROM parcelle p
            INNER JOIN lot_parcelle lp ON lp.id_parcelle = p.id
            INNER JOIN lot l ON lp.id_lot = l.id
            INNER JOIN kobo_form_data kfd ON p.id = kfd.id_parcelle
            INNER JOIN kobo_form_empty kfe ON kfe.id = kfd.kobo_form_empty_id
            INNER JOIN kobo_form_data_status kfds ON kfds.id = kfd.kobo_form_data_status_id
			LEFT OUTER JOIN certificat_foncier cf ON cf.id_parcelle = p.id
            WHERE {} 
                AND LOWER(kfe.title) LIKE lower('%{}%') 
                AND geom_cf is not null 
                AND cf.id_parcelle is null 
                ORDER BY id
            """.format(
                filter,
                self.getKoboPVRCName()
            )

        else:
            sql = """ 
                SELECT DISTINCT p.id, kfd.id as kobo_form_data_id
                FROM parcelle p
                INNER JOIN lot_parcelle lp ON lp.id_parcelle = p.id
                INNER JOIN lot l ON lp.id_lot = l.id
                INNER JOIN kobo_form_data kfd ON p.id = kfd.id_parcelle
                INNER JOIN kobo_form_empty kfe ON kfe.id = kfd.kobo_form_empty_id
                INNER JOIN kobo_form_data_status kfds ON kfds.id = kfd.kobo_form_data_status_id
			    LEFT OUTER JOIN certificat_foncier cf ON cf.id_parcelle = p.id
                WHERE {} 
                AND LOWER(kfe.title) LIKE lower('%{}%')
                AND kfds.json->>'value' = '{}' 
                AND geom_cf is not null 
                AND cf.id_parcelle is null 
                ORDER BY id
            """.format(
                filter,
                self.getKoboPVRCName(),
                self.statusCertifiable
            )

        # print("sql list", sql)

        resp = self.db.selectAsArray(sql)
        return resp if resp else []

    def buildFilterParcelle(self, dctFilter):
        idLot = dctFilter['id_lot']
        if not idLot:
            return False
        
        lstFilter = []
        lstFilter.append("kfd.json->>'description_du_terrain/commune_parcelle'='{}'".format(idLot))

        numParcelle = dctFilter['num_parcelle']
        if numParcelle:
            lstFilter.append("p.id LIKE '%{}%'".format(numParcelle))

        return " AND ".join(lstFilter)
    
    def getLastNumRegistreByCommune(self, idCom):
        sql = """ 
            SELECT CAST(substring(numero_cf, 9) as INTEGER) as num 
            FROM certificat_foncier 
            WHERE substring(numero_cf, 1, 4) = '%s' 
            ORDER BY num DESC
            LIMIT 1
        """ % idCom

        resp = self.db.selectAsArray(sql)
        return resp[0]['num'] if resp else 0

    def getKoboPVRCName(self):
        return self.config.getKoboPVRCName()