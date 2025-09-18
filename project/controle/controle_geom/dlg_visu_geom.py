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


import os, uuid, tempfile
from PyQt5 import uic
from PyQt5.QtWidgets import QDialog, QFileDialog, QMessageBox, QApplication
from qgis.core import (QgsDataSourceUri, QgsVectorLayer, QgsProject, QgsMapLayer, QgsLayerTreeLayer,
                       QgsLayerTreeGroup, QgsFeature, QgsMapSettings, QgsRectangle, QgsMapRendererCustomPainterJob)
from PyQt5.QtGui import QImage, QColor, QPainter, QPixmap
from PyQt5.QtCore import QSize
from qgis.utils import iface
from config import Config

pluginPath = os.path.split(os.path.dirname(__file__))[0]
FORM_CLASS, _ = uic.loadUiType(os.path.join(pluginPath, '..', '..', 'ui', 'controle', 'controle_geom', 'dlg_visu_geom.ui'))


class VisuGeomDialog(QDialog, FORM_CLASS):
    qmlPathFile = "qml/parcelle_histo.qml"
    srid = "32738"
    img_w = 400
    img_h = 400

    def __init__(self, parent=None):
        super(VisuGeomDialog, self).__init__(None)
        self.setupUi(self)    

        self.data = parent
        self.config = Config()
        self.map = QgsProject.instance()

        # temporary path to store tmp files
        self.path_tmp = tempfile.mkdtemp()
        
        self.setSignal()
        
    def setSignal(self):
        self.btn_prev.clicked.connect(self.getPrev)
        self.btn_next.clicked.connect(self.getNext)

    def showDialog (self, id_parcelle):
        self.setIdParcelle(id_parcelle)

        id_parcelle = self.getIdParcelle()
        geom = self.data.getGeom(id_parcelle)
        img = self.drawLayerHistory(geom)
        self.setImg(img)

        self.setCurrentVersion(None)

        self.manageButton()

        self.exec_()

    def setIdParcelle(self, id_parcelle):
        self.id_parcelle = id_parcelle

    def getIdParcelle(self):
        return self.id_parcelle

    def setCurrentVersion(self, version):
        self.version = version

    def getCurrentVersion(self):
        return self.version

    def manageButton(self):
        id_parcelle = self.getIdParcelle()
        curr_version = self.getCurrentVersion()

        enablePrev = True if self.data.getParcellePrevVersion(id_parcelle, curr_version) else False
        self.btn_prev.setEnabled(enablePrev)

        enableNext = True if self.data.getParcelleNextVersion(id_parcelle, curr_version) else False
        self.btn_next.setEnabled(enableNext)

        # enable btn next if new_version = max version in history -> to get le last state
        if curr_version is not None and curr_version == self.data.getParcellePrevVersion(id_parcelle):
            self.btn_next.setEnabled(True)

    def drawLayerHistory(self, geom):
        # create image
        img = QImage(QSize(self.img_w, self.img_h), QImage.Format_ARGB32_Premultiplied)

        # set background color
        color = QColor(255, 255, 255, 255)
        img.fill(color.rgba())

        # create painter
        p = QPainter()
        p.begin(img)
        p.setRenderHint(QPainter.Antialiasing)

        # set layers to render
        layer = self.drawLayerMemory(geom)

        # create map settings
        ms = QgsMapSettings()
        ms.setBackgroundColor(color)
        ms.setLayers([layer])

        # set extent
        rect = geom.boundingBox()
        rect.scale(1.5)
        ms.setExtent(rect)

        # set ouptut size
        ms.setOutputSize(img.size())

        # setup qgis map renderer
        render = QgsMapRendererCustomPainterJob(ms, p)
        render.start()
        render.waitForFinished()
        p.end()

        # save the image
        img_path = os.path.join(self.path_tmp, "%s.png" % uuid.uuid4().hex)
        img.save(img_path)

        return img_path

    def getPrev(self):
        id_parcelle = self.getIdParcelle()
        curr_version = self.getCurrentVersion()

        new_version = self.data.getParcellePrevVersion(id_parcelle, curr_version)

        geom = self.data.getGeom(id_parcelle, new_version)
        img = self.drawLayerHistory(geom)
        self.setImg(img)

        self.setCurrentVersion(new_version)

        self.manageButton()

    def getNext(self):
        id_parcelle = self.getIdParcelle()
        curr_version = self.getCurrentVersion()

        new_version = self.data.getParcelleNextVersion(id_parcelle, curr_version)

        geom = self.data.getGeom(id_parcelle, new_version)
        img = self.drawLayerHistory(geom)
        self.setImg(img)

        self.setCurrentVersion(new_version)

        self.manageButton()

    def setImg(self, path_img):
        pixmap = QPixmap(path_img)
        self.img_src.setPixmap(pixmap)

    def drawLayerMemory(self, geom):
        mem_layer = QgsVectorLayer("Polygon?crs=EPSG:%s" % self.srid, uuid.uuid4().hex, "memory")

        provider = mem_layer.dataProvider()

        feat = QgsFeature()
        if geom:
            feat.setGeometry(geom)
        provider.addFeatures([feat])

        mem_layer = self.setQmlStyle(mem_layer)

        return mem_layer

    def setQmlStyle(self, vlayer):
        pluginPath = os.path.split(os.path.dirname(__file__))[0]
        qmlPath = os.path.join(pluginPath, "..", self.qmlPathFile)

        vlayer.loadNamedStyle(qmlPath)
        vlayer.triggerRepaint()

        return vlayer