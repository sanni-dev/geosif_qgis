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
from config import Config

class ErreurLiasseData :

    def __init__(self, db):
        self.db = db
        self.conf = Config()
        self.data = []
        self.dataCsv = []
        self.dataError = []
        self.isExport = False

    def isBureau(self):
        return self.conf.isBureau()


    def setExportCsv(self, bIsExport):
        self.isExport = bIsExport

    def getData(self, idlot, bReturnExist=False):
        aParcelle = self.getListParcelleWithError(idlot, bReturnExist)
        if not aParcelle:
            return self.data

        for data in aParcelle:
            self.addParcelleToError(data)

        if self.isExport:
            return self.dataCsv

        return self.data

    def clear(self):
        self.data = []
        self.dataCsv = []
        self.dataError = []

    def buildWhereIdLot(self, idlot):
        if isinstance(idlot, list):
            strjoin = "','".join(idlot)
            strjoin = " WHERE lp.id_lot IN ('%s')" % strjoin
            return strjoin
        else:
            return " WHERE lp.id_lot = '%s'" % str(idlot)

    def getListParcelleWithError(self, idlot, bReturnExist):
        sql = """
            SELECT dat.id_parcelle, dat.wkt, dat.minx, dat.miny, dat.maxx, dat.maxy, sum(CASE WHEN dat.require THEN 1 ELSE 0 END), sum(CASE WHEN pls.id_liasse is not null THEN 1 ELSE 0 END) as id_pls FROM (
                SELECT p.id as id_parcelle, l.id as id_liasse, l.require, st_astext(p.geom) as wkt,
                        st_xmin(p.geom) as minx, st_xmax(p.geom) as maxx, st_ymin(p.geom) as miny, 
                        st_ymax(p.geom) as maxy  
                FROM parcelle p , liasse l 
                WHERE l.require = true 
            ) as dat 
            LEFT JOIN parcelle_liasse pls ON pls.id_parcelle = dat.id_parcelle 
            LEFT JOIN lot_parcelle lp ON lp.id_parcelle = dat.id_parcelle """

        sql += self.buildWhereIdLot(idlot)

        sql += """
            GROUP BY dat.id_parcelle, dat.wkt, dat.minx, dat.miny, dat.maxx, dat.maxy
            HAVING sum(CASE WHEN dat.require THEN 1 ELSE 0 END) <> sum(CASE WHEN pls.id_liasse is not null THEN 1 ELSE 0 END)
        """

        # if bReturnExist:
        #     sql += " LIMIT 1"

        result = self.db.selectAsArray(sql)
        if not result:
            return False

        aParcelle = []

        for feat in result:
            if feat["minx"] is None:
                boundingBox = False
            else:
                boundingBox = QgsRectangle(feat["minx"],
                             feat["miny"],
                             feat["maxx"],
                             feat["maxy"])

            aParcelle.append({
                "id_parcelle": feat["id_parcelle"],
                "wkt": feat["wkt"],
                "zoombox": boundingBox
            })

        return aParcelle


    def addParcelleToError(self, parcelle):
        self.data.append({
            "parcelle": parcelle['id_parcelle'],
            "zoombox": parcelle['zoombox']
        })

        self.dataCsv.append({
            "parcelle": str(parcelle['id_parcelle'])
        })

        self.dataError.append({
            "parcelle": parcelle['id_parcelle']
        })

    def getDataBureau(self):
        sql = """
            SELECT id, nom as val from bureau 
            ORDER BY val ASC 
        """
        return self.db.selectAsArray(sql)

    def getDataLot(self, idbureau):
        idbureau = str(idbureau) + "%"
        sql = """
            select l.id, l.nom as val FROM lot l
            WHERE id like '%s' ORDER BY val ASC 
        """ % idbureau

        res = self.db.selectAsArray(sql)
        if not res or len(res) == 0:
            return False

        return res

    def getListDetailById(self, idparcelle):

        sql = """
            SELECT dat.id_parcelle, dat.description,
            CASE WHEN dat.require THEN 'Oui' ELSE 'Non' END as obligatoire, 
            CASE WHEN pls.id_liasse is not null THEN 'Non' ELSE 'Oui' END as manquant FROM (
                SELECT p.id as id_parcelle, l.id as id_liasse, l.require, l.description
                        FROM parcelle p , liasse l 
                        WHERE p.id = '%s' 
            ) as dat 
            LEFT JOIN parcelle_liasse pls ON pls.id_parcelle = dat.id_parcelle
        """ % idparcelle

        res = self.db.selectAsArray(sql)
        if not res or len(res) == 0:
            return False

        return res
        
        
