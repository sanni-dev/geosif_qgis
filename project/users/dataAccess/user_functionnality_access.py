import os
import json

from config import Config
from project.utils.db import Db

class UserAccess:

    def __init__(self):
        self.db = Db()
        self.config = Config()

    def isAllowed(self, access):
        id_group = self.config.getUserGroupe()

        if id_group == False:
            return True

        sql = """
            SELECT access FROM groupe
            WHERE id = %s
        """% (id_group)

        res = self.db.selectAsArray(sql)

        if res and res[0]['access']:
            access_json = res[0]['access']

            for category, items in access_json.items():
                if access in items:
                    return items[access]
                else:
                    return True

        return True