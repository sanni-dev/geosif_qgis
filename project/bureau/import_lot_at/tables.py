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
from qgis.utils import iface
import math
import os
from operator import itemgetter
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (QApplication, QHeaderView, QTableView, QAbstractItemView, QTableWidgetItem,
                             QWidget, QHBoxLayout, QCheckBox, QMessageBox)

from project.utils.util import Util
# from .info_point_tool import infoPointTool

class Tables:
    filter = {}
    page_limit = 20
    data_plot = []

    def __init__(self, parent):
        self.parent = parent
        # self.data = parent.data
        # self.maptools = parent.maptool
        self.config = parent.config
        self.setHeaderPDispo()
        self.setHeaderPLot()
        self.initParams()
        # Util().setIconButton(self.parent.btn_select_lot, "mActionSelectRectangle.png", isFlat=False)

    def setSignal(self):
        self.parent.btn_pdispo_first.clicked.connect(lambda: self.setPage("first"))
        self.parent.btn_pdispo_prev.clicked.connect(lambda: self.setPage("prev"))
        self.parent.btn_pdispo_next.clicked.connect(lambda: self.setPage("next"))
        self.parent.btn_pdispo_last.clicked.connect(lambda: self.setPage("last"))

        self.parent.btn_send_all.clicked.connect(lambda: self.addPLot("all"))
        self.parent.btn_send.clicked.connect(lambda: self.addPLot("select"))
        self.parent.btn_remove.clicked.connect(lambda: self.deletePLot("select"))
        self.parent.btn_remove_all.clicked.connect(lambda: self.deletePLot("all"))

        # tool map selection
        # self.parent.btn_select_lot.clicked.connect(self.selectLot)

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

    def initParams(self, reload=False, datas=None):
        self.initPagging()
        self.initTablePDispo()

        if not reload:
            self.resetDataPLot()

        self.loadPDispo(datas=datas, limit=self.page_limit)
        self.loadPLot()

    def initTablePDispo(self):
        table = self.getTablePDispo()
        table.setRowCount(0)

    def initTablePLot(self):
        table = self.getTablePLot()
        table.setRowCount(0)

    def getLotDirectory(self):
        return self.config.getDirLot()

    def loadPDispo(self, start=0, page_active=1, datas=None, limit=None):
        table = self.getTablePDispo()
        lot_directory = self.getLotDirectory()

        if not lot_directory:
            data = {
                "data": [],
                "total": 0
            }
        else:
            data = self.getDataPDispo(start, limit, lot_directory, datas)

        # print("data in load: ",data)

        total_page = math.ceil(int(data["total"]) / int(self.page_limit))

        if total_page == 0:
            page_active = 0

        self.loadGrid(table, data["data"])
        self.setPaggingGrid(page_active, total_page)
        self.enablePagging(total_page, page_active)

    # def loadPDispo(self, start=0, page_active=1):
    #     table = self.getTablePDispo()
    #     data = self.getDataPDispo(start)

    #     total_page = math.ceil(int(data["total"]) / int(self.page_limit))

    #     if total_page == 0:
    #         page_active = 0

    #     self.loadGrid(table, data["data"])
    #     self.setPaggingGrid(page_active, total_page)
    #     self.enablePagging(total_page, page_active)

    def loadPLot(self, start=0, page_active=1):
        table = self.getTablePLot()
        data = self.getDataPLot(start)
        # print("data plot: ",data)

        total_page = math.ceil(int(data["total"]) / int(self.page_limit))

        if total_page == 0:
            page_active = 0

        self.loadGrid(table, data["data"])

    def loadGrid(self, table, data):
        if len(data) == 0:
            table.setRowCount(0)

        for i, dt in enumerate(data):
            table.setRowCount(i + 1)

            item0 = QTableWidgetItem(dt["libelle"])
            item0.setTextAlignment(Qt.AlignCenter)
            item0.setData(Qt.UserRole, i)
            item0.setFlags(Qt.ItemIsEnabled | Qt.ItemIsSelectable)
            item0.data = dt
            table.setItem(i, 0, item0)

    def reloadPDispo(self):
        self.initTablePDispo()
        self.loadPDispo()

    def getDataPDispo(self, start=0, limit=None, directory_lot=None, datas=None, isAll=False):
        lstData = []
        total = 0
        id = 1
        if directory_lot:
            if os.path.exists(directory_lot) and os.path.isdir(directory_lot):
                for dir_lot in os.listdir(directory_lot):
                    if os.path.isdir(os.path.join(directory_lot, dir_lot)):
                        lstData.append({'libelle':dir_lot, 'id':id})
                        id+=1

        if lstData:
            tmp_lst_data = lstData
            if datas:
                for data in datas:
                    for i in range(len(lstData)):
                        if lstData[i]['id'] == data['id']:
                            del lstData[i]
                            break

            total = len(lstData)
            # print("total: ", limit)
            if limit:
                lstData = lstData[start:limit]
            else:
                lstData = lstData[start: self.page_limit + start]

            if isAll:
                lstData = tmp_lst_data

        return {
            "data": lstData,
            "total": total
        }
        
    # def getDataPDispo(self, start, is_all=False):
    #     params = {
    #         "not_in": self.getParcelleLot(),
    #         "limit": self.page_limit,
    #         "start": start
    #     }

    #     return self.data.getDataPDispo(params, is_all)

    def getDataPLot(self, start):
        data = {
            "data": self.data_plot[start: self.page_limit + start],
            "total": len(self.data_plot)
        }

        return data

    def setPaggingGrid(self, page_active, total_page):
        pagination = "Page %s / %s " % (page_active, total_page)
        self.parent.page_pdispo.setText(pagination)

    def initPagging(self):
        pagination = self.parent.page_pdispo
        btnFirst = self.parent.btn_pdispo_first
        bntPrev = self.parent.btn_pdispo_prev
        btnNxt = self.parent.btn_pdispo_next
        btnLast = self.parent.btn_pdispo_last

        pagination.setText("Page 0 / 0")
        btnFirst.setEnabled(False)
        bntPrev.setEnabled(False)
        btnNxt.setEnabled(False)
        btnLast.setEnabled(False)

    def enablePagging(self, total_page, page_active):
        btnFirst = self.parent.btn_pdispo_first
        bntPrev = self.parent.btn_pdispo_prev
        btnNxt = self.parent.btn_pdispo_next
        btnLast = self.parent.btn_pdispo_last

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

    def firstPageGrid(self):
        self.loadPDispo()

    def prevPageGrid(self):
        pageActive = self.getPageActive() - 1
        start = (int(pageActive) - 1) * int(self.page_limit)
        self.loadPDispo(start, pageActive)

    def nextPageGrid(self):
        pageActive = self.getPageActive()
        start = int(pageActive) * int(self.page_limit)
        self.loadPDispo(start, pageActive + 1)

    def lastPageGrid(self):
        pageActive = self.getTotalPage()
        start = (int(pageActive) - 1) * int(self.page_limit)
        self.loadPDispo(start, pageActive)

    def setPage(self, action):
        if action == "prev":
            self.prevPageGrid()
        elif action == "first":
            self.firstPageGrid()
        elif action == "next":
            self.nextPageGrid()
        else:
            self.lastPageGrid()

    def getPageActive(self):
        pagination = self.parent.page_pdispo.text()
        pos1 = pagination.find("Page") + len("Page ")
        pos2 = pagination.find("/")

        return int(pagination[pos1:pos2])

    def getTotalPage(self):
        pagination = self.parent.page_pdispo.text()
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
            lot_directory = self.getLotDirectory()

            if not lot_directory:
                data = {
                    "data": [],
                    "total": 0
                }
            else:
                data = self.getDataPDispo(directory_lot=lot_directory, isAll=True)["data"]

        # print("data in add: ",data)

        self.data_plot.extend(data)
        self.data_plot.sort(key=itemgetter('id'))
        self.initParams(reload=True, datas=self.data_plot)

    def deletePLot(self, type):
        table = self.getTablePLot()
        data = self.getSelectedData(table)

        if type == "select" and not data:
            QMessageBox.warning(self.parent, "Erreur", "Veuillez sélectionner au moins un lot à retirer dans la liste de droite !",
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
    
    def getFolderLot(self):
        return [item["libelle"] for item in self.data_plot]

    def getLayerLot(self):
        return self.maptools.getLayerFromTable("lot")

    def selectLot(self, checked):
        if checked:
            p_layer = self.getLayerLot()
            if not p_layer:
                QMessageBox.warning(None, "Erreur",
                                    'Couche Lot non trouvée.',
                                    QMessageBox.Ok)

                self.parent.btn_select_lot.setChecked(False)
                return

            tool = infoPointTool(iface.mapCanvas(), self.parent.btn_select_parc, self.setResultParcelle, [p_layer])
            iface.mapCanvas().setMapTool(tool)
            QApplication.setOverrideCursor(Qt.ArrowCursor)
        else:
            iface.actionPan().trigger()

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