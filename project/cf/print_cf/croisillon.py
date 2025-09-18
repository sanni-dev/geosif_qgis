# -*- coding: utf-8 -*-
"""
/***************************************************************************
 certificatFoncier
                                 A QGIS plugin
 sig94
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

import math


class Croissillon:
    isToUseApproach = False

    def __init__(self, grid, extent, interval, parcelleId, db, srid):
        self.grid = grid
        self.setSRID(srid)
        self.extent = extent
        self.interval = interval
        self.parcelleId = parcelleId
        self.db = db
        self.startPoint = self.getPointOnSurface()
        self.hasArrondieAcceptable()

    def hasArrondieAcceptable(self):
        pointX = self.calcTenApproach(self.startPoint[0], 'x')
        pointY = self.calcTenApproach(self.startPoint[1], 'y')
        if self.isPointInsideParcelle(pointX, pointY):
            self.isToUseApproach = True

    def getPointOnSurface(self):
        sql = """
            select id, 
            st_x(st_pointonsurface(St_buffer(geom_cf, 0))) as xpt, 
            st_y(st_pointonsurface(St_buffer(geom_cf, 0))) as ypt 
            from parcelle where 
            id = '%s'
        """ % self.parcelleId

        res = self.db.selectAsArray(sql)
        if res is False or len(res) == 0:
            return False

        return res[0]["xpt"], res[0]["ypt"]

    def getOffsetX(self):
        return self.calculateXStart()

    def getOffsetY(self):
        return self.calculateYStart()

    def getOffsetStartX(self):
        return round(self.startPoint[0])

    def getOffsetStartY(self):
        return round(self.startPoint[1])

    def calcTenApproach(self, num, axe):
        num = round(num)
        reste = num % 10
        if reste == 0:
            return num
        elif reste < 5:
            if axe == "x" and self.isXNearMinx(num):
                return num + (10 - reste)
            elif axe == "y" and self.isYNearMiny(num):
                return num + (10 - reste)
            else:
                return num - reste
        else:
            return num - reste + 10

    def isXNearMinx(self, x):
        distFromMinx = math.fabs(self.extent.xMinimum() - x)
        distFromMaxx = math.fabs(self.extent.xMaximum() - x)
        if distFromMinx > distFromMaxx:
            return False
        return True

    def isYNearMiny(self, y):
        distFromMiny = math.fabs(self.extent.yMinimum() - y)
        distFromMaxy = math.fabs(self.extent.yMaximum() - y)
        if distFromMiny > distFromMaxy:
            return False
        return True

    def isOffsetCalculatedInParcelle(self):
        coordX = self.getOffsetX()
        coordY = self.getOffsetY()
        return self.isPointInsideParcelle(coordX, coordY)

    def calculateXStart(self):
        if self.startPoint is False:
            xMin = self.extent.xMinimum()
            return self.calcArrondieTenSup(xMin)
        else:
            if self.isToUseApproach:
                pointX = self.calcTenApproach(self.startPoint[0], 'x')
            else:
                pointX = int(self.startPoint[0])

            if self.extent.xMinimum() < pointX - self.interval:
                return int(pointX - self.interval)
            else:
                return pointX

    def calculateYStart(self):
        if self.startPoint is False:
            yMin = self.extent.yMinimum()
            return self.calcArrondieTenSup(yMin)
        else:
            if self.isToUseApproach:
                pointY = self.calcTenApproach(self.startPoint[1], 'y')
            else:
                pointY = int(self.startPoint[1])
            if self.extent.yMinimum() < pointY - self.interval:
                return int(pointY - self.interval)
            else:
                return pointY

    def calcArrondieTenSup(self, num):
        reste = num % 10
        return num - reste + self.interval

    def calculateNombreIntervalOnX(self):
        xMin = self.extent.xMinimum()
        xMax = self.extent.xMaximum()
        numberInt = int(math.ceil((xMax - xMin) / self.interval))
        return numberInt

    def calculateNombreIntervalOnY(self):
        yMin = self.extent.yMinimum()
        yMax = self.extent.yMaximum()
        numberInt = int(math.ceil((yMax - yMin) / self.interval))
        return numberInt

    def find(self, xStart, yStart):
        numberIntX = self.calculateNombreIntervalOnX()
        numberIntY = self.calculateNombreIntervalOnY()

        for i in range(numberIntY):
            coordY = yStart + (i * self.interval)
            for j in range(numberIntX):
                coordX = xStart + (j * self.interval)
                if self.isPointInsideParcelle(coordX, coordY):
                    return [coordX, coordY]

        return False

    def getSRID(self):
        return self.srid

    def setSRID(self, srid):
        self.srid = srid

    def isPointInsideParcelle(self, coordX, coordY):
        sql = """
        SELECT st_contains(geom_cf, st_geomfromtext('POINT(%s %s)', %s)) as result
        FROM parcelle WHERE id = '%s'
        """ % (coordX, coordY, self.getSRID(), self.parcelleId)

        res = self.db.selectAsArray(sql)
        return res[0]["result"]