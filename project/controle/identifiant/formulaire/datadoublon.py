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

class DataDoublon :
    idlot = None
    # typeError c'est le type d'erreur à detecter
    # (incoherence identifiant = incoherent, doublon = doublon, numero manquant = manquant)
    def __init__(self, db):
        self.db = db
        self.data = []
        self.dataCsv = []
        self.dataError = []

    def setUseSourceOrg(self, bUse=False):
        self.usesourceOgr = bUse

    def setSourceOgr(self, sourceOgr):
        self.sourceOgr = sourceOgr

    def setIdLot(self, idlot):
        self.idlot = idlot

    # doit retourner un tableau, si erreur on retourne []
    def getData(self, bReturnExist=False):
        sql = self.buildSql()

        # if bReturnExist :
        #     sql += " LIMIT 1 "

        res = self.db.selectAsArray(sql)

        if res == False or len(res) == 0:
            if bReturnExist:
                return False
            else :
                return self.data

        if bReturnExist:
                return True

        for data in res:
            self.addFormulaireToError(data)

        return self.data

    def buildWhereIdLot(self):
        if isinstance(self.idlot, list):
            strjoin = "','".join(self.idlot)
            strjoin = " WHERE lp.id_lot IN ('%s')" % strjoin
            return strjoin
        else:
            return " WHERE lp.id_lot = '%s'" % str(self.idlot)

    def buildSql(self):
        sql = """
        SELECT 
                kfe.title as value, 
                kfd.id_parcelle as id, 
                kfe.id as idform, 
                count(kfd.id_parcelle) as total
            FROM kobo_form_data kfd
            INNER JOIN public.kobo_form_empty kfe ON kfe.id = kfd.kobo_form_empty_id 
            INNER JOIN public.lot_parcelle lp ON kfd.id_parcelle = lp.id_parcelle """

        whereLot = self.buildWhereIdLot()
        sql += whereLot

        sql += """ 
			GROUP BY kfe.title, kfd.id_parcelle, kfe.id
			HAVING count(kfd.id_parcelle) > 1
			ORDER BY value
        """

        return sql

    def addFormulaireToError(self, data):
        self.data.append({
            "parcelle": data["id"],
            "formulaire": data["value"],
            "surface": "",
            "conflit": "",
            "doublon": "",
            "id": data["idform"],
            "zoombox": None
        })

        self.dataCsv.append({
            "id": data["idform"],
            "formulaire": data["value"],
            "parcelle": data["id"]
        })

        self.dataError.append({
            "entite": "formulaire",
            "id": data["idform"],
            "formulaire": data["value"],
            "parcelle": data["id"]
        })

    def getDataError(self):
        return self.dataError

    def getDataCsv(self):
        return self.dataCsv

    def getNameCsv(self):
        return "formulaire_doublon.csv"

    def isExist(self):
        return self.getData(True)
    
    def getListDetailById(self, idform, idparcelle):
        sql = """ 
            SELECT 
                kfe.title as title, 
                kfd.id_parcelle as idparcelle, 
                kfd.id as id
            FROM kobo_form_data kfd
            INNER JOIN public.kobo_form_empty kfe ON kfe.id = kfd.kobo_form_empty_id 
            where kfd.id_parcelle = '{0}' and kfe.id = '{1}'
			ORDER BY title
        """.format(
            idparcelle,
            idform
        )

        res = self.db.selectAsArray(sql)
        if res == False or len(res) == 0:
            return []

        return res