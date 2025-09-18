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


import os


from PyQt5 import uic
from PyQt5.QtWidgets import (
    QDockWidget,
    QFileDialog,
    QMessageBox,
    QApplication
)
from qgis.utils import iface
from PyQt5.QtCore import Qt

from .filter import Filter
from .tables import Tables
from .create_lot_db import CreateLotDb
from .nom_lot_dialog import NomLotDialog
from project.utils.maptools import Maptools

pluginPath = os.path.split(os.path.dirname(__file__))[0]
FORM_CLASS, _ = uic.loadUiType(os.path.join(pluginPath, '..', '..', 'ui', 'bureau', 'create_lot', 'create_lot_dialog.ui'))


class CreateLotDialog(QDockWidget, FORM_CLASS):
    dlg_width = 700
    dlg_height = 650

    def __init__(self, parent=None):
        """Constructor."""
        super(CreateLotDialog, self).__init__(None)
        # Set up the user interface from Designer.
        # After setupUI you can access any designer object by doing
        # self.<objectname>, and you can use autoconnect slots - see
        # http://qt-project.org/doc/qt-4.8/designer-using-a-ui-file.html
        # #widgets-and-dialogs-with-auto-connect
        self.setupUi(self)    

        self.db = CreateLotDb()
        self.filter = Filter(self)
        self.tables = Tables(self)
        
        self.setSignal()
        
    def setSignal(self):
        self.btn_cancel.clicked.connect(self.close)
        self.btn_create_lot.clicked.connect(self.onCreateLot)

        self.filter.setSignal()
        self.tables.setSignal()

    def showDialog (self):
        self.filter.initParams()
        self.tables.initParams()

        Maptools().showAllData()

        self.showDockWidget()

    def showDockWidget(self):
        iface.addDockWidget(Qt.TopDockWidgetArea, self)
        self.setFloating(True)

        geometry = self.geometry()
        x = geometry.x() + round(iface.mainWindow().width() / 2) - self.dlg_width
        y = round(iface.mainWindow().height() / 2) - round(self.dlg_height / 2)
        self.setGeometry(x, y, self.dlg_width, self.dlg_height)

    def closeEvent(self, event):
        self.db.getIface().actionPan().trigger()
        self.db.deleteHighlight()

    def onCreateLot(self):
        plot = self.tables.getParcelleLot()

        if len(plot) == 0:
            QMessageBox.warning(self, "Erreur",
                                "Veuillez ajouter au moins une parcelle dans le lot !",
                                QMessageBox.Ok)
            return

        NomLotDialog(self).showDialog(plot)

        
