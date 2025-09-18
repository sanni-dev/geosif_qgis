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
import os
import csv

class SortantLotExportCSV:
    def __init__(self, data, dir):
        self.data = data
        self.dir = dir

    def createCsv(self):

        filename = self.getPathCsv()

        if os.path.exists(filename):
            os.remove(filename)

        outputFile = open(filename, "w", encoding="utf8", newline="")
        oWriter = csv.writer(outputFile, quoting=csv.QUOTE_NONNUMERIC, delimiter=';')

        oWriter.writerow(self.formatDataToCsv(self.data[0].keys()))

        for data in self.data:
            oWriter.writerow(self.formatDataToCsv(data.values()))


        return True

    def getNameCsv(self):
        return "parcelle_sortant_lot.csv"

    def getPathCsv(self):
        return os.path.join(self.dir, self.getNameCsv())

    def formatDataToCsv(self, aData):
        aDataFormated = []

        for data in aData:
            data = self.formatString(data)
            data = data.replace('\n', '')
            data = data.replace('\r', '')
            aDataFormated.append(data)

        return aDataFormated


    def formatString(self, val):
        val = str(val).strip()
        return '' if val.strip().lower() == 'none' else val