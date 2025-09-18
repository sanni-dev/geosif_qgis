import os

from config import Config

from project.utils.db import Db

class IdLot:

    filename = "seq_id_lot"

    def __init__(self):
        self.config = Config()
        self.db = Db()

    def get(self, idBureau):
        curSeqIdLot = self.getCurrentValueSeqIdLot()
        if not curSeqIdLot:
            return False
        
        return '{}{}'.format(idBureau, str(curSeqIdLot).zfill(4))

    def getCurrentValueSeqIdLot(self):
        filePath = self.getFilePathSeqIdLot()
        if not os.path.exists(filePath):
            return self.createFileSeqIdLot()
        
        seqIdLot = self.readFileSeqIdLot()
        if not seqIdLot:
            return False
        
        if not self.isValidSeqIdLot(seqIdLot):
            print('error-seq-id-lot: {}'.format(seqIdLot))
            return False
        
        curSeqIdLot = seqIdLot + 1
        return curSeqIdLot if self.writeSeqIdLot(curSeqIdLot) else False

    def getFilenameSeqIdLot(self):
        app = 'AT' if self.isAtelier() else 'BL'
        return 'seq_id_lot_{}.txt'.format(app)
    
    def getFilePathSeqIdLot(self):
        return os.path.join(self.config.getDirConfig(), self.getFilenameSeqIdLot())
    
    def getATLastSeqIdLot(self):
        return self.config.getATLastSeqIdLot()
    
    def isBureau(self):
        return self.config.isBureau()
    
    def isAtelier(self):
        return self.config.isAtelier()
    
    def createFileSeqIdLot(self):
        seqBdd = self.getNextSequenceBdd()
        if self.isAtelier():
            curSeqIdLot = seqBdd if seqBdd else 1
        else:
            startSeqBur = int(self.getATLastSeqIdLot()) + 1
            curSeqIdLot = seqBdd if seqBdd and seqBdd > startSeqBur else startSeqBur

        return curSeqIdLot if self.writeSeqIdLot(curSeqIdLot) else False
    
    def writeSeqIdLot(self, curSeqIdLot):
        try:
            with open(self.getFilePathSeqIdLot(), 'w') as file:
                file.write(str(curSeqIdLot))
        except Exception as e:
            print(e)
            return False
        
        return True
    
    def readFileSeqIdLot(self):
        try:
            with open(self.getFilePathSeqIdLot(), 'r') as file:
                content = file.read()
        except Exception as e:
            print(e)
            return False
        
        content = content.strip()
        return int(content) if content else False

    def isValidSeqIdLot(self, seqIdLot=None):
        if not os.path.exists(self.getFilePathSeqIdLot()):
            return True
        
        if seqIdLot is None:
            seqIdLot = self.readFileSeqIdLot()

        if not seqIdLot:
            return False
        
        if self.isAtelier():
            return seqIdLot < self.getATLastSeqIdLot()
        
        return seqIdLot >= self.getATLastSeqIdLot()

    def getNextSequenceBdd(self):
        sql = "SELECT nextval('sys_id_lot') as seq_lot"
        res = self.db.selectAsArray(sql)
        return int(res[0]['seq_lot']) if res else False