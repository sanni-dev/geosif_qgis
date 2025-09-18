# -*- coding: utf-8 -*-
"""
/***************************************************************************
 GeoSif
                                 A QGIS plugin
 Collecte de données parcellaire
                              -------------------
        begin                : 2023-02-27
        git sha              : $Format:%H$
        copyright            : (C) 2023 by GEOFIT
        email                : geosif@geofit.fr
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
import os
import json

from qgis.utils import iface
from qgis.core import QgsRectangle, QgsGeometry, Qgis
from qgis.gui import QgsHighlight, QgsMapCanvas
from qgis.PyQt.QtCore import QSettings
from qgis.PyQt.QtGui import QColor


class CreateLotDb:
    default_ref = 3
    table_parcelle = "parcelle"
    objectHighlight = []
    list_parcelle_key = "code_barre/parcelle"
    parcelle_key = "code_barre/parcelle/liste/code_id"
    parcelle_key_txt = "code_barre/parcelle/liste/code_id_txt"
    fiche_key = "fiche_presence/photographie/fiche"

    def __init__(self):
        self.db = Db()
        self.maptools = Maptools()
        self.config = Config()

        self.srid = self.config.getSrid()

    def getDataBureau(self):
        sql = """
            select 
                id, nom as val
            from bureau
            where 1=1
            order by val asc
        """

        return self.db.selectAsArray(sql)
    
    def getListFiches(self):
        return self.config.getListFiches()
    
    def getListFicheExist(self):
        lstFiche = []
        if self.getListFiches():
            filePath = os.path.join(self.config.getDirConfig(), 'list_fiche.txt')
            with open(filePath) as f:
                for line in f:
                    line = line.replace('\n','')
                    line = line.replace(',','')
                    lstFiche.append(line)

        return lstFiche
    
    def getIdFromDB(self, fiche_name):
       sql = """
            SELECT DISTINCT
                id
            FROM kobo_form_empty
            WHERE LOWER(UNACCENT(title)) LIKE LOWER('%{}%')
        """.format(fiche_name) 
       
       return self.db.selectAsArray(sql)
    
    def getListIdFiche(self):
        lstIds = []
        # lstFiches = self.getListFicheExist()

        data = self.getDataFicheJson()
        # print("dddda ",data)
    
        if not data:    
            return False
        else:
            lstFiches = data['fiches']
            for fiche in lstFiches:
                res = self.getIdFromDB(fiche)
                if res:
                    lstIds.append(res[0]['id'])

        return lstIds
    
    def getJsonFilename(self):
        return "fiche.json"

    def getRealPathJson(self):
        return os.path.join(os.path.dirname(__file__), 'repository', self.getJsonFilename())
    
    def getDataFicheJson(self):
        realpath = self.getRealPathJson()
        # print("rela ",realpath)
        if not os.path.exists(realpath):
            print('file-config-not-found')
            return False
        
        try:
            with open(realpath) as f:
                dctData = json.load(f)
        except Exception as e:
            print(e)
            return False

        return dctData
    
    def getDataFiche(self, params):
        lstIdFiche = self.getListIdFiche()
        if lstIdFiche:
            value = ["'{}'".format(val) for val in lstIdFiche]
            # print(value)
            sql = """
                SELECT
                    distinct kf.id
                FROM kobo_form_data kf
                WHERE kf.kobo_form_empty_id IN ({})
            """.format(', '.join(value))

            if "not_in" in params.keys() and len(params['not_in']) > 0:
                sql += " and kf.id not in ('%s')" % "', '".join(params['not_in'])

            # print("SQL: ",sql)

            sql_total = "SELECT count(*) as ct FROM (%s) as tbl" % sql
            total = self.db.fetchRow(sql_total)
            # print("TOTAL: ",total)
            res = {
                "data": self.db.selectAsArray(sql),
                "total": int(total[0])
            }
            return res
        
        return {
            "data": lstIdFiche,
            "total": 0
        }


    def getDataPDispo(self, params, is_all=False):
        sql = """
            select 
                distinct p.id 
            from 
            parcelle p
            inner join lot_parcelle lp on lp.id_parcelle=p.id
            inner join lot l on l.id=lp.id_lot
            where 1=1
        """

        if "not_in" in params.keys() and len(params['not_in']) > 0:
            sql += " and p.id not in ('%s')" % "', '".join(params['not_in'])

        if "filter" in params.keys() and len(params['filter']) > 0:
            sql += self.buildSqlFilter(params['filter'])

        sql += " order by p.id asc"

        sql_total = "SELECT count(*) as ct FROM (%s) as tbl" % sql
        total = self.db.fetchRow(sql_total)

        if "limit" in params.keys() and not is_all:
            sql += " LIMIT %s " % params["limit"]

        if "start" in params.keys() and not is_all:
            sql += " OFFSET %s " % params["start"]

        res = {
            "data": self.db.selectAsArray(sql),
            "total": int(total[0])
        }

        return res

    def getListReference(self):
        sql = """
            select
                id_reference as id, libelle
            from
            sys_lst_reference
            where 1=1
            order by libelle
        """

        return self.db.selectAsArray(sql)

    def getListLot(self):
        sql = """
            select
                id, nom as libelle
            from
            lot
            where 1=1
            order by libelle
        """

        return self.db.selectAsArray(sql)

    def buildSqlFilter(self, filter):
        sql = ""
        for f, v in filter.items():
            sql += " and %s %s %s" % (f, v['operand'], v['value'])

        return sql

    def asString(self, val):
        return self.db.asString(val)

    def getIdLot(self, bureau_code):
        if Config().isBureau():
            sql = "select get_new_id_lot()"
        else:
            sql = "select get_new_id_lot('%s')" % bureau_code

        return self.db.fetchRow(sql)[0]

    def createLot(self, data, nom_lot, bureau_code):
        id_parcelle_in = "','".join(data)
        id_lot = self.getIdLot(bureau_code)

        sql = """
            insert into lot (id, nom, id_reference, geom) (
                select
                    '%s' as id, %s as nom, '%s' as id_reference, st_multi(st_setsrid(st_extent(geom), %s)) as geom
                from
                parcelle
                where id in 
                ('%s')
            ); 
        """ % (id_lot, self.asString(nom_lot), self.default_ref, self.srid, id_parcelle_in)

        for id_parcelle in data:
            sql += """
                insert into lot_parcelle (id_lot, id_parcelle) values ('%s', '%s');
            """ % (id_lot, id_parcelle)

        return self.db.query(sql)

    def getLayerParcelle(self):
        return self.maptools.getLayerFromTable(self.table_parcelle)

    def zoomToSelection(self, parcelles):
        if len(parcelles) == 0:
            self.deleteHighlight()
            return None

        extent = self.getExtentParcelle(parcelles)
        if not extent:
            return None

        rect = QgsRectangle(extent["minx"], extent["miny"], extent["maxx"], extent["maxy"])
        rect.scale(1.2)
        canvas = iface.mapCanvas()
        canvas.setExtent(rect)
        canvas.refresh()

        self.highlightParcelle(parcelles)

    def getExtentParcelle(self, parcelles):
        sql = """
             SELECT 
                min(st_xmin(geom)) as minx, 
                min(st_ymin(geom)) as miny, 
                max(st_xmax(geom)) as maxx, 
                max(st_ymax(geom)) as maxy 
             FROM parcelle WHERE id in ('%s')
        """ % "','".join(parcelles)
        res = self.db.selectAsArray(sql)

        if res == False or len(res) == 0:
            return False

        return res[0]

    def highlightParcelle(self, parcelles):
        self.deleteHighlight()
        parc_layer = self.getLayerParcelle()
        for id_parc in parcelles:
            geom_parc = self.getParcelleGeometry(id_parc)
            self.addHighLight(parc_layer, geom_parc)

    def getCanvas(self):
        return iface.mapCanvas()

    def getIface(self):
        return iface

    def deleteHighlight(self):
        if len(self.objectHighlight) > 0:
            for hl in self.objectHighlight:
                self.getCanvas().scene().removeItem(hl)

        self.objectHighlight = []

    def addHighLight(self, layer, geometry):
        highLight = QgsHighlight(self.getCanvas(), geometry, layer)
        settings = QSettings()
        color = QColor(settings.value("/Map/highlight/color", Qgis.DEFAULT_HIGHLIGHT_COLOR.name()))
        alpha = int(settings.value("/Map/highlight/colorAlpha", Qgis.DEFAULT_HIGHLIGHT_COLOR.alpha()))
        bbuffer = float(settings.value("/Map/highlight/buffer", Qgis.DEFAULT_HIGHLIGHT_BUFFER_MM))
        minWidth = float(settings.value("/Map/highlight/minWidth", Qgis.DEFAULT_HIGHLIGHT_MIN_WIDTH_MM))

        highLight.setColor(color)
        color.setAlpha(alpha)
        highLight.setFillColor(QColor(255, 255, 255, 0))
        highLight.setBuffer(bbuffer)
        highLight.setMinWidth(minWidth)
        highLight.setWidth(3)
        highLight.show()

        self.objectHighlight.append(highLight)

    def getParcelleGeometry(self, id_parcelle):
        sql = """
            SELECT 
                ST_AsText(geom) as geom 
            FROM parcelle
            WHERE id='%s'
        """ % id_parcelle

        res = self.db.fetchRow(sql)
        if (res == False or len(res) == 0):
            return None

        return QgsGeometry.fromWkt(res[0])
    
    
    def getListParcelleAndJson(self, json):
        dctFormat = self.getFormat()
        # print("JSON: ",json)
        # print("FORMAT: ",dctFormat)
        lstParcelle = []
        new_json = {}
       
        if json.items():
            for key, value in json.items():
                if key == self.list_parcelle_key and type(value) is list:
                    for elt in value:
                        if self.parcelle_key in elt:
                            lstParcelle.append(elt[self.parcelle_key])
                        elif self.parcelle_key_txt in elt:
                            lstParcelle.append(elt[self.parcelle_key_txt])

            for cle, valeur in dctFormat.items():
                for key, value in json.items():
                    if type(value) is str:
                        if key == valeur:
                            new_json[cle] = value
                    elif type(value) is list and key == valeur:
                        new_list = []
                        if key == valeur:
                            for elt in value:
                                # print("ELT: ",elt)
                                if self.fiche_key in elt:
                                    new_list.append({'fiche': elt[self.fiche_key]})
                                elif self.parcelle_key in elt:
                                    new_list.append({'code_barre': elt[self.parcelle_key]})
                                elif self.parcelle_key_txt in elt:
                                    new_list.append({'code_barre': elt[self.parcelle_key_txt]})
                
                            new_json[cle] = new_list
                                
        # print("JSON FORMAT: ",new_json)
        return lstParcelle, new_json

    
    def getListParcelleInFiche(self, id_fiche):
        sql = """
            SELECT
                json
            FROM kobo_form_data
            WHERE id = '%s'
        """ % id_fiche

        res = self.db.selectAsArray(sql)

        if len(res) == 0:
            return False
        
        json = res[0]['json']
        lstParcelle, new_json = self.getListParcelleAndJson(json)

        if len(lstParcelle) == 0:
            return False
        
        return lstParcelle, new_json
    
    def getDataParcelle(self, id_parcelle):
        sql = """
            SELECT
                *
            FROM parcelle
            WHERE id = '%s'
        """ % id_parcelle

        return self.db.selectAsArray(sql)

    def verifyIfParcelleExist(self, lstParcelle):
        lstFound = []
        lstNotFound = []

        for parcelle in lstParcelle:
            res = self.getDataParcelle(parcelle)
            if len(res) == 0:
                lstNotFound.append(parcelle)
            else:
                lstFound.append(parcelle)

        return {
            "notExist": lstNotFound,
            "exist": lstFound
        }
    
    def getLiasseDescription(self, koboformdata_id):
        sql = """
            SELECT 
                kfe.title
            FROM kobo_form_data kfd
            INNER JOIN kobo_form_empty kfe ON kfe.id = kfd.kobo_form_empty_id
            WHERE kfd.id = '%s'
        """ % koboformdata_id
        # print("sql desc: ", sql)

        return self.db.selectAsArray(sql)
    
    def getDataLiasse(self, id_koboformdata):
        res = self.getLiasseDescription(id_koboformdata)
        # print("res: ",res)
        if len(res) == 0:
            return False
        
        title = res[0]['title']
        sql = """
            SELECT
                *
            FROM liasse
            WHERE LOWER(UNACCENT(description)) = LOWER(UNACCENT('%s'))
        """ % title
        # print("sql data: ",sql)

        data = self.db.selectAsArray(sql)
        # print("data: ",data)

        if len(data) == 0:
            return False
        
        return data[0]
    
    def getDataLiasseFP(self):
        sql = """
            SELECT
                *
            FROM liasse
            WHERE LOWER(code) = LOWER('FP')
        """
        # print(sql)
        res = self.db.selectAsArray(sql)
        # print("res: ",res)

        if len(res) == 0:
            return False
        
        return res[0]
    

    def getStatutLiasseByType(self, type):
        sql = """
            SELECT DISTINCT type 
            FROM public.statut_liasse 
            WHERE TRIM(LOWER(UNACCENT(type))) = TRIM(LOWER(UNACCENT('{}')))
            LIMIT 1
        """.format(type)

        res = self.db.selectAsArray(sql)
        return res[0]['type'] if res else None 
    

    def getListDocAttachment(self, kobo_form_data_id):
        sql = """
            SELECT
                *
            FROM kobo_doc_attachment
            WHERE kobo_form_data_id = '%s'
        """ % kobo_form_data_id

        return self.db.selectAsArray(sql)
    
    def getFilename(self):
        return "format.json"

    def getRealPath(self):
        return os.path.join(os.path.dirname(__file__), self.getFilename())
    
    def getFormat(self):
        realpath = self.getRealPath()
        if not os.path.exists(realpath):
            print('file-config-not-found')
            return False
        
        try:
            with open(realpath) as f:
                dctData = json.load(f)
        except Exception as e:
            print(e)
            return False

        return dctData

        




