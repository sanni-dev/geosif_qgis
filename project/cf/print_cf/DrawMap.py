# -*- coding: utf-8 -*-
from secrets import token_hex

from qgis.utils import iface

from qgis.core import (
    QgsProject,
    QgsMapSettings,
    QgsMapRendererCustomPainterJob,
    QgsCoordinateReferenceSystem,
    QgsMapRendererParallelJob
)

from PyQt5.QtCore import (
    QSize
)
from PyQt5.QtGui import (
    QImage,
    QPainter,
    QColor
)

import project.cf.utils.tempfile  as tempfile


class DrawMap:

    def __init__(self):
        self.current_scale = None

    def getPathTmp(self):
        return tempfile.gettempdir()
    
    def getImagePath(self):
        return self.getPathTmp() + "/" + token_hex(6) + ".png"
    
    def draw(self):
        image_location = self.getImagePath()

        vlayer = list([lyr for lyr in QgsProject.instance().mapLayers().values()])
        crs = QgsCoordinateReferenceSystem("ESRI:102590")

        rect = iface.mapCanvas().extent()
        rect.scale(1.1)

        settings = QgsMapSettings()
        settings.setLayers(vlayer)        
        settings.setDestinationCrs(crs)
        settings.setBackgroundColor(QColor(255, 255, 255))
        settings.setOutputSize(QSize(369, 468))        
        settings.setExtent(rect)

        scale = settings.scale()

        self.setScale(scale)

        render = QgsMapRendererParallelJob(settings)
        render.start() 
        render.waitForFinished()
        
        img = render.renderedImage()
        img.save(image_location, "png")

        return image_location
    
    def setScale(self, scale):
        unite = "m"
        if scale >= 1000:
            scale /= 1000
            unite = "km"

        round_scale = round(scale)

        self.current_scale = {
                "unite" : unite,
                "value" : round_scale
            }
    
    def getScaleForScaleBar(self):        
        notation_values = [0, self.current_scale['value'], self.current_scale['value'] * 2]
        scale_bar_label = {
            'first_value' : f"{notation_values[0]}",
            'second_value' : f"{notation_values[1]}",
            'third_value' : f"{notation_values[2]} {self.current_scale['unite']}",
        }

        return scale_bar_label

    def drawOld(self):
        img = QImage(QSize(369, 468), QImage.Format_ARGB32_Premultiplied) 
        img.setDotsPerMeterX(1)
        img.setDotsPerMeterY(1)

        # create map settings
        ms = QgsMapSettings()

        # create painter
        p = QPainter()
        p.begin(img)
        p.setRenderHint(QPainter.Antialiasing)

        # set layers to render
        layers = list(reversed([lyr for lyr in QgsProject.instance().mapLayers().values()]))
        ms.setLayers(layers)

        # set extent
        rect = iface.mapCanvas().extent()
        rect.scale(1.1)
        ms.setExtent(rect)

        # set ouptut size
        ms.setOutputSize(img.size())

        # setup qgis map renderer
        render = QgsMapRendererCustomPainterJob(ms, p)
        render.start()
        render.waitForFinished()
        p.end()

        # save the image
        imgPath = self.getImagePath()
        img.save(imgPath)
        return imgPath