# -*- coding: utf-8 -*-

import os
import shutil

from config import Config


class ImportFiles:

    lstFiles = ['gestion_error.json']

    def __init__(self, srcDir):
        self.config = Config()
        self.srcDir = srcDir
    
    def getDirConfig(self):
        return self.config.getDirConfig()
    
    def launch(self):
        for file in self.lstFiles:
            srcFile = os.path.join(self.srcDir, file)
            if not os.path.exists(srcFile):
                continue

            destFile = os.path.join(self.getDirConfig(), file)

            shutil.copy(srcFile, destFile)

        return True