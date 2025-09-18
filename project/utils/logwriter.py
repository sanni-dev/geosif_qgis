import os
class LogWriter:
    isValid = False
    def __init__(self, dirname):
        self.dirname = dirname
        self.isValid = False
        # if os.path.exists(dirname) and os.path.isdir(dirname):
        #     self.isValid = True

    def write(self, msg):

        if not self.isValid:
            return False

        filename = "geosif-log.txt"

        filePath = os.path.join(self.dirname, filename)
        f = open(filePath, "a")
        f.write(msg)
        f.write("\n")
        f.close()
