# -*- coding: utf-8 -*-

import os
import uuid

from config import Config
from project.utils.ftp import FTP
from project.atelier.export_lot.utils import Utils


class MainImportAttachment:

    root = 'geosif'
    debug = False

    def __init__(self):
        self.config = Config()

    def getRoot(self):
        return self.root

    def setBureau(self, dctBureau):
        self.dctBureau = dctBureau

    def getBureau(self):
        return self.dctBureau

    def importAttachment(self, lstData):
        tmpDir = self.createTemporaryDir()
        if not tmpDir:
            print('create-temporary-dir-failed')
            return False

        lstData = self.downloadAttachment(lstData, tmpDir)
        if not lstData:
            print('download-attachment-failed')
            return False

        lstFiles = self.uploadAttachment(lstData)

        if not self.debug:
            Utils.removeDir(tmpDir)

        return lstFiles

    def createTemporaryDir(self):
        if self.debug:
            return 'D:/tmp/import_attachment'

        configTmpDir = self.getConfigTemporaryDir()
        if not os.path.isdir(configTmpDir):
            print('no-config-temporary-dir')
            return False

        dirname = uuid.uuid4().hex

        dir = '{}/{}'.format(
            configTmpDir,
            dirname
        )

        os.makedirs(dir, exist_ok=True)
        return dir if os.path.isdir(dir) else False

    def getConfigTemporaryDir(self):
        return self.config.getTemporaryDir()

    def getParamsFtpKobo(self):
        return self.config.getParamsFtpKobo()

    def downloadAttachment(self, lstData, tmpDir):
        for i in range(len(lstData)):
            dctData = lstData[i]

            destDir = '{}/{}'.format(
                tmpDir,
                dctData['path_form_data']
            )

            if not self.createDir(destDir):
                print('create dest dir %s failed' % destDir)
                return False

            remote = '/{}/attachments/{}'.format(
                self.getRoot(),
                dctData['path_form_data']
            )

            dctData['dest'] = destDir
            dctData['remote'] = remote

            lstData[i] = dctData

        try:
            oFTP = FTP(self.getParamsFtpKobo())
            return lstData if oFTP.download(lstData) else False
        except Exception as e:
            print(e)
            return False

    def createDir(self, dir):
        os.makedirs(dir, exist_ok=True)
        return os.path.isdir(dir)

    def getParamsFtpBureau(self):
        return self.config.getParamsFtpBureau()

    def uploadAttachment(self, lstData):
        lstFiles = []

        dctBureau = self.getBureau()

        for i in range(len(lstData)):
            dctData = lstData[i]

            srcDir = dctData['dest']
            idParcelle = dctData['id_parcelle']
            if not idParcelle:
                continue

            targetDir = '{}/{}/{}/attachments'.format(
                dctBureau['nom'],
                idParcelle,
                self.getRoot()
            )

            for file in os.listdir(srcDir):
                srcFile = os.path.join(srcDir, file)
                if os.path.isdir(srcFile):
                    continue

                lstFiles.append({
                    'kobo_form_data_id': dctData['kobo_form_data_id'],
                    'media_file': '{}/attachments/{}/{}'.format(
                        self.getRoot(),
                        dctData['path_form_data'],
                        file
                    ),
                    'source': srcFile,
                    'target': '{}/{}/{}'.format(
                        targetDir,
                        dctData['path_form_data'],
                        file
                    )
                })

        oFTP = FTP(
            self.getParamsFtpBureau()
        )
        return lstFiles if oFTP.upload(lstFiles) else False
