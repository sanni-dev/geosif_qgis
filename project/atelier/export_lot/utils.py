# -*- coding: utf-8 -*-
import os 
import uuid
import shutil
import platform


class Utils:

    def __init__(self):
        pass

    @staticmethod
    def getUniqName():
        return uuid.uuid4().hex
    
    @staticmethod
    def createDir(dir):
        if not os.path.isdir(dir):
            os.mkdir(dir)
        return os.path.isdir(dir)

    @staticmethod
    def removeDir(dir):
        path = dir.replace("/", "\\")
        modified_path = r'\\?\ '.strip() + path if platform.system() == "Windows" else path
        shutil.rmtree(modified_path, ignore_errors=True)