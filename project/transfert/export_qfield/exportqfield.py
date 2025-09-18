# -*- coding: utf-8 -*-
"""
/***************************************************************************
 controle_dialog
                                 A QGIS plugin
 GEOSIF
                             -------------------
        begin                : 2023-02-10
        git sha              : $Format:%H$
        copyright            : (C) 2019 by GEOFIT MADA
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
import os.path

from qgis.core import QgsProject, QgsVectorFileWriter, QgsOfflineEditing
from ..qfieldsync.core.preferences import Preferences
from ..qfieldsync.libqfieldsync.offline_converter import OfflineConverter
from ..qfieldsync.libqfieldsync.project import ProjectConfiguration
from .paramsformedit import ParamsFormEdit
from project.utils.timertask import Timetask
from project.utils.logwriter import LogWriter

class ExportQfield :
    idlot = None
    def __init__(self, iface, db):
        self.iface = iface
        self.db = db
        self.offline_editing = QgsOfflineEditing()
        self.project = QgsProject.instance()
        self.qfield_preferences = Preferences()
        self.__project_configuration = ProjectConfiguration(self.project)

    def setExportFolder(self, export_folder):
        self.export_folder = export_folder

    def getExportFolder(self):
        return self.tmprepository

    def setIdlot(self, idlot):
        self.idlot = idlot

    def getIdlot(self):
        return self.idlot

    def export(self):
        oTimetask = Timetask()
        oLogWriter = LogWriter("C:/tmp/geosif-v2")
        oLogWriter.write("start exportQfield ---")
        oTimetask.start()
        self.exportQfield()
        duration = oTimetask.stop()
        oLogWriter.write("exportQfield TOTAL duration = %s " % duration)

        oTimetask.start()
        self.editform = ParamsFormEdit(self.db)
        self.editform.setFolder(self.export_folder)
        self.editform.setIdlot(self.getIdlot())
        self.editform.rewriteQfieldProject()
        duration = oTimetask.stop()
        oLogWriter.write("rewriteQfieldProject TOTAL duration = %s " % duration)

    def exportQfield(self):
        oLogWriter = LogWriter("C:/tmp/geosif-v2")
        area_of_interest = (
            self.__project_configuration.area_of_interest
            if self.__project_configuration.area_of_interest
            else self.iface.mapCanvas().extent().asWktPolygon()
        )
        area_of_interest_crs = (
            self.__project_configuration.area_of_interest_crs
            if self.__project_configuration.area_of_interest_crs
            else QgsProject.instance().crs().authid()
        )

        self.qfield_preferences.set_value("exportDirectoryProject", self.export_folder)
        self.qfield_preferences.set_value("attachmentDirs", "DCIM")

        self.__project_configuration.layer_action_preference = "offline"

        oTimetask = Timetask()
        oTimetask.start()
        offline_convertor = OfflineConverter(
            self.project,
            self.export_folder,
            area_of_interest,
            area_of_interest_crs,
            'DCIM',
            self.offline_editing,
        )
        offline_convertor.convert()

        duration = oTimetask.stop()
        oLogWriter.write("offline_convertor convert duration = %s " % duration)

        self.renameQgsFileToIdLot()

    def renameQgsFileToIdLot(self):
        fileQfield = os.path.join(self.export_folder, "geosifv2_qfield.qgs")
        if not os.path.exists(fileQfield):
            return False

        fileQfieldLot = os.path.join(self.export_folder, self.getIdlot()+"_qfield.qgs")
        os.rename(fileQfield, fileQfieldLot)

        fileQfieldTmp = os.path.join(self.export_folder, "geosifv2_qfield.qgs~")
        if os.path.exists(fileQfieldTmp):
            os.remove(fileQfieldTmp)
        return True
