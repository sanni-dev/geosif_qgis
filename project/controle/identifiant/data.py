# -*- coding: utf-8 -*-
"""
/***************************************************************************
 controle_dialog
                                 A QGIS plugin
 GEOSIF
                             -------------------
        begin                : 2021-09-23
        git sha              : $Format:%H$
        copyright            : (C) 2019 by Z-It
        email                : info@z-it.com
 ***************************************************************************/

/***************************************************************************
 *                                                                         *
 *   This program is free software; you can redistribute it and/or modify  *
 *   it under the terms of the GNU General Public License as published by  *
 *   the Free Software Foundation; either version 2 of the License, or     *
 *   (at your option) any later version.                                   *
 *                                                                         *
 ***************************************************************************/
"""

from .parcelle.dataparcelle import DataParcelle
from .formulaire.dataformulaire import DataFormulaire

class IdentifiantData:
    def __init__(self, db):
        self.db = db
        self.data = []
        self.dataCsv = []

    def getListData(self):
        return self.dataCsv

    # idlot is an array
    def setIdLot(self, idlot):
        self.idlot = idlot

    def get(self, option, typeError):
        if option == "parcelle":
            oDt = DataParcelle(self.db)
            oDt.setIdLot(self.idlot)
            data = oDt.getData(typeError)
        elif option == "formulaire":
            oDt = DataFormulaire(self.db)
            oDt.setIdLot(self.idlot)
            data = oDt.getData(typeError)

        if not data:
            return []

        self.dataCsv = oDt.getDataCsv()
        return data

    def getNameCsv(self, option, typeError):
        if option == "parcelle":
            oDt = DataParcelle(self.db)
            nameCsv = oDt.getNameCsv(typeError)
        elif option == "formulaire":
            oDt = DataFormulaire(self.db)
            nameCsv = oDt.getNameCsv(typeError)

        return nameCsv

    def getDataLot(self, idbureau):
        if idbureau is None:
            sql = """
                SELECT l.id, l.nom as val FROM lot l
                WHERE id like (
                    SELECT code||'%' from public.sys_code limit 1
                ) ORDER BY val ASC  
            """
        else:
            idbureau = str(idbureau) + "%"
            sql = """
                select l.id, l.nom as val FROM lot l
                WHERE id like '%s' ORDER BY val ASC 
            """ % idbureau

        res = self.db.selectAsArray(sql)
        if res == False or len(res) == 0:
            return False

        return res

    def getDataBureau(self):
        sql = """
            SELECT id, nom as val from bureau 
            ORDER BY val ASC 
        """
        res = self.db.selectAsArray(sql)
        if res == False or len(res) == 0:
            return False

        return res



