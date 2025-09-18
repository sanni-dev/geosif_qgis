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

from pathlib import Path
import os
from .imagedowloader import ImageDownloader
from .jsontoxml import JsonToXml

class CreateFiche:
    def __init__(self, id_parcelle):
        self.id_parcelle = id_parcelle
        self.workingFolder = None

    def getWorkingFolder(self):
        return self.workingFolder

    def folderSheet(self):
        return "sheet"

    def setTmpFolder(self, tmpfolder):
        self.tmpfolder = tmpfolder

    def getTmpFolder(self):
        return self.tmpfolder

    def setDb(self, db):
        self.db = db

    def getDb(self):
        return self.db

    def setKpiAssetUid(self, kpiAssetUid):
        self.kpiAssetUid = kpiAssetUid

    def getKpiAssetUid(self):
        return self.kpiAssetUid

    def setVersion(self, versionForm):
        self.versionForm = versionForm

    def getVersion(self):
        return self.versionForm

    def setVersionForms(self, versionForms):
        self.setKpiAssetUid(versionForms[0])
        self.setVersion(versionForms[1])
    def getData(self):
        sql = """
            select kf.*, k.id as instance_id, id_parcelle, title, id_parcelle||' - '||title as displayname,
            to_char(k.date_created, 'dd/mm/yyyy HH12:MI:SS') as date_created, k.uuid,
            kf.kf_uuid, k.json, k.xml
            from kobo_form_data k, (
                SELECT title, kpi_asset_uid, json::jsonb->'version' as version_data, uuid as kf_uuid 
                FROM public.kobo_form_empty WHERE lower(title) like '%reconnaissance%'
                ORDER BY date_modified DESC limit 1 
            ) as kf
            where id_parcelle = '{0}'
        """.format(self.id_parcelle)

        res = self.db.selectAsArray(sql)
        if not res or len(res) == 0:
            return False

        return res

    def create(self):
        adata = self.getData()
        if not adata:
            return False

        self.createRepository()
        for sheet in adata:
            self.generateFolderSheet(sheet)
            self.generateXml(sheet)
            self.loadImages(sheet)

        return adata

    def createRepository(self):
        path = os.path.join(self.getTmpFolder(), self.folderSheet())

        if os.path.isdir(path):
            self.workingFolder = path
            return True

        path = Path(path)
        path.mkdir(parents=True)
        self.workingFolder = path

    def generateFolderSheet(self, sheet):
        namefolder = sheet["id_parcelle"]+"-"+sheet["kpi_asset_uid"]
        path = os.path.join(self.workingFolder, namefolder)

        if os.path.isdir(path):
            self.currentSheetFolder = path
            return True
        path = Path(path)
        path.mkdir(parents=True)
        self.currentSheetFolder = path

    def generateXml(self, sheet):
        filename = sheet["id_parcelle"]+"-"+sheet["kpi_asset_uid"]+".xml"
        path = os.path.join(self.currentSheetFolder, filename)
        self.transformJsonToXml(sheet, path)

    def loadImages(self, sheet):
        sql = """
            select id, kobo_form_data_id, media_file, media_file_basename 
            from kobo_doc_attachment 
            where kobo_form_data_id = '%s'
        """ % sheet["instance_id"]

        res = self.db.selectAsArray(sql)
        if not res or len(res) == 0:
            return False

        for images in res:
            self.transfertImage(images)

    def transfertImage(self, images):
        oimg = ImageDownloader(images["kobo_form_data_id"], images["media_file_basename"])
        oimg.setFolderToSave(self.currentSheetFolder)
        oimg.download()

    def transformJsonToXml(self, sheet, xmlDestination):
        oJsonToXml = JsonToXml(sheet["json"])
        oJsonToXml.setDestinationFile(xmlDestination)
        oJsonToXml.setKpiAssetUid(self.getKpiAssetUid())
        oJsonToXml.setVersion(self.getVersion())
        oJsonToXml.setUuid(sheet["uuid"])
        oJsonToXml.translate()
