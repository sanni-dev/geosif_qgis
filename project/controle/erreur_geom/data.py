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

from config import Config
from project.utils.maptools import Maptools

class ErreurGeomData :
    type_erreur = {
        "A": "Parcelles sans géométrie",
        "B": "Parcelles croisées",
        "C": "Points sans géométrie",
        "D": "Voisin sans géométrie"
    }

    def __init__(self, db):
        self.db = db
        self.conf = Config()
        self.map = Maptools()

    def isBureau(self):
        return self.conf.isBureau()

    def getLayerPoint(self):
        layer = self.map.getLayerFromTable("point_construction")
        return layer

    def getLayerVoisin(self):
        layer = self.map.getLayerFromTable("voisin")
        return layer

    def getLayerParcelle(self):
        layer = self.map.getLayerFromTable("parcelle")
        return layer

    def get(self, option, player=None, to_csv=False):
        if "zone" in option.keys():
            if option["zone"] == "admin":
                return self.getDataEntityAdmin(option)
            elif option["zone"] == "carto":
                return self.getDataCarto(option)

        if player:
            layer = player
        else:
            if option["type"] == 'C':
                layer = self.getLayerPoint()
            elif option["type"] == 'D':
                layer = self.getLayerVoisin()
            else:
                layer = self.getLayerParcelle()

        if not layer:
            return []

        data = []
        for feat in layer.getFeatures():
            id_obj = feat.attribute('id')
            # if diff lot selected
            if option["type"] == "A" and feat.geometry().isEmpty():
                if to_csv:
                    data.append({
                        "Identifiant": id_obj
                    })            
                else:
                    data.append({
                        "is_checked": False,
                        "identifiant": id_obj,
                        "type_erreur": self.type_erreur[option["type"]],
                        "etat": self.getEtatParcelle(id_obj),
                        "table": "parcelle",
                        "geom": None
                    })
            if option["type"] == "B" and not feat.geometry().isGeosValid() and not feat.geometry().isEmpty():
                if to_csv:
                    data.append({
                        "Identifiant": id_obj
                    })            
                else:
                    data.append({
                        "is_checked": False,
                        "identifiant": id_obj,
                        "type_erreur": self.type_erreur[option["type"]],
                        "etat": self.getEtatParcelle(id_obj),
                        "table": "parcelle",
                        "geom": feat.geometry()
                    })
            if option["type"] == "C" and feat.geometry().isEmpty():
                if to_csv:
                    data.append({
                        "Identifiant": id_obj
                    })            
                else:
                    data.append({
                        "is_checked": False,
                        "identifiant": id_obj,
                        "type_erreur": self.type_erreur[option["type"]],
                        "etat": self.getEtatParcelle(id_obj),
                        "table": "point_construction",
                        "geom": None
                    })
            if option["type"] == "D" and feat.geometry().isEmpty():
                if to_csv:
                    data.append({
                        "Identifiant": id_obj
                    })
                else:
                    data.append({
                        "is_checked": False,
                        "identifiant": id_obj,
                        "type_erreur": self.type_erreur[option["type"]],
                        "etat": self.getEtatParcelle(id_obj),
                        "table": "voisin",
                        "geom": None
                    })
        
        return data

    def getDataEntityAdmin(self, option):
        sql = ""
        if option["type"] == "A":
            sql = """
                select
                    false as is_checked, p.id as identifiant, 'parcelle' as table,
                    '%s' as type_erreur, te.libelle as etat, null as geom
                from parcelle p
                inner join kobo_form_data kfd on kfd.id_parcelle=p.id
                left join parcelle_controle pc on pc.id_parcelle=p.id
                left join type_etat te on te.id=pc.id_type_etat
                where kfd.json->>'%s'='%s' and (st_isempty(p.geom) or p.geom is null)
                order by identifiant
            """ % (self.type_erreur[option["type"]], option["zone_key"], option["zone_value"])
        elif option["type"] == "B":
            sql = """
                select
                    false as is_checked, p.id as identifiant, 'parcelle' as table,
                    '%s' as type_erreur, te.libelle as etat, st_astext(p.geom) as geom
                from parcelle p
                inner join kobo_form_data kfd on kfd.id_parcelle=p.id
                left join parcelle_controle pc on pc.id_parcelle=p.id
                left join type_etat te on te.id=pc.id_type_etat
                where kfd.json->>'%s'='%s' and not st_isvalid(p.geom)
                order by identifiant
            """ % (self.type_erreur[option["type"]], option["zone_key"], option["zone_value"])
        elif option["type"] == "C":
            sql = """
                select
                    false as is_checked, ps.id as identifiant, 'point_construction' as table,
                    '%s' as type_erreur, null as etat, null as geom
                from point_construction ps
                inner join parcelle p on p.id=ps.id_parcelle
                inner join kobo_form_data kfd on kfd.id_parcelle=p.id
                left join parcelle_controle pc on pc.id_parcelle=p.id
                left join type_etat te on te.id=pc.id_type_etat
                where kfd.json->>'%s'='%s' and (st_isempty(ps.geom) or ps.geom is null)
                order by identifiant
            """ % (self.type_erreur[option["type"]], option["zone_key"], option["zone_value"])
        elif option["type"] == "D":
            sql = """
                select
                    false as is_checked, ps.id as identifiant, 'voisin' as table,
                    '%s' as type_erreur, null as etat, null as geom
                from voisin ps
                inner join parcelle p on p.id=ps.id_parcelle
                inner join kobo_form_data kfd on kfd.id_parcelle=p.id
                left join parcelle_controle pc on pc.id_parcelle=p.id
                left join type_etat te on te.id=pc.id_type_etat
                where kfd.json->>'%s'='%s' and (st_isempty(ps.geom) or ps.geom is null)
                order by identifiant
            """ % (self.type_erreur[option["type"]], option["zone_key"], option["zone_value"])

        return self.db.selectAsArray(sql)

    def getDataCarto(self, option):
        oLayer = self.map.getLayerFromTable(option['table'])

        if not oLayer:
            return []

        bbox = self.getBboxMap()
        oLayer.selectByRect(bbox, 1)
        oFeaturesSelected = oLayer.selectedFeatures()

        if len(oFeaturesSelected) > 0:
            oLayer.removeSelection()

        data = []
        for feat in oFeaturesSelected:
            id_obj = feat.attribute('id')
            if option["type"] in ["A", "C", "D"] and feat.geometry().isEmpty():
                data.append({
                    "is_checked": False,
                    "identifiant": id_obj,
                    "table": option['table'],
                    "type_erreur": self.type_erreur[option["type"]],
                    "etat": self.getEtatParcelle(id_obj) if option["type"] == "A" else None,
                    "geom": None
                })
            elif option["type"] == "B" and not feat.geometry().isGeosValid() and not feat.geometry().isEmpty():
                data.append({
                    "is_checked": False,
                    "identifiant": id_obj,
                    "table": option['table'],
                    "type_erreur": self.type_erreur[option["type"]],
                    "etat": self.getEtatParcelle(id_obj),
                    "geom": feat.geometry()
                })

        return data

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

    def getBboxMap(self):
        canvas = iface.mapCanvas()
        return canvas.extent()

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
        
