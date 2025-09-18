# -*- coding: utf-8 -*-

from qgis.utils import iface
from qgis.core import (
    QgsRectangle
)

from project.transfert.map.mapreader import MapReader
from project.utils.db import Db
from project.utils.util import Util
import time


class Maptools:

    def __init__(self):
        self.db = Db()
        self.util = Util()

    def start(self, timer):
        self.starttime = timer

    def getDuration(self, msg):
        return True
        end_time = time.time()
        execution_time = end_time - self.starttime
        print("Execution %s " % msg, execution_time)
        self.start(end_time)

    def getLayerFromTable(self, table):
        oMapReader = MapReader()
        return oMapReader.getLayerFromTable(table)

    def getTableFromLayer(self, layer):
        oMapReader = MapReader()
        return oMapReader.getTableFromLayer(layer)
    
    def openLot(self, idLot):
        # self.start(time.time())
        if isinstance(idLot, list):
            idLot = "', '".join(idLot)

        self.filterLayersByLot(idLot)
        data = self.getExtentLot(idLot)

        if data == False:
            print("no geom in lot %s " % idLot)
            return False

        rect = QgsRectangle(data["minx"],
                            data["miny"],
                            data["maxx"],
                            data["maxy"])
        rect.scale(1.2)
        canvas = iface.mapCanvas()
        canvas.setExtent(rect)
        canvas.refresh()

    def getExtentLot(self, idlot):
        sql = """
             SELECT 
                min(st_xmin(geom)) as minx, 
                min(st_ymin(geom)) as miny, 
                max(st_xmax(geom)) as maxx, 
                max(st_ymax(geom)) as maxy 
             FROM lot WHERE id IN ('%s')  
        """ % idlot
        res = self.db.selectAsArray(sql)

        if res == False or len(res) == 0:
            return False

        return res[0]

    def getExtentAllLot(self):
        sql = """
             SELECT 
                min(st_xmin(geom)) as minx, 
                min(st_ymin(geom)) as miny, 
                max(st_xmax(geom)) as maxx, 
                max(st_ymax(geom)) as maxy 
             FROM lot 
        """
        res = self.db.selectAsArray(sql)

        if not res or len(res) == 0:
            return False

        if res[0]["minx"] is None:
            return False

        return res[0]

    def getParcellesInLot(self, idlot):
        sql = """
            SELECT DISTINCT p.id FROM parcelle p
            INNER JOIN lot_parcelle lp ON lp.id_parcelle = p.id 
            INNER JOIN lot l ON l.id = id_lot 
            WHERE l.id IN ('%s')
        """ % idlot

        res = self.db.selectAsArray(sql)
        if not res or len(res) == 0:
            return False
        data = []
        for parcelle in res:
            data.append(parcelle["id"])

        return data

    def filterLayersByLot(self, idlot):
        self.start(time.time())
        aParcelleIds = self.getParcellesInLot(idlot)

        self.getDuration("getParcellesInLot")
        oMapReader = MapReader()
        layerLot = oMapReader.getLayerFromTable("lot")
        if layerLot:
            value = "'%s'" % idlot
            expression = '"id" IN (%s)' % value
            layerLot.setSubsetString(expression)

        self.getDuration("Filter layer lot")
        aTable = self.util.getTableSysteme(self.db)

        for table in aTable:
            layer = oMapReader.getLayerFromTable(table)
            if not layer:
                print('layer not found %s' % table)
                continue

            self.addFilter(table, layer, aParcelleIds, idlot)
            self.getDuration("Filter table --> %s" % table)

    
    def addFilter(self, table, layer, aParcelleIds, idlot):

        if not aParcelleIds:
            aIds = False
        else:
            aIds = self.getListIds(table, aParcelleIds, idlot)

        if not aIds:
            value = "'no-data'"
            expression = '"id"  IN (%s)' % value
            layer.setSubsetString(expression)
            return False

        values = "'"+"','".join(aIds)+"'"
        expression = '"id"  IN (%s)' % values
        layer.setSubsetString(expression)

    def isFieldExistOnTable(self, table, field):
        sql = """
        SELECT count(column_name) as nbr FROM information_schema.columns WHERE table_schema = 'public' 
        AND table_name = '%s'   AND column_name = '%s' 
        """ % (table, field)

        res = self.db.selectAsArray(sql)
        return False if res[0]["nbr"] == 0 else True

    def getListIds(self, table, aParcelleIds, idlot):
        if table == "parcelle":
            return aParcelleIds

        strWhereIdParcelle = "','".join(aParcelleIds)

        if self.isFieldExistOnTable(table, "id_parcelle"):
            sql = """
                SELECT DISTINCT d.id FROM {0} as d, (
                    SELECT l.id, l.geom FROM lot l where l.id IN ('{2}')
                ) as f 
                WHERE d.id_parcelle IN ('{1}') or (
                    d.id_parcelle is null 
                    and st_intersects(d.geom, f.geom) 
                )
            """.format(
                table,
                strWhereIdParcelle,
                idlot
            )
        else:
            sql = """
                SELECT DISTINCT d.id FROM {0} as d, (
                    SELECT l.id, l.geom FROM lot l where l.id IN ('{2}')
                ) as f  
                WHERE st_intersects(d.geom, f.geom)  
            """.format(
                table,
                strWhereIdParcelle,
                idlot
            )

        result = self.db.selectAsArray(sql)
        if not result or len(result) == 0:
            return False

        aResult = []
        for data in result:
            aResult.append(data["id"])

        return aResult

    def showAllData(self):
        self.removeFilters()
        self.zoomOnAllLot()

    def zoomOnAllLot(self):

        data = self.getExtentAllLot()

        if not data:
            print("no geom in lot")
            return False

        rect = QgsRectangle(data["minx"],
                            data["miny"],
                            data["maxx"],
                            data["maxy"])
        rect.scale(1.2)
        canvas = iface.mapCanvas()
        canvas.setExtent(rect)
        canvas.refresh()

    def removeFilterOnLot(self):
        oMapReader = MapReader()
        layerLot = oMapReader.getLayerFromTable("lot")
        if layerLot:
            self.removeFilter(layerLot)

    def removeFilterOnTableSystem(self):
        oMapReader = MapReader()
        aTable = self.util.getTableSysteme(self.db)
        for table in aTable:
            layer = oMapReader.getLayerFromTable(table)
            if not layer:
                print('layer not found %s' % table)
                continue

            self.removeFilter(layer)

    def removeFilter(self, layer):
        iface.vectorLayerTools().stopEditing(layer, False)
        layer.setSubsetString('')

    def removeFilters(self):
        self.removeFilterOnLot()
        self.removeFilterOnTableSystem()