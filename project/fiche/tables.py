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
import math
from operator import itemgetter
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (QApplication, QHeaderView, QTableView, QAbstractItemView, QTableWidgetItem,
                             QWidget, QHBoxLayout, QCheckBox, QMessageBox)

from project.utils.util import Util
from .info_point_tool import infoPointTool

class Tables:
    filter = {}
    page_limit = 20
    data_plot = []

    def __init__(self, parent):
        self.parent = parent
        self.db = parent.db

        self.setHeaderPDispo()
        self.setHeaderPLot()

        # Util().setIconButton(self.parent.btn_select_parc, "mActionSelectRectangle.png", isFlat=False)

    def setSignal(self):
        self.parent.btn_pdispo_first.clicked.connect(lambda: self.setPage("pdispo", "first"))
        self.parent.btn_pdispo_prev.clicked.connect(lambda: self.setPage("pdispo", "prev"))
        self.parent.btn_pdispo_next.clicked.connect(lambda: self.setPage("pdispo", "next"))
        self.parent.btn_pdispo_last.clicked.connect(lambda: self.setPage("pdispo", "last"))
        self.parent.btn_plot_first.clicked.connect(lambda: self.setPage("plot", "first"))
        self.parent.btn_plot_prev.clicked.connect(lambda: self.setPage("plot", "prev"))
        self.parent.btn_plot_next.clicked.connect(lambda: self.setPage("plot", "next"))
        self.parent.btn_plot_last.clicked.connect(lambda: self.setPage("plot", "last"))

        self.parent.btn_send_all.clicked.connect(lambda: self.addPLot("all"))
        self.parent.btn_send.clicked.connect(lambda: self.addPLot("select"))
        self.parent.btn_remove.clicked.connect(lambda: self.deletePLot("select"))
        self.parent.btn_remove_all.clicked.connect(lambda: self.deletePLot("all"))

        # tool map selection
        # self.parent.btn_select_parc.clicked.connect(self.selectParcelle)

    def getTablePDispo(self):
        return self.parent.tableWidgetPDispo

    def getTablePLot(self):
        return self.parent.tableWidgetPLot

    def setHeaderPDispo(self):
        oTable = self.getTablePDispo()

        oHeader = oTable.horizontalHeader()
        oHeader.setSectionResizeMode(0, QHeaderView.Stretch)

        oTable.setSelectionBehavior(QTableView.SelectRows)
        oTable.setSelectionMode(QAbstractItemView.MultiSelection)

    def setHeaderPLot(self):
        oTable = self.getTablePLot()

        oHeader = oTable.horizontalHeader()
        oHeader.setSectionResizeMode(0, QHeaderView.Stretch)

        oTable.setSelectionBehavior(QTableView.SelectRows)
        oTable.setSelectionMode(QAbstractItemView.MultiSelection)

    def resetDataPLot(self):
        self.data_plot = []

    def initParams(self, reload=False):
        self.initPagging("pdispo")
        self.initPagging("plot")
        self.initTablePDispo()
        self.initTablePLot()

        if not reload:
            self.resetDataPLot()

        self.loadPDispo()
        self.loadPLot()

        # plot = self.getParcelleLot()
        # if self.db.getLayerParcelle():
        #     self.db.zoomToSelection(plot)

    def initTablePDispo(self):
        table = self.getTablePDispo()
        table.setRowCount(0)

    def initTablePLot(self):
        table = self.getTablePLot()
        table.setRowCount(0)

    def loadPDispo(self, start=0, page_active=1):
        table = self.getTablePDispo()
        # data = self.getDataPDispo(start)
        data = self.getDataFicheDispo()
        print("DATA: ",data)

        total_page = math.ceil(int(data["total"]) / int(self.page_limit))

        if total_page == 0: page_active = 0

        self.loadGrid(table, data["data"])
        self.setPaggingGrid("pdispo", page_active, total_page)
        self.enablePagging("pdispo", total_page, page_active)

    def loadPLot(self, start=0, page_active=1):
        table = self.getTablePLot()
        data = self.getDataPLot(start)

        total_page = math.ceil(int(data["total"]) / int(self.page_limit))

        if total_page == 0: page_active = 0

        self.loadGrid(table, data["data"])
        self.setPaggingGrid("plot", page_active, total_page)
        self.enablePagging("plot", total_page, page_active)

    def loadGrid(self, table, data):
        for i, dt in enumerate(data):
            table.setRowCount(i + 1)

            item0 = QTableWidgetItem(dt["id"])
            item0.setTextAlignment(Qt.AlignCenter)
            item0.setData(Qt.UserRole, i)
            item0.setFlags(Qt.ItemIsEnabled | Qt.ItemIsSelectable)
            item0.data = dt
            table.setItem(i, 0, item0)

    def reloadPDispo(self, filter={}):
        self.setFilter(filter)

        self.initTablePDispo()
        self.loadPDispo()

    def setFilter(self, filter):
        self.filter = filter

    def getFilter(self):
        return self.filter

    def getDataPDispo(self, start, is_all=False):
        params = {
            "filter": self.getFilter(),
            "not_in": self.getParcelleLot(),
            "limit": self.page_limit,
            "start": start
        }

        return self.db.getDataPDispo(params, is_all)
    
    def getDataFicheDispo(self):
        params = {
             "not_in": self.getParcelleLot(),
        }
        return self.db.getDataFiche(params)

    def getDataPLot(self, start):
        data = {
            "data": self.data_plot[start: self.page_limit + start],
            "total": len(self.data_plot)
        }

        return data

    def setPaggingGrid(self, type, page_active, total_page):
        pagination = "Page %s / %s " % (page_active, total_page)

        if type == "pdispo":
            self.parent.page_pdispo.setText(pagination)
        else:
            self.parent.page_plot.setText(pagination)

    def initPagging(self, type):
        if type == "pdispo":
            pagination = self.parent.page_pdispo
            btnFirst = self.parent.btn_pdispo_first
            bntPrev = self.parent.btn_pdispo_prev
            btnNxt = self.parent.btn_pdispo_next
            btnLast = self.parent.btn_pdispo_last
        else:
            pagination = self.parent.page_plot
            btnFirst = self.parent.btn_plot_first
            bntPrev = self.parent.btn_plot_prev
            btnNxt = self.parent.btn_plot_next
            btnLast = self.parent.btn_plot_last

        pagination.setText("Page 0 / 0")
        btnFirst.setEnabled(False)
        bntPrev.setEnabled(False)
        btnNxt.setEnabled(False)
        btnLast.setEnabled(False)

    def enablePagging(self, type, total_page, page_active):
        if type == "pdispo":
            btnFirst = self.parent.btn_pdispo_first
            bntPrev = self.parent.btn_pdispo_prev
            btnNxt = self.parent.btn_pdispo_next
            btnLast = self.parent.btn_pdispo_last
        else:
            btnFirst = self.parent.btn_plot_first
            bntPrev = self.parent.btn_plot_prev
            btnNxt = self.parent.btn_plot_next
            btnLast = self.parent.btn_plot_last

        if int(total_page) == 1 or int(total_page) == 0:
            btnFirst.setEnabled(False)
            bntPrev.setEnabled(False)
            btnNxt.setEnabled(False)
            btnLast.setEnabled(False)
        elif int(total_page) == int(page_active):
            btnFirst.setEnabled(True)
            bntPrev.setEnabled(True)
            btnNxt.setEnabled(False)
            btnLast.setEnabled(False)
        elif int(page_active) == 1:
            btnFirst.setEnabled(False)
            bntPrev.setEnabled(False)
            btnNxt.setEnabled(True)
            btnLast.setEnabled(True)
        else:
            btnFirst.setEnabled(True)
            bntPrev.setEnabled(True)
            btnNxt.setEnabled(True)
            btnLast.setEnabled(True)

    def firstPageGrid(self, type):
        if type == "pdispo":
            self.loadPDispo()
        else:
            self.loadPLot()

    def prevPageGrid(self, type):
        pageActive = self.getPageActive(type) - 1
        start = (int(pageActive) - 1) * int(self.page_limit)
        if type == "pdispo":
            self.loadPDispo(start, pageActive)
        else:
            self.loadPLot(start, pageActive)

    def nextPageGrid(self, type):
        pageActive = self.getPageActive(type)
        start = int(pageActive) * int(self.page_limit)
        if type == "pdispo":
            self.loadPDispo(start, pageActive + 1)
        else:
            self.loadPLot(start, pageActive + 1)

    def lastPageGrid(self, type):
        pageActive = self.getTotalPage(type)
        start = (int(pageActive) - 1) * int(self.page_limit)
        if type == "pdispo":
            self.loadPDispo(start, pageActive)
        else:
            self.loadPLot(start, pageActive)

    def setPage(self, type, action):
        if action == "prev":
            self.prevPageGrid(type)
        elif action == "first":
            self.firstPageGrid(type)
        elif action == "next":
            self.nextPageGrid(type)
        else:
            self.lastPageGrid(type)

    def getPageActive(self, type):
        if type == "pdispo":
            pagination = self.parent.page_pdispo.text()
        else:
            pagination = self.parent.page_plot.text()

        pos1 = pagination.find("Page") + len("Page ")
        pos2 = pagination.find("/")

        return int(pagination[pos1:pos2])

    def getTotalPage(self, type):
        if type == "pdispo":
            pagination = self.parent.page_pdispo.text()
        else:
            pagination = self.parent.page_plot.text()

        pos1 = pagination.find("/") + 1

        return int(pagination[pos1:])

    def addPLot(self, type):
        table = self.getTablePDispo()
        data = self.getSelectedData(table)

        if type == "select" and not data:
            QMessageBox.warning(self.parent, "Erreur", "Veuillez sélectionner au moins une parcelle à ajouter au lot dans la liste de gauche !",
                                QMessageBox.Ok)
            return

        if type == "all":
            # data = self.getDataPDispo(start=0, is_all=True)["data"]
            data = self.getDataFicheDispo()["data"]

        self.data_plot.extend(data)

        self.data_plot.sort(key=itemgetter('id'))

        self.initParams(reload=True)

    def deletePLot(self, type):
        table = self.getTablePLot()
        data = self.getSelectedData(table)

        if type == "select" and not data:
            QMessageBox.warning(self.parent, "Erreur", "Veuillez sélectionner au moins une parcelle à retirer du lot dans la liste de droite !",
                                QMessageBox.Ok)
            return

        if type == "all":
            self.resetDataPLot()
        else:
            for dt in data:
                self.data_plot.remove(dt)

            self.data_plot.sort(key=itemgetter('id'))

        self.initParams(reload=True)

    def getSelectedData(self, table):
        items = table.selectedItems()

        return [it.data for it in items] if len(items) != 0 else None

    def getParcelleLot(self):
        return [item["id"] for item in self.data_plot]

    def selectParcelle(self, checked):
        if checked:
            p_layer = self.db.getLayerParcelle()
            if not p_layer:
                QMessageBox.warning(None, "Erreur",
                                    'Couche Parcelle non trouvée.',
                                    QMessageBox.Ok)

                self.parent.btn_select_parc.setChecked(False)
                return

            tool = infoPointTool(self.db.getCanvas(), self.parent.btn_select_parc, self.setResultParcelle, [p_layer])
            self.db.getCanvas().setMapTool(tool)
            QApplication.setOverrideCursor(Qt.ArrowCursor)
        else:
            self.db.getIface().actionPan().trigger()

    def setResultParcelle(self, result):
        if len(result) > 0:
            id_parcelle = result[0].mFeature.attribute("id")

            if self.isParcelleNotInList(id_parcelle):
                self.data_plot.append({"id": id_parcelle})

            self.data_plot.sort(key=itemgetter('id'))
            self.initParams(reload=True)

    def isParcelleNotInList(self, id_parcelle):
        for dt in self.data_plot:
            if dt['id'] == id_parcelle:
                self.data_plot.remove({"id": id_parcelle})
                return False

        return True