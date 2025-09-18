from project.utils.db import Db
from project.utils.util import Util
from qgis.utils import iface
from PyQt5.QtWidgets import QMessageBox
from qgis.core import Qgis as QGis

class RefreshView:

    def __init__(self):
        self.util = Util() 
        self.db = Db()
        self.iface = iface

    def launch(self):
        reply = QMessageBox.question(None, 'Confirmation',
                                           "Cette operation va prendre plusieurs minutes, souhaitez vous continuer ?",
                                           QMessageBox.Yes | QMessageBox.No, QMessageBox.No)

        if reply == QMessageBox.Yes:
            self.setLoadingCursor()
            if self.executeSql():
                self.setNormalCursor()
                self.showMessage('Materialized view mis à jour avec succès.')
            else:
                self.setNormalCursor()
                self.showError('Erreur durant la mise à jour de Materialized view.')

    def setLoadingCursor(self):
        self.util.setLoadingCursor()
    
    def setNormalCursor(self):
        self.util.setNormalCursor()
    
    def showMessage(self, msg):
        self.iface.messageBar().pushMessage(msg, level=QGis.Success, duration=5)

    def showError(self,msg):
        self.iface.messageBar().pushMessage(msg, level=QGis.Warning, duration=5)

    def executeSql(self):
        sql = """
            REFRESH MATERIALIZED VIEW public.vm_list_lot;
            REFRESH MATERIALIZED VIEW public.vm_list_bureau;
            REFRESH MATERIALIZED VIEW public.vm_data_chart_bureau;
            REFRESH MATERIALIZED VIEW public.vm_data_chart_lot;
            REFRESH MATERIALIZED VIEW public.vm_data_pie;
            REFRESH MATERIALIZED VIEW public.vm_data_table_certifie;
            REFRESH MATERIALIZED VIEW public.vm_data_table_certifiable;
            REFRESH MATERIALIZED VIEW public.vm_data_table_valid;
            REFRESH MATERIALIZED VIEW public.vm_data_table_erreur;
            REFRESH MATERIALIZED VIEW public.vm_data_table_opp;
            REFRESH MATERIALIZED VIEW public.vm_data_table_cqi;
        """

        res = self.db.query(sql)

        if res:
            return True
        
        return False
        