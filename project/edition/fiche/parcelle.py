# -*- coding: utf-8 -*-
import requests

from config import Config


class FicheParcelle:
    
    srv_update = 'api/parcelle/'

    def __init__(self, idParcelle): 
        self.idParcelle = idParcelle

        self.config = Config()

    def getIdParcelle(self):
        return self.idParcelle
    
    def update(self, dctData):
        try:
            response = requests.patch(self.getUrl(), headers=self.getHeaders(), json=dctData)
        except Exception as e:
            print(e)
            return False

        if response.status_code != 200:
            return False
        
        return response.json()
            
    def getUrl(self):
        return "{}{}/".format(
            self.getBackendUrl(),
            self.getIdParcelle()
        )

    def getHeaders(self):
        return {"Authorization": "Bearer {}".format(self.getToken())}
    
    def getBackendUrl(self):
        url_be = self.config.getBackendUrl()
        url = url_be if url_be.endswith("/") else "%s/" % url_be
        return "%s%s" % (url, self.srv_update)
    
    def getToken(self):
        return self.config.getUserToken()