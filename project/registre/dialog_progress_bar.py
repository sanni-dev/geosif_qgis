# -*- coding: utf-8 -*-

import os

from PyQt5 import (
    uic
)
from PyQt5.QtWidgets import (
    QDialog,
    qApp
)
from PyQt5.QtCore import (
    Qt
)

pluginPath = os.path.split(os.path.dirname(__file__))[0]
FORM_CLASS, _ = uic.loadUiType(os.path.join(pluginPath, '..', 'ui', 'registre', 'dialog_progress_bar.ui'))


class DialogProgressBar(QDialog, FORM_CLASS):

    def __init__(self):
        super(DialogProgressBar, self).__init__()
        self.setupUi(self)
        
        self.setWindowFlag(Qt.WindowCloseButtonHint, False)
        self.show()
        
    def updateProgress(self, compteur, total):
        progress = int(compteur * 100 / total)
        self.progressBar.setValue(progress)
        qApp.processEvents()
        
    def getValue(self):
        return self.progressBar.value()