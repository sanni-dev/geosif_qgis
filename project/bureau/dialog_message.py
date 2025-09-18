# -*- coding: utf-8 -*-
"""
/***************************************************************************
 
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
import unicodedata

from datetime import datetime
from os.path import expanduser

from PyQt5 import uic
from PyQt5.QtWidgets import (
    QDialog,
    QMessageBox,
    QFileDialog,
    QApplication
)
from PyQt5.QtGui import (
    QPixmap
)
from PyQt5.QtCore import (
    Qt
) 

from project.controle.controlonexportat import ControlOnExportAT
from project.bureau.dialog_progress_bar import DialogProgressBar
from project.utils.csv import UtilCsv
from config import Config

oConf = Config()
FORM_CLASS, _ = uic.loadUiType(os.path.join(oConf.getUIDir(), 'bureau/dialog_message.ui'))

class DialogMessage(QDialog, FORM_CLASS):
    def __init__(self, parent=None):
        """Constructor."""
        super(DialogMessage, self).__init__(None)
        # Set up the user interface from Designer.
        # After setupUI you can access any designer object by doing
        # self.<objectname>, and you can use autoconnect slots - see
        # http://qt-project.org/doc/qt-4.8/designer-using-a-ui-file.html
        # #widgets-and-dialogs-with-auto-connect
        self.setupUi(self)
        self.parent = parent
        self.setSignal()
        self.conf = Config()

    def setIdLot(self, idlot):
        self.idlot = idlot

    def getIdLot(self):
        return self.idlot

    def setBloquant(self, bBloquant):
        self.bBloquant = bBloquant
    
    def isBloquant(self):
        return self.bBloquant
    
    def setCallBack(self, callBack):
        self.callBack = callBack

    def setSignal(self):
        self.btn_ok.clicked.connect(self.onOk)         
        self.btn_export.clicked.connect(self.onExport) 

    def onOk(self):
        self.close()

        if self.isBloquant():
            #self.geosif.exportblDialog.reject()
            self.closeExportWin()
            return False

        self.callBack()

    def closeExportWin(self):
        self.parent.close()

    def onExport(self):
        dir = QFileDialog.getExistingDirectory( None, 
                                            u"Veuillez choisir le répertoire pour l'enregistrement des fichiers CSV.", 
                                            expanduser("~"), 
                                            QFileDialog.ShowDirsOnly)
        if not dir:
            return

        self.setLoadingCursor()
        self.oDialogProgressBar = DialogProgressBar() 
        QApplication.processEvents()

        lstErrorBloquant, lstErrorAvertissement = self.getListError()
        lstError = lstErrorBloquant if self.isBloquant() else lstErrorAvertissement

        bOk = self.launchExport(dir, lstError)
        if bOk:
            msg = "Export csv effectué avec succès"
        else:
            msg = "Erreur lors de l'export csv"

        self.setNormalCursor()
        self.showInfo(msg)

        if self.isBloquant():
            self.close()
            self.closeExportWin()
            #self.geosif.exportblDialog.reject()
            
    def getTitle(self):
        return 'Erreur' if self.isBloquant() else 'Avertissement'
    
    def getMessage(self):
        return 'Une erreur bloquante a été rencontrée.' if self.isBloquant() else 'Une erreur provoquant un avertissement a été rencontrée.'
    
    def getTextButton(self):
        return 'OK' if self.isBloquant() else 'Continuer'

    def setMessage(self):
        self.message.setText(self.getMessage()) 
    
    def setTitle(self):
        self.setWindowTitle(self.getTitle())
     
    def setTextButton(self):
        self.btn_ok.setText(self.getTextButton()) 

    def showDialog(self):
        self.setTitle()
        self.setMessage()
        self.setTextButton()
        self.setIcon()

        self.show()
    
    def getListError(self):
        oControl = ControlOnExportAT()
        oControl.setIdLot(self.getIdLot())
        return oControl.launch()

    def launchExport(self, dir, lstError):
        dateToday = self.getDateToday()

        bOk = True
        count = 0 

        for dctError in lstError:
            oCsv = UtilCsv(os.path.join(dir, self.getCsvFilename(dateToday, dctError['error'])))
            if not oCsv.addData(dctError['list_error']):
                bOk = False

            oCsv.close()

            count += 1 

            self.oDialogProgressBar.updateProgress(count, len(lstError))
        
        self.oDialogProgressBar.close()
        
        return bOk

    def getCsvFilename(self, dateToday, filename):
        return '%s_%s.csv' % (dateToday, self.formatFilename(filename)) 

    def formatFilename(self, filename):
        filename = ''.join((c for c in unicodedata.normalize('NFD', filename) if unicodedata.category(c) != 'Mn'))
        return filename.replace(' ', '_')
    
    def getDateToday(self):
        FORMAT="%m_%d_%Y-%H_%M_%S"
        d = datetime.now() 
        return d.strftime(FORMAT)  

    def showInfo(self, msg):
        QMessageBox.information(self,
                                "Information", 
                                msg,
                                QMessageBox.Ok)
    
    def getPluginDir(self):
        return self.conf.getPluginDir()

    def getIconDir(self):
        return os.path.join(self.getPluginDir(), 'icons')
    
    def getPathIcon(self):
        icon = 'critical.png' if self.isBloquant() else 'warning.png'
        return os.path.join(self.getIconDir(), icon)
    
    def setIcon(self):
        self.icon_pix_map.setPixmap(QPixmap(self.getPathIcon()))
    
    def setLoadingCursor(self):
        QApplication.setOverrideCursor(Qt.WaitCursor)
    
    def setNormalCursor(self):
        QApplication.restoreOverrideCursor() 