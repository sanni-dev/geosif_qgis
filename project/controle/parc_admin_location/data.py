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

from project.utils.maptools import Maptools
from qgis.utils import iface

class AdminLocationData:
    type_erreur = "Parcelle sortant de la zone administrative"
    fielJsonRegion = "description_du_terrain/region_parcelle"
    fielJsonDistrict = "description_du_terrain/district_parcelle"
    fielJsonCommune = "description_du_terrain/commune_parcelle"
    fielJsonFokotany = "description_du_terrain/fokontany_parcelle"
    fielJsonHameau = "description_du_terrain/hameau_parcelle"
    def __init__(self, db):
        self.db = db
        self.data = []
        self.dataCsv = []
        self.setIsSearchingByLot(False)
        self.setIsSearchingByLocation(False)
        self.setIsSearchingByMap(False)
        self.defaultFieldJsonSearch = self.fielJsonCommune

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

    def buildWhereIdLot(self, idlot):
        if isinstance(idlot, list):
            strjoin = "','".join(idlot)
            strjoin = " WHERE l.id_lot IN ('%s')" % strjoin
            return strjoin
        else:
            return " WHERE l.id_lot = '%s'" % str(idlot)

    def getSqlListeParcelleByLot(self, paramsIds):
        sql = """
        select id_parcelle from lot_parcelle l {0}
        """.format(self.buildWhereIdLot(paramsIds))
        return sql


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

    def getBboxMap(self):
        canvas = iface.mapCanvas()
        return canvas.extent()

    def getParcelleOnMap(self):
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

        return aIdsParcelle

    def get(self, paramsIds, bReturnExist=False):
        self.clear()
        if paramsIds == False :
            return []

        sql = ""
        if self.isSearchingByLot:
            sqlListeParcelle = self.getSqlListeParcelleByLot(paramsIds)
            sql += """ WITH
            list_parcelle AS (
                %s 
            )""" % sqlListeParcelle
        elif self.isSearchingByLocation:
            sqlListeParcelle = self.getSqlListeParcelleByLocation()
            if sqlListeParcelle:
                sql += """ WITH
                list_parcelle AS (
                    %s 
                )""" % sqlListeParcelle
        elif self.isSearchingByMap:
            idsParcelle = self.getParcelleOnMap()

            if idsParcelle == False or len(idsParcelle) == 0:
                self.data = []
                return self.data

            sql += """ WITH
            list_parcelle AS (
                select id as id_parcelle from parcelle where id IN ('%s')  
            )""" % "','".join(str(id_parcelle) for id_parcelle in idsParcelle)

        if sql == "":
            sql += """
                SELECT 
                    false as is_checked, p.id as identifiant, 'parcelle' as table,
                    '%s' as type_erreur, te.libelle as etat, st_astext(p.geom) as geom
                FROM parcelle p 
                INNER JOIN kobo_form_data k ON k.id_parcelle = p.id 
                inner join entite_admin ea ON ea.id = k.json->>'%s' and st_isvalid(ea.geom)
                left join parcelle_controle pc on pc.id_parcelle=p.id
                left join type_etat te on te.id=pc.id_type_etat
                WHERE ea.geom is null or St_intersects(ea.geom, p.geom) = False
            """ % (self.type_erreur, self.defaultFieldJsonSearch)

        else:
            sql += """
                SELECT 
                    false as is_checked, p.id as identifiant, 'parcelle' as table,
                    '%s' as type_erreur, te.libelle as etat, st_astext(p.geom) as geom
                FROM parcelle p 
                INNER JOIN list_parcelle lp ON lp.id_parcelle = p.id 
                INNER JOIN kobo_form_data k ON k.id_parcelle = p.id 
                inner join entite_admin ea ON ea.id = k.json->>'%s' and st_isvalid(ea.geom)
                left join parcelle_controle pc on pc.id_parcelle=p.id
                left join type_etat te on te.id=pc.id_type_etat
                WHERE ea.geom is null or St_intersects(ea.geom, p.geom) = False
            """ % (self.type_erreur, self.defaultFieldJsonSearch)

        if bReturnExist:
            sql += " LIMIT 1"

        # print(sql)

        oDb = self.db

        res = oDb.selectAsArray(sql)
        if res == False or len(res) == 0:
            self.data = []
            return self.data

        for parcelle in res:
            self.data.append(parcelle)

            self.dataCsv.append({
                "Parcelle": parcelle['identifiant']
            })

        return self.data

    def clear(self):
        self.data = []
        self.dataCsv = []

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
