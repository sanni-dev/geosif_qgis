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
import os
import shutil
import xml.etree.ElementTree as ET
import qgis
from qgis.core import QgsProject
from PyQt5.QtWidgets import QMessageBox
from project.utils.db import Db


class InitProject:
    qgs_file = "geosifv2.qgs"

    def __init__(self, parent):
        self.parent = parent
        self.path = parent.config.getProjectPath()
        self.project = QgsProject.instance()
        self.db = Db()

    def load(self):
        if not self.path:
            return True

        self.project_file = os.path.join(self.path, self.qgs_file)

        if not os.path.exists(self.project_file):
            shutil.copyfile(os.path.join(self.parent.plugin_dir, self.qgs_file), self.project_file)

        qgis.utils.iface.newProject()

        if self.isFirstLoaded():
            self.setQgsConfig()

        self.project.read(self.project_file)

        qgis.utils.iface.mainWindow().setWindowTitle(u"GeoSIF V2")

    def isFirstLoaded(self):
        tree = ET.parse(self.project_file)        

        root = tree.getroot()

        root.set('isFirstLoaded', 'true')
        tree.write(self.project_file)

        if "isFirstLoaded" in root.attrib.keys() and root.attrib["isFirstLoaded"] == "false":
            isFirstLoaded = False
        else:
            isFirstLoaded = True

            root.set('isFirstLoaded', 'false')
            tree.write(self.project_file)

        return isFirstLoaded

    def setQgsConfig(self):
        with open(self.project_file, 'r') as file:
            qgs_contents = file.read()

        if self.db.isConnected():
            db_params = self.db.readParams()

            qgs_contents = qgs_contents.replace('{host}', db_params['host'])
            qgs_contents = qgs_contents.replace('{dbname}', db_params['dbname'])
            qgs_contents = qgs_contents.replace('{user}', db_params['user'])
            qgs_contents = qgs_contents.replace('{port}', db_params['port'])
            qgs_contents = qgs_contents.replace('{password}', db_params['password'])

            with open(self.project_file, 'w') as file:
                file.write(qgs_contents)
