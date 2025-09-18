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

import pathlib
import os
import math

from PIL import (
    Image,
    ImageDraw,
    ImageFont
)


class ImageBuilder:
    fontSize = 13
    ecartFont = 6
    retraitTitre = 50
    retraitError = 100
    charSize = 6
    widthImage = 800
    heightImage = 500
    def __init__(self, db, id_parcelle):
        self.db = db
        self.id_parcelle = id_parcelle

    def getIdParcelle(self):
        return self.id_parcelle

    def createIfNotExists(self, dirname):
        if not os.path.exists(dirname) or not os.path.isdir(dirname):
            pathlib.Path(dirname).mkdir(parents=True, exist_ok=True)
        return True

    def setSavingRepository(self, savingrepository):
        self.createIfNotExists(savingrepository)
        self.savingrepository = savingrepository

    def getSavingRepository(self):
        return self.savingrepository

    def getdataParcelle(self):
        sql = """
            SELECT json_correction 
            FROM parcelle WHERE id = '%s'
        """ % self.getIdParcelle()
        res = self.db.selectAsArray(sql)

        if not res or len(res) == 0:
            return False

        title = "Parcelle %s" % self.getIdParcelle()
        result = [{
            "title" : title,
            "json_correction" : res[0]["json_correction"]
        }]

        return result

    def getDataFiche(self):

        sql = """
            SELECT kfe.title , kf.validation_status from public.kobo_form_data kf 
            INNER JOIN public.kobo_form_empty kfe ON kfe.id = kf.kobo_form_empty_id
            where id_parcelle = '%s' 
        """ % self.getIdParcelle()

        res = self.db.selectAsArray(sql)

        if not res or len(res) == 0:
            return False

        return res

    def getData(self):
        dataParcelle = self.getdataParcelle()
        dataFiche = self.getDataFiche()

    def getFont(self):
        return os.path.join(os.path.dirname(__file__), 'repository', 'font', 'times.ttf')

    def getRetraitValue(self, field):
        sizeField = math.ceil(len(field) * self.charSize)
        return self.retraitError + sizeField

    def getCommentOnError(self, data, field):
        if not field in data.keys():
            return "Erreur sans commentaire"

        if not "comment" in data[field].keys():
            return "Erreur sans commentaire"

        return str(data[field]["comment"])
    def buildGlobal(self):

        dataParcelle = self.getdataParcelle()
        dataFiche = self.getDataFiche()

        width = self.widthImage
        height = self.heightImage

        oNewImg = Image.new(mode="RGB", size=(width, height), color = (255, 255, 255))
        oDdraw = ImageDraw.Draw(oNewImg)
        oFont = ImageFont.truetype(self.getFont(), self.fontSize)

        pas = self.fontSize + self.ecartFont
        currentHeight = pas

        if isinstance(dataParcelle, list):
            for errorData in dataParcelle:
                oDdraw.text( (self.retraitTitre, currentHeight), errorData["title"], fill=(0, 0, 0), font=oFont)
                currentHeight += pas
                for field in errorData["json_correction"].keys():
                    fieldStr = field + " : "

                    oDdraw.text((self.retraitError, currentHeight),
                                 fieldStr,
                                 fill=(0, 0, 0),
                                 font=oFont)

                    oDdraw.text((self.getRetraitValue(fieldStr), currentHeight),
                                self.getCommentOnError(errorData["json_correction"], field),
                                fill=(0, 0, 0),
                                font=oFont)

                    currentHeight += pas

        if isinstance(dataFiche, list):
            currentHeight += pas
            for errorData in dataFiche:
                oDdraw.text( (self.retraitTitre, currentHeight), errorData["title"], fill=(0, 0, 0), font=oFont)
                currentHeight += pas

                if errorData["validation_status"] is None:
                    continue

                for field in errorData["validation_status"].keys():
                    fieldStr = field + " : "
                    oDdraw.text((self.retraitError, currentHeight),
                                fieldStr,
                                fill=(0, 0, 0),
                                font=oFont)
                    oDdraw.text((self.getRetraitValue(fieldStr), currentHeight),
                                self.getCommentOnError(errorData["validation_status"], field),
                                fill=(0, 0, 0),
                                font=oFont)
                    currentHeight += pas

        imgPath = os.path.join(self.getDirGlobale(), '{}.png'.format(self.getIdParcelle()))

        if os.path.exists(imgPath):
            os.remove(imgPath)

        oNewImg.save(imgPath, 'PNG')

    def buildError(self):

        dataParcelle = self.getdataParcelle()
        width = self.widthImage
        height = self.heightImage

        oNewImg = Image.new(mode="RGB", size=(width, height), color = (255, 255, 255))
        oDdraw = ImageDraw.Draw(oNewImg)
        oFont = ImageFont.truetype(self.getFont(), self.fontSize)

        pas = self.fontSize + self.ecartFont
        currentHeight = pas

        if isinstance(dataParcelle, list):
            for errorData in dataParcelle:
                oDdraw.text( (self.retraitTitre, currentHeight), errorData["title"], fill=(0, 0, 0), font=oFont)
                currentHeight += pas
                for field in errorData["json_correction"].keys():
                    fieldStr = field + " : "
                    oDdraw.text( (self.retraitError, currentHeight), fieldStr, fill=(0, 0, 0), font=oFont)
                    oDdraw.text( (self.getRetraitValue(fieldStr), currentHeight), errorData["json_correction"][field]["comment"], fill=(0, 0, 0), font=oFont)
                    currentHeight += pas

        imgPath = os.path.join(self.getDirError(), '{}.png'.format(self.getIdParcelle()))

        if os.path.exists(imgPath):
            os.remove(imgPath)

        oNewImg.save(imgPath, 'PNG')

    def getDirGlobale(self):
        path = os.path.join(self.getSavingRepository(), "F_GLOBALE")
        self.createIfNotExists(path)
        return path

    def getDirError(self):
        path = os.path.join(self.getSavingRepository(), "F_ERREUR")
        self.createIfNotExists(path)
        return path
