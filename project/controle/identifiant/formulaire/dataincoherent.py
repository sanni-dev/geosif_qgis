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
from config import Config
class DataIncoherent :
    idlot = None
    # typeError c'est le type d'erreur à detecter
    # (incoherence identifiant = incoherent, doublon = doublon, numero manquant = manquant)
    def __init__(self, db):
        self.db = db
        self.data = []
        self.dataCsv = []
        self.dataError = []
        self.conf = Config()

    def setIdLot(self, idlot):
        self.idlot = idlot

    # doit retourner un tableau, si erreur on retourne []
    def getData(self, bReturnExist=False):
        sql = self.buildSql()
        if bReturnExist:
            sql += " LIMIT 1 "

        res = self.db.selectAsArray(sql)

        if not res or len(res) == 0:
            if bReturnExist:
                return False
            else:
                return self.data

        if bReturnExist:
                return True

        for data in res:
            self.addFormulaireToError(data)

        return self.data

    def buildWhereIdLot(self):
        if isinstance(self.idlot, list):
            strjoin = "','".join(self.idlot)
            strjoin = " AND lp.id_lot IN ('%s')" % strjoin
            return strjoin
        else:
            return " AND lp.id_lot = '%s'" % str(self.idlot)

    def buildSql(self):
        sql = """
            SELECT 
                kfd.id, 
                kfe.title as value, 
                kfd.id_parcelle as value_test,
                kfd.id_parcelle as id_string,
                kfd.uuid
            FROM kobo_form_data kfd
            INNER JOIN public.kobo_form_empty kfe ON kfe.id = kfd.kobo_form_empty_id 
            INNER JOIN public.lot_parcelle lp ON kfd.id_parcelle = lp.id_parcelle 
            where lower(kfe.title) like '%{0}%'
        """.format(self.conf.getKoboPVRCName())

        whereLot = self.buildWhereIdLot()
        sql += whereLot
        where = self.buildWhere()
        sql += where + " ORDER BY value "

        return sql

    def buildWhere(self):
        strWhere = " and length(kfd.id_parcelle) <> 14 "
        return strWhere

    def addFormulaireToError(self, data):
        self.data.append({
            "parcelle": "",
            "formulaire": data["value"],
            "surface": "",
            "conflit": "",
            "id": data["id"],
            "uuid": data["uuid"],
            "id_string": data["id_string"],
            "zoombox": None
        })

        self.dataCsv.append({
            "formulaire": data["value"],
            "id": data["id"],
            "uuid": data["uuid"]
        })

        self.dataError.append({
            "entite": "formulaire",
            "ID": data["id"]
        })

    def getDataError(self):
        return self.dataError

    def getDataCsv(self):
        return self.dataCsv

    def getNameCsv(self):
        return "formulaire_incoherent.csv"

    def isExist(self):
        return self.getData(True)