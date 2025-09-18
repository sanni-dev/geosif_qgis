# -*- coding: utf-8 -*-
"""
/***************************************************************************
 controle_dialog
                                 A QGIS plugin
 GEOSIF
                             -------------------
        begin                : 2021-09-23
        git sha              : $Format:%H$
        copyright            : (C) 2019 by Z-It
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

class IntervalleManquant :
    min = 0
    max = 2500
    def __init__(self, aNumParcelle):
        self.aNumParcelle = aNumParcelle

    def generate(self):
        self.normalizeData()
        aIntervalle = self.buildIntervale()
        aManquant = []
        for intervalle in aIntervalle:
            strIntervalle = self.determineLackNumber(intervalle)
            if strIntervalle != False :
                aManquant.append(strIntervalle)

        return aManquant

    def normalizeData(self):
        if self.min+1 not in self.aNumParcelle:
            self.aNumParcelle.append(self.min)

        self.aNumParcelle.sort()

    def buildIntervale(self):
        aIntervale = []
        for i in range(len(self.aNumParcelle)):
            if i+1 < len(self.aNumParcelle):
                aIntervale.append([self.aNumParcelle[i], self.aNumParcelle[i+1]])

        return aIntervale

    def determineLackNumber(self, intervalle):
        if intervalle[1] - intervalle[0] == 0 : # cas de doublon
            return False

        if (intervalle[1] - intervalle[0]) > 1:
            bornMin = intervalle[0] + 1
            bornMax = intervalle[1] - 1
            if bornMax == bornMin:
                return "Numéro : %s" % (bornMax)
            else :
                return "Numéro de %s à %s" % (bornMin, bornMax)

        else :
            return False
