# -*- coding: utf-8 -*-

from project.utils.db import Db


class BarCodeData:

    def __init__(self):
        self.db = Db()
    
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
        sql = """ 
            SELECT id, nom as label 
            FROM lot 
            WHERE id like '{}%'
            ORDER BY label
        """.format(idBureau)

        return self.db.selectAsArray(sql)
    
    def getTotal(self, idLot):
        sql = """ 
            SELECT total 
            FROM barcode 
            WHERE id_lot = '{}'
        """.format(idLot)

        res = self.db.selectAsArray(sql)
        return res[0]['total'] if res else False
    
    def saveTotal(self, idLot, total):
        sql = """ 
            INSERT INTO barcode (
                id_lot, total
            ) VALUES (
                '{}', {}
            )
            ON CONFLICT (id_lot) DO 
            UPDATE SET total = EXCLUDED.total + barcode.total;
        """.format(idLot, total)

        return self.db.query(sql)