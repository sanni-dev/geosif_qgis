# -*- coding: utf-8 -*-
import qrcode
import re
from secrets import token_hex

import project.cf.utils.tempfile  as tempfile


class DrawQrCode:

    def __init__(self):
        self.qCode = qrcode.QRCode(
            version = 1,
            error_correction = qrcode.constants.ERROR_CORRECT_H,
            box_size = 5,
            border = 1,
        )
        
    def getPathTmp(self):
        return tempfile.gettempdir()
        
    def clearString(self, str):
        return re.sub(r'(^[ \t]+|[ \t]+(?=:))', '', str, flags=re.M)
        
    def draw(self, data):
        data = """Karatany laharana : %s\n
                Tompony : %s\n
                %s : %s\n
                Velarany : %s\n
                Region : %s \n
                District : %s\n
                Commune : %s\n
                (X= %s; Y= %s)\n
                Demande du : %s\n
                RL du : %s""" % data
        
        data = self.clearString(data)
        
        imagePath = self.getPathTmp() + "/" + token_hex(6) + ".png"

        # Add data
        self.qCode.add_data(data)
        self.qCode.make(fit=True)

        # Create an image from the QR Code instance
        img = self.qCode.make_image()
        
        img.save(imagePath)
        
        return imagePath
        
        
