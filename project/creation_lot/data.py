 # -*- coding: utf-8 -*-

from project.utils.db import Db
from project.utils.id_lot import IdLot
from config import Config


class DataCreationLot:

    def __init__(self):
        self.db = Db()
        self.config = Config()

    def getListBureau(self):
        sql = """ 
            SELECT id, nom as label 
            FROM bureau 
            WHERE id like (
                SELECT CONCAT(code, '%') 
                FROM sys_code 
                LIMIT 1
            )
            ORDER BY label
        """
        return self.db.selectAsArray(sql)

    def getListLot(self, idBureau):
        if not idBureau:
            return []
        
        sql = """ 
            SELECT id, nom as label 
            FROM lot 
            WHERE id like '{}%'
            ORDER BY label
        """.format(idBureau)

        return self.db.selectAsArray(sql)

    def getNewId(self, idBureau):
        oIdLot = IdLot()
        return oIdLot.get(idBureau)
    
    def isAtelier(self):
        return self.config.isAtelier()
    
    def getCountLotByIdBureau(self, idBureau):
        sql = """ 
            SELECT count(*) as total
            FROM lot 
            WHERE id like '{}%'
        """.format(idBureau)

        res = self.db.fetchRow(sql) 
        return res[0]