from ..utils.db import Db

class Data:

    def __init__(self):
        self.db = Db()

    def executeSql(self, query):
        res = self.db.selectAsArray(query)

        if not res or len(res) == 0:
            return False

        return res