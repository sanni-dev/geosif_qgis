# -*- coding: utf-8 -*-

import os
import mimetypes

from project.utils.db import Db


class ImportAttachmentData:

    idLot = ['010030011']

    def __init__(self):
        self.db = Db()

    def getCodeBureau(self):

        sql = """
            SELECT code FROM public.sys_code LIMIT 1
        """

        result = self.db.selectAsArray(sql)
        if not result or len(result) == 0:
            return False

        return result[0]["code"]

    def getListLot(self):
        codebureau = self.getCodeBureau()
        if not codebureau:
            return []

        if len(codebureau) != 5:
            return []

        sql = """
            SELECT id, nom as val 
            FROM lot WHERE id LIKE '{}%'
            order by val
        """.format(codebureau)

        result = self.db.selectAsArray(sql)
        if not result or len(result) == 0:
            return []

        return result

    def getDataLot(self, idlot):
        sql = """
            SELECT 
                p.id as id_parcelle, kfd.id as kobo_form_data_id,
                CONCAT(kfe.uuid, '/', kfd.uuid) as path_form_data
            FROM parcelle p
            INNER JOIN kobo_form_data kfd ON kfd.id_parcelle = p.id
            INNER JOIN kobo_form_empty kfe ON kfd.kobo_form_empty_id = kfe.id
            INNER JOIN lot_parcelle lp ON lp.id_parcelle = p.id 
            INNER JOIN lot l ON l.id = lp.id_lot 
            WHERE l.id = '{}'
        """.format(idlot)

        return self.db.selectAsArray(sql)

    def getBureau(self):
        sql = """
            SELECT b.id, b.nom, b.code 
            FROM bureau b
            INNER JOIN sys_code s ON s.code = b.id 
            LIMIT 1
        """

        res = self.db.selectAsArray(sql)
        return res[0] if res else False

    def addKoboDocAttachments(self, lstData):
        sql = ""

        for dctData in lstData:
            sql += """
                INSERT INTO public.kobo_doc_attachment(
                    kobo_form_data_id, media_file, mimetype, media_file_basename
                )   VALUES (
                    {}, {}, {}, {}
                );
            """.format(
                self.db.asString(dctData['kobo_form_data_id']),
                self.db.asString(dctData['media_file']),
                self.db.asString(mimetypes.guess_type(
                    dctData['media_file'])[0]),
                self.db.asString(os.path.basename(dctData['media_file']))
            )

        return self.db.query(sql)
