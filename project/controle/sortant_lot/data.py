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

from qgis.utils import iface
from qgis.core import (
    QgsRectangle
)
from config import Config
from project.utils.maptools import Maptools

class SortantLotData:
    type_erreur = "Parcelle sortant du lot"

    def __init__(self, db):
        self.db = db
        self.config = Config()
        self.maptool = Maptools()

        self.data = []
        self.dataCsv = []

    def buildWhereIdLot(self, idlot):
        if isinstance(idlot, list):
            strjoin = "','".join(idlot)
            strjoin = " WHERE l.id IN ('%s')" % strjoin
            return strjoin
        else:
            return " WHERE l.id = '%s'" % str(idlot)

    def get(self, idlot, bReturnExist=False):
        if idlot == False :
            return []

        sql = """
            select p.id , st_xmin(p.geom) as minx, st_xmax(p.geom) as maxx, 
            st_ymin(p.geom) as miny, st_ymax(p.geom) as maxy 
            FROM lot l 
            INNER JOIN lot_parcelle lp ON lp.id_lot = l.id 
            INNER JOIN parcelle p ON p.id = lp.id_parcelle
        """
        sql += self.buildWhereIdLot(idlot)
        sql += """
            AND st_contains(l.geom, p.geom) = false
        """

        # if bReturnExist:
        #     sql += " LIMIT 1"

        oDb = self.db

        res = oDb.selectAsArray(sql)
        if res == False or len(res) == 0:
            self.data = []
            return self.data

        for parcelle in res:
            boundingBox = QgsRectangle(parcelle["minx"],
                                       parcelle["miny"],
                                       parcelle["maxx"],
                                       parcelle["maxy"])

            self.data.append({
                "parcelle": parcelle['id'],
                "geom": boundingBox
            })

            self.dataCsv.append({
                "Parcelle": parcelle['id']
            })

        return self.data

    def getBy(self, option):
        data = []
        if option["zone"] == "lot":
            sql = """
                select 
                    false as is_checked, p.id as identifiant, 'parcelle' as table,
                    '%s' as type_erreur, te.libelle as etat, st_astext(p.geom) as geom
                FROM lot l 
                INNER JOIN lot_parcelle lp ON lp.id_lot = l.id 
                INNER JOIN parcelle p ON p.id = lp.id_parcelle  and not st_isempty(p.geom)
                left join parcelle_controle pc on pc.id_parcelle=p.id
                left join type_etat te on te.id=pc.id_type_etat
                where l.id in ('%s') AND st_contains(st_buffer(l.geom, %s), p.geom) = false
                order by identifiant
            """ % (self.type_erreur, "','".join(option["lot_id"]), self.getBuffer())

            data = self.db.selectAsArray(sql)
        elif option["zone"] == "admin":
            sql = """
                select 
                    false as is_checked, p.id as identifiant, 'parcelle' as table,
                    '%s' as type_erreur, te.libelle as etat, st_astext(p.geom) as geom
                from parcelle p
                inner join lot_parcelle lp on lp.id_parcelle = p.id 
                inner join lot l on l.id = lp.id_lot
                inner join kobo_form_data kfd on kfd.id_parcelle=p.id
                left join parcelle_controle pc on pc.id_parcelle=p.id
                left join type_etat te on te.id=pc.id_type_etat
                where kfd.json->>'%s'='%s' and st_contains(st_buffer(l.geom, %s), p.geom) = false 
                and not st_isempty(p.geom)
                order by identifiant
            """ % (self.type_erreur, option["zone_key"], option["zone_value"], self.getBuffer())

            data = self.db.selectAsArray(sql)
        elif option["zone"] == "carto":
            parcs = self.getParcelleOnMap(option["table"])

            sql = """
                select 
                    false as is_checked, p.id as identifiant, 'parcelle' as table,
                    '%s' as type_erreur, te.libelle as etat, st_astext(p.geom) as geom
                from parcelle p
                inner join lot_parcelle lp on lp.id_parcelle = p.id 
                inner join lot l on l.id = lp.id_lot
                left join parcelle_controle pc on pc.id_parcelle=p.id
                left join type_etat te on te.id=pc.id_type_etat
                where p.id in ('%s') and st_contains(st_buffer(l.geom, %s), p.geom) = false 
                and st_isvalid(p.geom)  and not st_isempty(p.geom)
                order by identifiant
            """ % (self.type_erreur, "','".join(parcs), self.getBuffer())

            data = self.db.selectAsArray(sql)

        return data

    def getParcelleOnMap(self, table):
        oLayer = self.maptool.getLayerFromTable(table)

        if not oLayer:
            return []

        bbox = self.getBboxMap()
        oLayer.selectByRect(bbox, 1)
        oFeaturesSelected = oLayer.selectedFeatures()

        if len(oFeaturesSelected) > 0:
            oLayer.removeSelection()

        return [p.attribute('id') for p in oFeaturesSelected]

    def getListData(self):
        return self.dataCsv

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
            select 
                id, nom as val
            from bureau
            where 1=1
            order by val asc
        """
        return self.db.selectAsArray(sql)

    def getBboxMap(self):
        canvas = iface.mapCanvas()
        return canvas.extent()

    def getBuffer(self):
        return float(self.config.getControleBuffer().replace(",", "."))
