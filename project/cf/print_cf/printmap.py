# -*- coding: utf-8 -*-

import os

from PyQt5.QtXml import (
    QDomDocument
)

from secrets import token_hex
import project.cf.utils.tempfile  as tempfile

from qgis.core import (
    QgsProject,
    QgsPrintLayout,
    QgsReadWriteContext,
    QgsMapSettings,
    QgsLayoutExporter,
    QgsLayoutItemPage,
    QgsLayoutItemHtml
)

from qgis.core import (
    QgsLayoutSize,
    QgsCoordinateReferenceSystem,
    QgsUnitTypes,
    QgsRectangle,
    QgsPointXY
)
from PyQt5.QtCore import (
    QSize
)

from .croisillon import Croissillon
from qgis.utils import iface
from project.utils.db import Db

class CertificatFoncierPrintMap:
    template = "repository/template/cf-map.qpt"
    lstScale = [100, 250, 500, 750, 1000, 1500, 2000, 2500, 3000, 3700, 4200, 5000, 5500, 6000, 7000, 7500, 8000, 9000, 10000]
    lstIntervalGrid = [10, 15, 20, 30, 40, 60, 80, 100, 180, 225, 350, 400, 450, 500, 550, 600, 650, 700, 800]
    idMap = 'maplayout'
    SRID = 102590
    widthImage = 358
    heighImage = 470
    marge = 35
    resizeFactor = 1.5
    rescaleParametrage = 1.5
    scaleDraw = 0
    tailleCarte = 11.4 # in cm
    def __init__(self, width, height):
        self.widthImage = round(width * self.resizeFactor)
        self.heighImage = round(height * self.resizeFactor)
        self.mapCanvas = iface.mapCanvas()
        self.map = QgsProject.instance()
        self.mapSettings = None
        self.db = Db()

    def getPathTmp(self):
        return tempfile.gettempdir()

    def getImagePath(self):
        return self.getPathTmp() + "/" + token_hex(6) + ".png"

    def getError(self):
        return self.error

    def setError(self, error):
        self.error = error

    def getLayout(self):
        return self.layout

    def setLayout(self, layout):
        self.layout = layout

    def setParcelleId(self, parcelle_id):
        self.parcelle_id = parcelle_id

    def getParcelleId(self):
        return self.parcelle_id

    def getSridPrint(self):
        return self.SRID

    def initLayout(self):
        try:
            oDocument = self.createDomDocument()
        except Exception as e:
            self.setError(e)
            return False

        layout = QgsPrintLayout(self.map)
        layout.initializeDefaults()
        items, bolOk = layout.loadFromTemplate(oDocument, QgsReadWriteContext(), False)
        if not bolOk:
            self.setError('init layout failed.')
            return False

        layout.pageCollection().pages()[0].setPageSize(QgsLayoutSize(self.widthImage, self.heighImage, QgsUnitTypes.LayoutPixels))

        self.setLayout(layout)
        return True

    def createDomDocument(self):
        template = self.getTemplate()
        if not template:
            raise Exception("no template: %s" % template)

        content = self.readFile(template)
        if not content:
            raise Exception("no content dom document")

        oDocument = QDomDocument()
        oDocument.setContent(content, False)
        return oDocument

    def readFile(self, file):
        try:
            file = open(file, "r")
            strData = file.read()
            file.close()
            return strData
        except Exception as e:
            self.setError('Read file "%s" failed.' % file)
            return False

    def getTemplate(self):
        dirname, filename = os.path.split(os.path.abspath(__file__))
        templateName = self.template
        template = os.path.join(dirname, "..", templateName)
        return template if os.path.exists(template) else False

    def setImageLocationDestination(self, path):
        self.imageLocationDestination = path

    def getImageLocationDestination(self):
        return self.imageLocationDestination

    def saveImage(self):
        imagePath = self.getImagePath()
        exporter = QgsLayoutExporter(self.getLayout())
        imageSettings = QgsLayoutExporter.ImageExportSettings()
        resp = exporter.exportToImage(imagePath, imageSettings)
        if resp == QgsLayoutExporter.Success:
            return imagePath

        self.setError('save pdf failed')
        return False


    def getTypeScale(self):
        scale = self.getScale()

        if scale >= 100000:
            unite = "km"
            scale /= 100000
        else:
            unite = "m"
            scale /= 100

        if round(scale, 1) == round(scale):
            round_scale = round(scale)
        else:
            round_scale = round(scale, 1)

        typescale = {
                "unite" : unite,
                "value" : round_scale
            }

        return typescale

    def getScaleLayout(self):
        extent = self.getMap().extent()
        xMetters = round(extent.xMaximum() - extent.xMinimum())
        scale = round(xMetters * 100 / self.tailleCarte)
        return scale

    def execPrint(self):
        if not self.initLayout():
            return False

        self.manageCarto()
        self.setScale(self.getScaleLayout())

        self.refreshLayout()

        return self.saveImage()


    def refreshLayout(self):
        self.getLayout().refresh()

    def getMap(self):
        return self.getLayout().itemById(self.idMap)

    def getSizeMap(self):
        return (self.getWidthMap(), self.getHeightMap())

    def getWidthMap(self):
        return self.widthImage - self.marge

    def getHeightMap(self):
        return self.heighImage - self.marge

    def setSizeMap(self):
        mapItem = self.getMap()
        if not mapItem:
            return

        width, height = self.getSizeMap()

        mapItem.setFixedSize(QgsLayoutSize(width, height, QgsUnitTypes.LayoutPixels))

    def getCurrentScale(self):
        self.mapSettings = QgsMapSettings()
        self.mapSettings.setOutputSize(QSize(self.getWidthMap(), self.getHeightMap()))
        rect = self.getRectExtentParcelle()

        if not rect:
            rect = self.mapCanvas.extent()

        rect.scale(self.rescaleParametrage)
        self.getMap().setExtent(rect) # extent impression

        crs = QgsCoordinateReferenceSystem("ESRI:102590")
        self.mapSettings.setDestinationCrs(crs)
        return self.getMap().scale()

    def setScale(self, scale):
        self.scaleDraw = scale

    def getScale(self):
        return self.scaleDraw

    def setScaleMapCanvas(self, scale):
        return self.mapCanvas.zoomScale(scale)

    def getExtentMapCanvas(self):
        return self.mapCanvas.extent()

    def setExtentMap(self, extent):
        self.getMap().setExtent(extent)

    def getRightInterval(self):
        extent = self.getMap().extent()
        xMetters = round(extent.xMaximum() - extent.xMinimum())
        yMetters = round(extent.yMaximum() - extent.yMinimum())

        nbreInterval = 4
        nbreIntervalX = round(xMetters / nbreInterval)
        nbreIntervalX = (nbreIntervalX - nbreIntervalX % 5) + 5


        nbreIntervalY = round(yMetters / nbreInterval)
        nbreIntervalY = (nbreIntervalY - nbreIntervalY % 5) + 5

        return (nbreIntervalX, nbreIntervalY)

    def adjustExtentToArroundScale(self):
        extent = self.getMap().extent()
        xMetters = round(extent.xMaximum() - extent.xMinimum())
        yMetters = round(extent.yMaximum() - extent.yMinimum())
        coefficient = yMetters / xMetters

        xMettersAdjusted = xMetters - (xMetters % self.tailleCarte) + self.tailleCarte
        scaleExtent = round(xMettersAdjusted * 100 / self.tailleCarte)

        if scaleExtent % 500 != 0:
            scaleExtentNormal = scaleExtent - (scaleExtent % 500) + 500
            xMettersAdjusted = round(scaleExtentNormal * xMettersAdjusted / scaleExtent)

        deltaX = abs(xMettersAdjusted - xMetters)/2
        deltaY = deltaX * coefficient
        xmin = extent.xMinimum() - deltaX
        xmax = extent.xMaximum() + deltaX
        ymin = extent.yMinimum() - deltaY
        ymax = extent.yMaximum() + deltaY

        rect = QgsRectangle(xmin, ymin, xmax, ymax)
        return rect

    def manageCarto(self):
        self.setSizeMap()
        scaleInit = self.getCurrentScale()
        rightScale = self.getRightScale(scaleInit)
        self.getMap().setScale(rightScale)
        extent = self.adjustExtentToArroundScale()
        self.getMap().setExtent(extent)
        intervalGridX, intervalGridY = self.getRightInterval()
        self.setIntervalGrid(intervalGridX, intervalGridY)


    def getIntervalByScale(self, scale):
        pasScale = 500
        pasIntervale = 30
        scalecurent = scale
        intervalle = (scalecurent * pasIntervale) / pasScale
        return ((intervalle - intervalle % 5) + 5)

    def getRightScale(self, curScale):
        rightScale = None

        for i, scale in enumerate(self.lstScale):
            if i == 0 and curScale <= scale:
                rightScale = scale
                break

            if i == (len(self.lstScale) - 1) and curScale > scale:
                break

            nextScale = self.lstScale[i + 1]
            if curScale > nextScale:
                continue

            rightScale = nextScale
            break

        if rightScale is not None:
            return rightScale

        j = 2
        bOk = False

        while not bOk:
            rightScale = j * 10000
            if rightScale >= curScale:
                bOk = True
            else:
                j += 1

        return rightScale

    def getGrid(self):
        mapItem = self.getMap()
        if not mapItem:
            return False

        return mapItem.grid()

    def setIntervalGrid(self, intervalGridX, intervalGridY):
        grid = self.getGrid()
        if not grid:
            return False

        # grid.setOffsetX(481150)
        grid.setIntervalY(intervalGridX)
        grid.setIntervalX(intervalGridY)

        # if oCroissillon.isOffsetCalculatedInParcelle():
        #     xStart = oCroissillon.getOffsetX()
        #     yStart = oCroissillon.getOffsetY()
        # else:
        #     xStart = oCroissillon.getOffsetStartX()
        #     yStart = oCroissillon.getOffsetStartY()

        # grid.setOffsetY(yStart)
        # return oCroissillon.find(xStart, yStart)

    def getRectExtentParcelle(self):
        sql = """
             SELECT 
                min(st_xmin(geom_cf)) as minx, 
                min(st_ymin(geom_cf)) as miny, 
                max(st_xmax(geom_cf)) as maxx, 
                max(st_ymax(geom_cf)) as maxy 
             FROM parcelle  
             WHERE id = '%s'
        """ % self.getParcelleId()

        res = self.db.selectAsArray(sql)
        if res is False or len(res) == 0:
            return False


        deltaX = abs(res[0]["minx"] - res[0]["maxx"])
        deltaY = abs(res[0]["miny"] - res[0]["maxy"])

        if deltaY < deltaX and 1.5 < deltaX/deltaY:
            deltaYToAdd = round((deltaX-deltaY)/2)
            res[0]["miny"] -= deltaYToAdd
            res[0]["maxy"] += deltaYToAdd
        elif deltaX < deltaY and 1.5 < deltaY/deltaX:
            deltaXToAdd = round((deltaY-deltaX)/2)
            res[0]["minx"] -= deltaXToAdd
            res[0]["maxx"] += deltaXToAdd

        rect = QgsRectangle(res[0]["minx"],
                            res[0]["miny"],
                            res[0]["maxx"],
                            res[0]["maxy"])
        return rect
