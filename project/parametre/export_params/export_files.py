# -*- coding: utf-8 -*-

import os
import shutil

from config import Config


class ExportFiles:

    lstFiles = ['gestion_error.json']

    def __init__(self, destDir):
        self.config = Config()
        self.destDir = destDir
    
    def getDirConfig(self):
        return self.config.getDirConfig()
    
    def launch(self):
        for file in self.lstFiles:
            srcFile = os.path.join(self.getDirConfig(), file)
            if not os.path.exists(srcFile):
                continue

            destFile = os.path.join(self.destDir, file)

            shutil.copy(srcFile, destFile)

        return True