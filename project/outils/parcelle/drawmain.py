# -*- coding: utf-8 -*-
"""
/***************************************************************************
 physicalPlanning
                                 A QGIS plugin
 physicalPlanning
                              -------------------
        begin                : 2017-05-16
        git sha              : $Format:%H$
        copyright            : (C) 2017 by geofit
        email                : g.davoine@geofit.fr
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

from .toolpoint import (
    ToolPoint
)
from qgis.PyQt.QtWidgets import (
    QApplication
)
from qgis.PyQt.QtCore import (
    Qt
)

from .parcelle_action import ParcelleAction


class DrawMain:
    def __init__(self, outilsDockwidget):
        self.outilsDockwidget = outilsDockwidget

    def setoDrawPoint(self, oDrawPoint):
        self.oDrawPoint = oDrawPoint

    def getoDrawPoint(self):
        return self.oDrawPoint

    def getIface(self):
        return self.outilsDockwidget.getIface()

    def getMapCanvas(self):
        return self.getIface().mapCanvas()

    def setCurBtn(self, oCurBtn):
        self.oCurBtn = oCurBtn

    def getCurBtn(self):
        return self.oCurBtn

    def setNextBtn(self, oNextBtn):
        self.oNextBtn = oNextBtn

    def getNextBtn(self):
        return self.oNextBtn

    def setToolPoint(self, params):
        tool = ToolPoint(self.getIface(), self.getCurBtn(), self.launchNextAction, params)
        self.getMapCanvas().setMapTool(tool)

    def launchNextAction(self, pointXY, params):
        oParc = ParcelleAction(self.outilsDockwidget, pointXY)
        
        if params == "opencf":
            oParc.openCF()
        elif params == "generatecf":
            oParc.generateCF()
        elif params == "opensheet":
            oParc.openSheet()
        else :
            pass

    def checkBtn(self):
        self.getCurBtn().setChecked(False)

    def setNormalCursor(self):
        QApplication.setOverrideCursor(Qt.ArrowCursor)

    def setWaitingCursor(self):
        QApplication.setOverrideCursor(Qt.WaitCursor)

