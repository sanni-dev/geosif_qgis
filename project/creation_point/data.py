 # -*- coding: utf-8 -*-

from project.utils.db import Db


class DataCreationPoint:

    lstTableNoEdit = ['lot', 'parcelle']

    def __init__(self):
        self.db = Db()

    def getListTableFonctionnelle(self):
        sql = """ 
            SELECT CONCAT(sys_tablename, '::parcellerequired_', CAST(is_idparcelle_required as text)) as id, sys_tablename as label 
            FROM sys_configuration_table 
            WHERE sys_tablename NOT IN ('{}')
            ORDER BY label
        """.format(
            "', '".join(self.lstTableNoEdit)
        )

        return self.db.selectAsArray(sql)

    def getListParcelleByLot(self, idLot):
        if not idLot:
            return []
        
        sql = """ 
            SELECT p.id, p.id as label 
            FROM parcelle p
            INNER JOIN lot_parcelle lp ON lp.id_parcelle = p.id
            WHERE lp.id_lot = '{}'
            ORDER BY label
        """.format(idLot)

        return self.db.selectAsArray(sql)