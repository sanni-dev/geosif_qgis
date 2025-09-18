# -*- coding: utf-8 -*-

import os

from qgis.core import Qgis as QGis
from qgis.utils import iface

from PyQt5 import uic
from PyQt5.QtWidgets import (
    QDialog
)

from config import Config
from project.utils.util import Util
from .data import ImportAttachmentData
from .main import MainImportAttachment


oConf = Config()
FORM_CLASS, _ = uic.loadUiType(os.path.join(
    oConf.getUIDir(), 'import_attachment/dlg_import_attachment.ui'))


class DialogImportAttachment(QDialog, FORM_CLASS):

    def __init__(self):
        super(DialogImportAttachment, self).__init__()
        self.setupUi(self)

        self.data = ImportAttachmentData()
        self.util = Util()
        self.iface = iface

        self.setSignal()

    def setSignal(self):
        self.btn_cancel.clicked.connect(self.close)
        self.btn_import.clicked.connect(self.onImport)

    def show(self):
        super().show()

        self.loadComboLot()

    def loadComboLot(self):
        data = self.data.getListLot()

        cmb = self.cmb_lot
        cmb.clear()

        cmb.addItem('', '')
        for i, dt in enumerate(data):
            cmb.addItem(str(dt['val']), str(dt['id']))

        cmb.setCurrentIndex(0)

    def getBureau(self):
        return self.data.getBureau()

    def onImport(self):
        idLot = self.util.getValueCmb(self.cmb_lot)
        if not idLot:
            print('select-id-lot')
            return

        lstData = self.data.getDataLot(idLot)
        if not lstData:
            print('no-data-lot')
            self.showSuccess()
            return

        dctBureau = self.getBureau()
        if not dctBureau:
            print('no-data-bureau')
            self.showError()
            return

        self.setLoadingCursor()

        oMainImportAttachment = MainImportAttachment()
        oMainImportAttachment.setBureau(dctBureau)
        lstData = oMainImportAttachment.importAttachment(lstData)
        if not lstData:
            self.setNormalCursor()
            print('upload-attachment failed')
            self.showError()
            return

        if not self.data.addKoboDocAttachments(lstData):
            print('save-kobo-doc-attachment-failed')
            self.showError()
        else:
            self.showSuccess()

        self.setNormalCursor()
        self.close()

    def setLoadingCursor(self):
        self.util.setLoadingCursor()

    def setNormalCursor(self):
        self.util.setNormalCursor()

    def showSuccess(self):
        self.iface.messageBar().pushMessage(
            u"Données importées.", level=QGis.Success, duration=5)

    def showError(self):
        self.iface.messageBar().pushMessage(
            u"Erreur lors de l'import des données.", level=QGis.Critical, duration=5)
