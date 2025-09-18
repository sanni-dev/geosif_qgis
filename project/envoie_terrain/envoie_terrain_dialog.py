# -*- coding: utf-8 -*-
"""
/***************************************************************************
 connexionDialog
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

import os

from PyQt5 import uic
from PyQt5.QtWidgets import (QDialog)
from config import Config
from .data import EnvoieTerrainData
from project.utils.util import Util
from qgis.PyQt.QtWidgets import QMessageBox
from project.utils.maptools import Maptools
from .tables import Tables
from .progessbar_dialog import ProgressBarDialog
from project.transfert.sendonmobile import SendingProtocole
from project.transfert.transfert import Transfert

from project.utils.timertask import Timetask
from project.utils.logwriter import LogWriter

oConfig = Config()
pluginPath = os.path.split(os.path.dirname(__file__))[0]
uifile = "transfert_tablette.ui"
repository = "bureau" if oConfig.isBureau() else "atelier"
FORM_CLASS, _ = uic.loadUiType(os.path.join(pluginPath, '..', 'ui', repository, uifile))

class EnvoieTerrainDialog(QDialog, FORM_CLASS):
    modeDevHook = False # allow to generate data on hard drive (not need mobile)
    def __init__(self):
        """Constructor."""
        super(EnvoieTerrainDialog, self).__init__(None)
        # Set up the user interface from Designer.
        # After setupUI you can access any designer object by doing
        # self.<objectname>, and you can use autoconnect slots - see
        # http://qt-project.org/doc/qt-4.8/designer-using-a-ui-file.html
        # #widgets-and-dialogs-with-auto-connect
        self.setupUi(self)
        self.config = Config()
        self.util = Util()
        self.maptools = Maptools()

        self.btn_select_lot.hide()
        self.data = EnvoieTerrainData(self.config)
        self.tables = Tables(self)
        self.setSignal()

    def setSignal(self):
        if self.config.isBureau():
            self.setSignalBureau()
        else:
            self.setSignalAT()
        self.tables.setSignal()

    def getIdLot(self):
        return self.idlot

    def setIdLot(self, idlot):
        self.idlot = idlot

    def setSignalBureau(self):
        self.btn_sendlot.clicked.connect(self.onClickSend)
        self.btn_cancel.clicked.connect(self.onClickCancel)

    def setSignalAT(self):
        self.btn_send.clicked.connect(self.onClickSend)
        self.btn_cancel.clicked.connect(self.onClickCancel)
        self.cmb_bureau.currentIndexChanged.connect(self.onChangeBureau)

    def onChangeBureau(self):
        pass

    def getValueCombo(self, cmb):
        return cmb.itemData(cmb.currentIndex())

    def showDialog(self):
        self.tables.initParams()
        self.exec_()

    def loadComboBureau(self):
        data = self.data.getDataBureau()

        if data == False :
            self.cmb_bureau.clear()
            return False

        cmb = self.cmb_bureau
        cmb.clear()

        cmb.addItem('', '')
        for i, dt in enumerate(data):
            cmb.addItem(str(dt['val']), str(dt['id']))

        cmb.setCurrentIndex(0)

    def getMessageRetourConfirmation(self):
        return u"Les données KOBO et QFIELD de ces lots dans la tablette seront effacées.\n Voulez-vous continuer ?"

    def getMessageReconnaissance(self):
        return u"Les données QFIELD de ces lots dans la tablette seront effacées. Voulez-vous continuer?"

    def isRetour(self):
        return self.rd_retour.isChecked()

    def getMessageConfirmation(self):
        if self.isRetour():
            return self.getMessageRetourConfirmation()
        else:
            return self.getMessageReconnaissance()

    def isMobileConnected(self):
        if self.modeDevHook:
            return True
        oSend = SendingProtocole()
        oSend.setADB(self.config.getADBPath())
        return oSend.isMobileConnected()

    def onClickSend(self):
        oLogWriter = LogWriter("C:/tmp/geosif-v2")
        oTimetaskGeneral = Timetask()
        oTimetaskGeneral.start()
        oLogWriter.write("------------Start sending retour ---- \n ")
        idsLot = self.tables.getParcelleLot()

        if len(idsLot) == 0:
            QMessageBox.warning(self, "Erreur",
                                "Veuillez ajouter au moins un lot !",
                                QMessageBox.Ok)
            return

        if not self.isMobileConnected():
            QMessageBox.warning(None, "Erreur", u"La tablette n'est pas connectée ou n'est pas en mode développeur", QMessageBox.Ok)
            return False

        reply = QMessageBox.question(None, 'Confirmation',
                                           self.getMessageConfirmation(),
                                           QMessageBox.Yes | QMessageBox.No, QMessageBox.No)

        if reply == QMessageBox.No:
            self.close()
            return False

        progress = ProgressBarDialog()
        total = len(idsLot)
        compteur = 0

        adata = []
        asheetfolder = []
        for idlot in idsLot:
            progress.updateProgress(compteur, total)
            self.setIdLot(idlot)
            self.maptools.openLot(idlot)
            if self.isRetour():
                resultRetour = self.launchRetour()
                if resultRetour:
                    data = resultRetour[0]
                    sheetfolder = resultRetour[1]
                    adata += data
                    asheetfolder += sheetfolder
            else:
                self.launchReconnaissance()
            compteur += 1

        if self.isRetour():
            oTimetask = Timetask()
            oTimetask.start()
            oLogWriter.write("sendKoboForms start")
            self.sendKoboForms(adata, asheetfolder)
            duration = oTimetask.stop()
            oLogWriter.write("sendKoboForms duration %s ---- \n " % duration)

        durationgeneral = oTimetaskGeneral.stop()
        oLogWriter.write("------------END sending retour duration %s ---- \n " % durationgeneral)
        progress.close()
        self.close()
        self.rebootDevice()

    def sendKoboForms(self, data, asheetfolder):
        oTransfert = Transfert()
        oTransfert.setModeDevHook(self.modeDevHook)
        oTransfert.sendKoboForms(data, asheetfolder)

    def rebootDevice(self):

        QMessageBox.information(
            None, "Information",
            u"Transfert terminée avec succès, votre tablette va redémarrer automatiquement",
            QMessageBox.Ok
        )

        if self.modeDevHook:
            return True

        oSendingProtocole = SendingProtocole()
        oSendingProtocole.setADB(self.config.getADBPath())
        oSendingProtocole.rebootDevice()

    def launchRetour(self):
        oTransfert = Transfert()
        oTransfert.setModeDevHook(self.modeDevHook)
        oTransfert.setLotId(self.getIdLot())
        return oTransfert.launchRetour()

    def launchReconnaissance(self):
        oTransfert = Transfert()
        oTransfert.setModeDevHook(self.modeDevHook)
        oTransfert.setLotId(self.getIdLot())
        oTransfert.launchReconnaissance()

    def showConfirmationMessageBox(self, message):
        oMessageBox = QMessageBox()
        oMessageBox.setText(message)
        oMessageBox.setWindowTitle("Confirmation.")
        oMessageBox.setIcon(QMessageBox.Question)
        btnOui = oMessageBox.addButton("Oui", QMessageBox.YesRole)
        btnNon = oMessageBox.addButton("Non", QMessageBox.NoRole)
        oMessageBox.exec_()
        bolOk = False
        if oMessageBox.clickedButton() == btnOui:
            bolOk = True
        return bolOk

    def onClickCancel(self):
        self.close()

    def closeEvent(self, event):
        self.close()