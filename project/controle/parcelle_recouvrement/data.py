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
from qgis.core import QgsProject
from qgis.utils import iface

from project.utils.db import Db
from project.utils.maptools import Maptools
from config import Config


class ParcelleRecouvrementData :
    parc_layer = "parcelle"
    type_erreur = {
        "A": "Recouvrement avec une autre parcelle",
        "B": "Recouvrement avec une zone d’exclusion"
    }

    def __init__(self):
        self.config = Config()
        self.db = Db()
        self.maptool = Maptools()

    def openLot(self, id_lot):
        self.maptool.openLot(id_lot)
    
    def get(self, option, player=None, to_csv=False):
        data = []
        if "zone" in option.keys():
            if option["zone"] == "admin":
                data = self.getDataEntityAdmin(option)
            elif option["zone"] == "carto":
                data = self.getDataCarto(option)
        else:
            data = self.getDataParcelle(option, player, to_csv)
        
        return data
        
    def getDataParcelle(self, option, player, to_csv):
        player = self.getLayerParcelle() if not player else player
        parcs = self.getParcelleInLot(player, option)
        tables = self.getTableZone()

        data = []
        id_parcs = [p['parcelle'] for p in parcs]
        for parcelle in parcs:
            if option["type"] == "A":
                ids = list(filter(lambda x: x != parcelle['parcelle'], id_parcs))
                result = self.isRecouvParcelle(parcelle['parcelle'], ids)
            else:
                result = self.isRecouvZE(parcelle['parcelle'], tables)

            if result > 0:
                if to_csv:
                    data.append({
                        "Identifiant parcelle": parcelle['parcelle'],
                        "Surface": parcelle['surface']
                    })
                else:
                    data.append({
                        "is_checked": False,
                        "identifiant": parcelle['parcelle'],
                        "type_erreur": self.type_erreur[option["type"]],
                        "etat": self.getEtatParcelle(parcelle['parcelle']),
                        "table": "parcelle",
                        "geom": parcelle['geom']
                    })

        return data

    def getDataEntityAdmin(self, option):
        parcs = self.getParcelleByEntity(option)
        tables = self.getTableZone()
        data = []
        id_parcs = [p['identifiant'] for p in parcs]
        for parcelle in parcs:
            if option["type"] == "A":
                ids = list(filter(lambda x: x != parcelle['identifiant'], id_parcs))
                result = self.isRecouvParcelle(parcelle['identifiant'], ids)
            else:
                result = self.isRecouvZE(parcelle['identifiant'], tables)

            if result > 0:
                data.append({
                    "is_checked": False,
                    "identifiant": parcelle['identifiant'],
                    "type_erreur": self.type_erreur[option["type"]],
                    "etat": parcelle['etat'],
                    "table": "parcelle",
                    "geom": parcelle['geom']
                })

        return data

    def getDataCarto(self, option):
        oLayer = self.maptool.getLayerFromTable(option['table'])

        if not oLayer:
            return []

        bbox = self.getBboxMap()
        oLayer.selectByRect(bbox, 1)
        oFeaturesSelected = oLayer.selectedFeatures()

        if len(oFeaturesSelected) > 0:
            oLayer.removeSelection()

        tables = self.getTableZone()
        data = []
        id_parcs = [p.attribute('id') for p in oFeaturesSelected]
        for feat in oFeaturesSelected:
            id_obj = feat.attribute('id')

            if option["type"] == "A":
                ids = list(filter(lambda x: x != id_obj, id_parcs))
                result = self.isRecouvParcelle(id_obj, ids)
            else:
                result = self.isRecouvZE(id_obj, tables)

            if result > 0:
                data.append({
                    "is_checked": False,
                    "identifiant": id_obj,
                    "type_erreur": self.type_erreur[option["type"]],
                    "etat": self.getEtatParcelle(id_obj),
                    "table": "parcelle",
                    "geom": feat.geometry()
                })

        return data

    def getParcelleByEntity(self, option):
        sql = """
            select
                false as is_checked, p.id as identifiant, 'parcelle' as table,
                '%s' as type_erreur, te.libelle as etat, st_astext(p.geom) as geom
            from parcelle p
            inner join kobo_form_data kfd on kfd.id_parcelle=p.id
            left join parcelle_controle pc on pc.id_parcelle=p.id
            left join type_etat te on te.id=pc.id_type_etat
            where kfd.json->>'%s'='%s'
            and st_isvalid(p.geom) and not st_isempty(p.geom) and p.geom is not null
            order by identifiant
        """ % (self.type_erreur[option["type"]], option["zone_key"], option["zone_value"])

        return self.db.selectAsArray(sql)

    def isParcelleLot(self, id_lot, id_parcelle):
        if isinstance(id_lot, list):
            id_lot = "','".join(id_lot)

        sql = """
            select count(*) as nb from lot_parcelle where id_lot in ('%s') and id_parcelle='%s'
        """ % (id_lot, id_parcelle)

        return self.db.fetchRow(sql)[0]

    def getParcelleInLot(self, player, option):
        data = []
        for parc in player.getFeatures():
            if "is_all_parcs" in option.keys() and option["is_all_parcs"]:
                data.append({
                    "parcelle": parc.attribute('id'),
                    "surface": round(parc.geometry().area(), 2),
                    "geom": parc.geometry()
                })
            elif not option["is_all_parcs"] and self.isParcelleLot(option["lot_id"], parc.attribute('id')) > 0:
                data.append({
                    "parcelle": parc.attribute('id'),
                    "surface": round(parc.geometry().area(), 2),
                    "geom": parc.geometry()
                })

        return data

    def isRecouvParcelle(self, id_parcelle, all_parcs):
        sql = """
            select
                count(id) as nb
            from
            parcelle
            where 
            ST_Intersects(
                (
                    select ST_Buffer(geom, -%s) from parcelle where id='%s' 
                ),geom
            ) 
            and id in ('%s')
        """ % (self.getBuffer(), id_parcelle, "','".join(all_parcs))

        res = self.db.fetchRow(sql)

        return int(res[0]) if res else 0

    def isRecouvZE(self, id_parcelle, tables):
        nb = 0
        for table in tables:
            sql = """
                select
                    count(id) as nb
                from
                %s
                where 
                ST_Intersects(
                    (
                        select ST_Buffer(geom, -%s) from parcelle where id='%s' 
                    ),geom
                )
            """ % (table, self.getBuffer(), id_parcelle)

            res = self.db.fetchRow(sql)

            if res:
                nb += int(res[0])

        return nb
        
    def getLayerParcelle(self):
        return self.maptool.getLayerFromTable(self.parc_layer)
        
    def getTableZone(self):
        table = []
        root = QgsProject.instance().layerTreeRoot()
        group = root.findGroup(self.config.getGroupNameZE())

        if group:
            for tree_layer in group.findLayers():
                table.append(self.maptool.getTableFromLayer(tree_layer.layer()))

        return table
        
    def getDataBureau(self):
        sql = """
            select 
                id, nom as val
            from bureau
            where 1=1
            order by val asc
        """

        return self.db.selectAsArray(sql)

    def getDataLot(self, id_bureau):
        where = "1=1"
        if id_bureau:
            where += " and substring(id, 0, 6)='%s'" % id_bureau

        sql = """
            select
                id, nom as val
            from lot
            where %s
            order by val asc
        """ % where

        return self.db.selectAsArray(sql)

    def getBuffer(self):
        return float(self.config.getControleBuffer().replace(",", "."))

    def getEtatParcelle(self, id_parcelle):
        sql = """
            select
                te.libelle
            from parcelle_controle pc
            inner join type_etat te on te.id=pc.id_type_etat
            where pc.id_parcelle='%s'
        """ % id_parcelle

        res = self.db.fetchRow(sql)

        return res[0] if res else None

    def getBboxMap(self):
        canvas = iface.mapCanvas()
        return canvas.extent()
        
