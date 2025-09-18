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
from project.utils.maptools import Maptools
from qgis.utils import iface

class SuperficieEleveeData :
    type_erreur = "Superficie superieur à 10ha"
    fielJsonRegion = "description_du_terrain/region_parcelle"
    fielJsonDistrict = "description_du_terrain/district_parcelle"
    fielJsonCommune = "description_du_terrain/commune_parcelle"
    fielJsonFokotany = "description_du_terrain/fokontany_parcelle"
    fielJsonHameau = "description_du_terrain/hameau_parcelle"
    def __init__(self, db):
        self.db = db
        self.conf = Config()
        self.data = []
        self.dataCsv = []
        self.dataError = []
        self.isExport = False
        self.setIsSearchingByLot(False)
        self.setIsSearchingByLocation(False)
        self.setIsSearchingByMap(False)
        self.defaultFieldJsonSearch = self.fielJsonCommune

    def isBureau(self):
        return self.conf.isBureau()

    def setIsSearchingByMap(self, bMap):
        self.isSearchingByMap = bMap

    def setIsSearchingByLot(self, bLot):
        self.isSearchingByLot = bLot

    def setIsSearchingByLocation(self, bLocation):
        self.isSearchingByLocation = bLocation

    def setTypeEntity(self, typeentity):
        self.typeentity = typeentity

    def getTypeEntity(self):
        return self.typeentity

    def setIdEntityAdmin(self, identityadmin):
        self.identityadmin = identityadmin

    def getIdEntityAdmin(self):
        return self.identityadmin

    def getSuperficie(self):
        limit_superficie = self.conf.getLimitSuperficie()
        superficie = limit_superficie['superficie']

        if limit_superficie['unite'] == "ha":
            superficie = limit_superficie['superficie'] * 10000
            
        return superficie

    def setExportCsv(self, bIsExport):
        self.isExport = bIsExport

    def getBboxMap(self):
        canvas = iface.mapCanvas()
        return canvas.extent()

    def getListParcelleWithHighAreaOnMap(self, isExist):
        oMaptools = Maptools()
        oLayer = oMaptools.getLayerFromTable("parcelle")

        if not oLayer:
            return False

        bbox = self.getBboxMap()
        oLayer.selectByRect(bbox, 1)
        oFeaturesSelected = oLayer.selectedFeatures()

        if len(oFeaturesSelected) > 0:
            oLayer.removeSelection()

        aIdsParcelle = []
        for feat in oFeaturesSelected:
            aIdsParcelle.append(feat.attribute('id'))

        sql = """ 
            WITH
        list_parcelle AS (
            select id as id_parcelle from parcelle where id IN ('%s')  
        )
        """ % "','".join(str(id_parcelle) for id_parcelle in aIdsParcelle)

        sql += """
            SELECT 
                false as is_checked, p.id as identifiant, 'parcelle' as table,
               '{0}' as type_erreur, te.libelle as etat, st_astext(geom) as geom
            FROM parcelle p 
            INNER JOIN list_parcelle lp ON lp.id_parcelle = p.id 
            left join parcelle_controle pc on pc.id_parcelle=p.id
            left join type_etat te on te.id=pc.id_type_etat
            WHERE (p.json_value->>'superficie')::NUMERIC > {1} 
            OR ST_area(p.geom) > {1}
        """.format(self.type_erreur, self.getSuperficie())

        if isExist:
            sql += " LIMIT 1"

        # print(sql)

        return self.db.selectAsArray(sql)

    def getSqlListeParcelleByLocation(self):
        if self.getTypeEntity() == "region":
            sql = """
            select id_parcelle from kobo_form_data k
            where k.json->>'{0}' = {1}
            """.format(self.fielJsonRegion, self.db.asString(self.getIdEntityAdmin()))
            return sql

        if self.getTypeEntity() == "district":
            sql = """
            select id_parcelle from kobo_form_data k
            where k.json->>'{0}' = {1}
            """.format(self.fielJsonDistrict, self.db.asString(self.getIdEntityAdmin()))
            return sql

        if self.getTypeEntity() == "commune":
            sql = """
            select id_parcelle from kobo_form_data k
            where k.json->>'{0}' = {1}
            """.format(self.fielJsonCommune, self.db.asString(self.getIdEntityAdmin()))
            return sql

        if self.getTypeEntity() == "fokontany":
            sql = """
            select id_parcelle from kobo_form_data k
            where k.json->>'{0}' = {1}
            """.format(self.fielJsonFokotany, self.db.asString(self.getIdEntityAdmin()))
            return sql

        if self.getTypeEntity() == "hameau":
            sql = """
            select id_parcelle from kobo_form_data k
            where k.json->>'{0}' = {1}
            """.format(self.fielJsonHameau, self.db.asString(self.getIdEntityAdmin()))
            return sql
        return False

    def getListParcelleWithHighAreaByLocation(self, isExist):
        sqlListeParcelle = self.getSqlListeParcelleByLocation()
        if not sqlListeParcelle:
            return False
        sql = """ WITH
        list_parcelle AS (
            %s 
        )""" % sqlListeParcelle

        sql += """
            SELECT 
                false as is_checked, p.id as identifiant, 'parcelle' as table,
               '{0}' as type_erreur, te.libelle as etat, st_astext(geom) as geom
            FROM parcelle p 
            INNER JOIN list_parcelle lp ON lp.id_parcelle = p.id 
            left join parcelle_controle pc on pc.id_parcelle=p.id
            left join type_etat te on te.id=pc.id_type_etat
            WHERE (p.json_value->>'superficie')::NUMERIC > {1} 
            OR ST_area(p.geom) > {1}
        """.format(self.type_erreur, self.getSuperficie())

        if isExist:
            sql += " LIMIT 1"

        # print(sql)

        return self.db.selectAsArray(sql)

    def get(self, idlot, bReturnExist=False):
        self.clear()

        aParcelle = False

        if self.isSearchingByLot:
            # Maptools().openLot(idlot)
            aParcelle = self.getListParcelleWithHighArea(idlot, bReturnExist)

        if self.isSearchingByMap:
            aParcelle = self.getListParcelleWithHighAreaOnMap(bReturnExist)

        if self.isSearchingByLocation:
            aParcelle = self.getListParcelleWithHighAreaByLocation(bReturnExist)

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
            strjoin = " AND lp.id_lot IN ('%s')" % strjoin
            return strjoin
        else:
            return " AND lp.id_lot = '%s'" % str(idlot)

    def getListParcelleWithHighArea(self, idlot, bReturnExist):
        sql = """
            SELECT 
               false as is_checked, p.id as identifiant, 'parcelle' as table,
               '{0}' as type_erreur, te.libelle as etat, st_astext(geom) as geom
            FROM parcelle p 
            INNER JOIN lot_parcelle lp ON lp.id_parcelle = p.id 
            left join parcelle_controle pc on pc.id_parcelle=p.id
            left join type_etat te on te.id=pc.id_type_etat
            WHERE (p.json_value->>'superficie')::NUMERIC > {1} 
            OR ST_area(p.geom) > {1} 
        """.format(self.type_erreur, self.getSuperficie())

        sql += self.buildWhereIdLot(idlot)

        if bReturnExist:
            sql += " LIMIT 1"

        return self.db.selectAsArray(sql)


    def addParcelleToError(self, parcelle):
        self.data.append(parcelle)

        self.dataCsv.append({
            "parcelle": str(parcelle['identifiant'])
        })

        self.dataError.append({
            "parcelle": parcelle['identifiant']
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
        
        
