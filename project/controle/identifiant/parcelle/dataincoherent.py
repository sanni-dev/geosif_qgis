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

from qgis.core import (
    QgsRectangle
)

class DataIncoherent :
    db = None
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

    def buildWhereIdLot(self):
        if isinstance(self.idlot, list):
            strjoin = "','".join(self.idlot)
            strjoin = " WHERE lp.id_lot IN ('%s')" % strjoin
            return strjoin
        else:
            return " WHERE lp.id_lot = '%s'" % str(self.idlot)

    # doit retourner un tableau, si erreur on retourne []
    def getListParcelle(self):

        sql = """
            SELECT id as code, st_astext(p.geom) as wkt,
            st_xmin(p.geom) as minx, st_xmax(p.geom) as maxx, st_ymin(p.geom) as miny, st_ymax(p.geom) as maxy 
            FROM parcelle p
            LEFT JOIN lot_parcelle lp ON lp.id_parcelle = p.id 
        """

        if self.idlot is not None:
            sql += self.buildWhereIdLot()

        res = self.db.selectAsArray(sql)
        if res == False or len(res) == 0:
            return False

        aParcelle = []

        for feat in res:
            if feat["minx"] is None:
                boundingBox = False
            else:
                boundingBox = QgsRectangle(feat["minx"],
                             feat["miny"],
                             feat["maxx"],
                             feat["maxy"])

            aParcelle.append({
                "code_test" : feat["code"],
                "code" : feat["code"],
                "wkt" : feat["wkt"],
                "zoombox": boundingBox
            })

        return aParcelle

    def addParcelleToError(self, parcelle):
        self.data.append({
            "parcelle": parcelle['code'],
            "formulaire": "",
            "zoombox": parcelle['zoombox'],
            "id": ""
        })

        self.dataCsv.append({
            "parcelle": parcelle['code']
        })

        self.dataError.append({
            "entite": "parcelle",
            "ID": parcelle['code']
        })

    def getData(self, bReturnExist=False):
        aParcelle = self.getListParcelle()
        if not aParcelle:
            return self.data

        for data in aParcelle:
            if not self.isMatchCode(data["code"]):
                if bReturnExist: # test existence d'erreur
                    return True
                self.addParcelleToError(data)

        return self.data

    def isMatchCode(self, parcelle):
        if len(parcelle) != 14:
            return False
        return True

    def getDataError(self):
        return self.dataError

    def getDataCsv(self):
        return self.dataCsv

    def getNameCsv(self):
        return "parcelle_incoherent.csv"

    def isExist(self):
        return self.getData(True)