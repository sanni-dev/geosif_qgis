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
from PyQt5 import uic, QtWidgets
from PyQt5.QtWidgets import qApp
from PyQt5.QtCore import Qt
from config import Config

oConf = Config()
FORM_CLASS, _ = uic.loadUiType(os.path.join(oConf.getUIDir(), 'bureau/dialog_progress_bar.ui'))


class DialogProgressBar(QtWidgets.QDialog, FORM_CLASS):
    def __init__(self):
        super(DialogProgressBar, self).__init__()
        self.setupUi(self)

        self.setWindowFlag(Qt.WindowCloseButtonHint, False)
        self.show()

    def setTitle(self, title=""):
        self.title.setText(title)

    def updateProgress(self, compteur, total, steps, totalSteps):
        valuePerSteps = 100 / totalSteps

        progress = int(((steps - 1) * valuePerSteps) + (compteur * valuePerSteps / total))

        self.progressBar.setValue(progress)
        qApp.processEvents()