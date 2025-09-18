# -*- coding: utf-8 -*-

import os
import ftputil

from .util import Util


class FTP:

    def __init__(self, dctParams):
        self.HOST = dctParams['host']
        self.USER = dctParams['user']
        self.PASSWORD = dctParams['password']

        self.util = Util()

    def download(self, lstDir):
        try:
            with ftputil.FTPHost(self.HOST, self.USER, self.PASSWORD) as ftp:
                for dctDir in lstDir:
                    remoteDir = dctDir['remote']
                    destDir = dctDir['dest']

                    if not (remoteDir and destDir):
                        continue

                    for root, dirs, files in ftp.walk(remoteDir , topdown=True):
                        for name in files:
                            path = ftp.path.join(root, name)
                            ftp.download(path, self.formatPath(os.path.join(destDir, name)))

        except Exception as e:
            print(e)
            return False
        
        return True
    
    def upload(self, lstFiles):
        try:
            with ftputil.FTPHost(self.HOST, self.USER, self.PASSWORD) as ftp:
                for dctFile in lstFiles:
                    source = dctFile['source']
                    target = dctFile['target']

                    if not (source and target):
                        continue
                    targetDir = os.path.split(target)[0]

                    ftp.makedirs(targetDir, exist_ok=True)

                    ftp.upload(source, target)

        except Exception as e:
            print(e)
            return False
        
        return True

    def downloadFiles(self, lstFiles):
        try:
            with ftputil.FTPHost(self.HOST, self.USER, self.PASSWORD) as ftp:
                for dctFiles in lstFiles:
                    remoteFile = dctFiles['remote']
                    destFile = dctFiles['dest']

                    if not (remoteFile and destFile):
                        continue
                    
                    ftp.download(remoteFile, self.formatPath(destFile))

        except Exception as e:
            print(e)
            return False
        
        return True
    
    def downloadFilesOfParcelles(self, lstDir):
        try:
            with ftputil.FTPHost(self.HOST, self.USER, self.PASSWORD) as ftp:
                for dctDir in lstDir:
                    remoteDir = dctDir['remote']
                    destDir = dctDir['dest']

                    if not (remoteDir and destDir):
                        continue

                    for root, dirs, files in ftp.walk(remoteDir , topdown=True):
                        for name in files:
                            remotePath = ftp.path.join(root, name)
                            # print("REMOTEPATH: ",remotePath)

                            dstDir = os.path.join(destDir, root)
                            # print("DST DIR: ",dstDir)
                            if not os.path.isdir(dstDir):
                                try:
                                    os.makedirs(dstDir, exist_ok=True)
                                except Exception as e:
                                    print(e)
                                    continue                                    

                            ftp.download(remotePath, self.formatPath(os.path.join(dstDir, name)))

        except Exception as e:
            print(e)
            return False
        
        return True
    

    def downloadFilesOfFiche(self, lstDir):
        try:
            with ftputil.FTPHost(self.HOST, self.USER, self.PASSWORD) as ftp:
                for dctDir in lstDir:
                    remoteDir = dctDir['remote']
                    destDir = dctDir['dest']

                    if not (remoteDir and destDir):
                        continue

                    for root, dirs, files in ftp.walk(remoteDir , topdown=True):
                        for name in files:
                            remotePath = ftp.path.join(root, name)
                            # print("REMOTEPATH: ",remotePath)

                            # dstDir = os.path.join(destDir, root)
                            # print("DST DIR: ",destDir)
                            if not os.path.isdir(destDir):
                                try:
                                    os.makedirs(destDir, exist_ok=True)
                                except Exception as e:
                                    print(e)
                                    continue                                    

                            ftp.download(remotePath, self.formatPath(os.path.join(destDir, name)))

        except Exception as e:
            print(e)
            return False
        
        return True
    
    def formatPath(self, path):
        return self.util.formatPath(path)