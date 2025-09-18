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

import requests
import os
import shutil
from config import Config

class ImageDownloader:
    def __init__(self, kobo_form_data_id, filename):
        self.kobo_form_data_id = kobo_form_data_id
        self.filename = filename
        self.conf = Config()

    def setFolderToSave(self, foldersave):
        self.foldersave = foldersave

    def getTmpFolder(self):
        return self.foldersave

    def buildUrlDev(self):
        return "https://cdn.futura-sciences.com/cdn-cgi/image/width=1024,quality=60,format=auto/sources/images/dossier/773/01-intro-773.jpg"

    def buildUrl(self):
        path_web_app = self.conf.getBackendUrl()
        return path_web_app+"media/download?kobo_form_data_id=%s&name=%s" % (self.kobo_form_data_id, self.filename)

    def download(self):
        path = os.path.join(self.getTmpFolder(), self.filename)
        path = path.replace("/", "\\")
        path = r'\\?\ '.strip() + path
        try:
            response = requests.get(self.buildUrl(), stream=True)
        except:
            self.saveDefault(path)
            return True

        with open(path, 'wb') as handle:
            if not response.status_code == 200:
                self.saveDefault(path)

            for block in response.iter_content(1024):
                if not block:
                    self.saveDefault(path)
                    break

                handle.write(block)

    def saveDefault(self, pathdst):
        path_default = self.getPathDefault()

        if not path_default:
            return False
        shutil.copy2(path_default, pathdst)

    def getPathDefault(self):
        aSplit = self.filename.split(".")
        if len(aSplit) < 2:
            pathimage = os.path.dirname(__file__)+"/repository/default.png"
        else:
            extension = "."+aSplit[len(aSplit)-1]

            if extension not in (".png", ".jpeg", ".jpg", ".PNG"):
                return False

            pathimage = os.path.dirname(__file__)+"/repository/default"+extension

        path = os.path.realpath(pathimage)
        if not os.path.exists(path):
            return False
        return path


