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

from .parcelle.drawmain import DrawMain

class OutilsParcelle:
    def __init__(self, outilsDockwidget):
        self.outilsDockwidget = outilsDockwidget
        self.oDrawMain = DrawMain(self)

    def getOutilsDockwidget(self):
        return self.outilsDockwidget

    def setSignal(self):
        self.getBtnOpenSheet().clicked.connect(self.onActiveBtnOpenSheet)
        self.getBtnBuildCf().clicked.connect(self.onActiveBtnBuildCf)
        self.getBtnOpenCf().clicked.connect(self.onActiveBtnOpenCf)

    def getBtnOpenSheet(self):
        return self.getOutilsDockwidget().btn_open_sheet

    def onActiveBtnOpenSheet(self, checked):
        # print("open sheet")
        self.deactivateBtnParc('btn_open_sheet')
        if checked:
            # print("checked")
            self.setToolPoint(self.getBtnOpenSheet(), params="opensheet")
        else:
            # print("not checked")
            self.getIface().actionPan().trigger()

    def deactivateBtnParc(self, btn_name):
        btns = [self.getBtnOpenSheet(), self.getBtnBuildCf(), self.getBtnOpenCf()]
        for btn in btns:
            if btn.objectName() != btn_name:
                btn.setChecked(False)

    def getoDrawMain(self):
        return self.oDrawMain

    def setToolPoint(self, oCurBtn, params):
        oDrawMain = self.getoDrawMain()
        oDrawMain.setCurBtn(oCurBtn)
        oDrawMain.setToolPoint(params)

    def getIface(self):
        return self.getOutilsDockwidget().getIface()
    

    def getBtnBuildCf(self):
        return self.getOutilsDockwidget().btn_build_cf
    
    def onActiveBtnBuildCf(self, checked):
        # print("build cf")
        self.deactivateBtnParc('btn_build_cf')
        if checked:
            # print("Build cf checked")
            self.setToolPoint(self.getBtnBuildCf(), params="generatecf")
        else:
            # print("Build cf not checked")
            self.getIface().actionPan().trigger()


    def getBtnOpenCf(self):
        return self.getOutilsDockwidget().btn_open_cf
    
    def onActiveBtnOpenCf(self, checked):
        # print("open cf")
        self.deactivateBtnParc('btn_open_cf')
        if checked:
            # print("Open cf checked")
            self.setToolPoint(self.getBtnOpenCf(), params="opencf")
        else:
            # print("Open cf not checked")
            self.getIface().actionPan().trigger()
        