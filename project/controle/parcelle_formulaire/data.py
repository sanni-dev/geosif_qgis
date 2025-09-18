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
from project.utils.db import Db
from project.utils.maptools import Maptools
from config import Config


class ParcelleFormulaireData :
    parc_layer = "parcelle"

    def __init__(self):
        self.config = Config()
        self.db = Db()

    def openLot(self, id_lot):
        Maptools().openLot(id_lot)
    
    def get(self, option, player=None, to_csv=False):
        data = self.getDataParcelle(option, player, to_csv)
        
        return data
        
    def getDataParcelle(self, option, player, to_csv):
        player = self.getLayerParcelle() if not player else player
        
        data = []
        for feat in player.getFeatures():
            # if diff lot selected
            if self.isParcelleLot(option["lot_id"], feat.attribute('id')) == 0: continue

            # not Parcelles sans aucun formulaire
            if option["type"] == "A" and self.hasForm(feat.attribute('id')):
                continue
            # not Parcelles sans formulaire PVRC
            if option["type"] == "B" and self.hasPVRC(feat.attribute('id')):
                continue
            # not Parcelles sans formulaire d’opposition
            if option["type"] == "C" and self.hasOpposition(feat.attribute('id')):
                continue
            # not Parcelles avec formulaire d’opposition
            if option["type"] == "D" and not self.hasOpposition(feat.attribute('id')):
                continue
            
            if to_csv:
                data.append({
                    "Identifiant parcelle": feat.attribute('id'),
                    "Surface": round(feat.geometry().area(), 2)
                })            
            else:
                data.append({
                    "incoherence": option["type"],
                    "parcelle": feat.attribute('id'),
                    "surface": round(feat.geometry().area(), 2),
                    "geom": feat.geometry()
                })
            
        return data

    def isParcelleLot(self, id_lot, id_parcelle):
        if isinstance(id_lot, list):
            id_lot = "','".join(id_lot)

        sql = """
            select count(*) as nb from lot_parcelle where id_lot in ('%s') and id_parcelle='%s'
        """ % (id_lot, id_parcelle)

        return self.db.fetchRow(sql)[0]
        
    def hasForm(self, id_parcelle):
        sql = """ 
            SELECT COUNT(1) as nbr_valid
            FROM kobo_form_data
            WHERE (json->>'{0}' = '{2}') 
            OR (json->>'{0}' = '{2}' AND (json->>'{1}' is null OR length(json->>'{1}') = 0)) 
            OR (json->>'{1}' = '{2}' AND (json->>'{0}' is null OR length(json->>'{0}') = 0)) 
        """.format(self.config.getKoboFieldParID(), self.config.getKoboFieldParIDTxt(), id_parcelle)

        nbr_valid = self.db.fetchRow(sql)[0]

        if nbr_valid != 1:
            return False

        sql = """ 
            SELECT COUNT(1) as nbr_total
            FROM kobo_form_data
            WHERE json->>'{0}' = '{2}' OR json->>'{1}' = '{2}' 
        """.format(self.config.getKoboFieldParID(), self.config.getKoboFieldParIDTxt(), id_parcelle)

        nbr_total = self.db.fetchRow(sql)[0]
        return True if nbr_total == nbr_valid else False
        
    def hasPVRC(self, id_parcelle):
        sql = """
            SELECT 
                count(li.id)
            FROM kobo_form_data li
            INNER JOIN kobo_form_empty lx on lx.id=li.kobo_form_empty_id
            WHERE (li.json->>'{0}' = '{3}' OR li.json->>'{1}' = '{3}')
	        AND lower(lx.title) like '%{2}%'
        """.format(self.config.getKoboFieldParID(), self.config.getKoboFieldParIDTxt(), self.config.getKoboPVRCName(), id_parcelle)
        
        return True if self.db.fetchRow(sql)[0] > 0 else False
        
    def hasOpposition(self, id_parcelle):
        sql = """
            SELECT 
                count(li.id)
            FROM kobo_form_data li
            INNER JOIN kobo_form_empty lx on lx.id=li.kobo_form_empty_id
            WHERE (li.json->>'{0}' = '{3}' OR li.json->>'{1}' = '{3}')
	        AND lower(lx.title) like '%{2}%'
        """.format(self.config.getKoboFieldParID(), self.config.getKoboFieldParIDTxt(), self.config.getKoboOppositionName(),id_parcelle)
        
        return True if self.db.fetchRow(sql)[0] > 0 else False 
        
    def getLayerParcelle(self):
        return Maptools().getLayerFromTable(self.parc_layer)
        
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
        
        
        
        
