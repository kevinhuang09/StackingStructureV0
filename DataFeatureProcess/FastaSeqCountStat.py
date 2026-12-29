import os

class FastaSeqCountStat:
    def __init__(self, fastaStatPath, enable = True, statLabel = "Fasta"):
        self.fastaStatPath = fastaStatPath
        self.enable = enable
        self.statLabel = statLabel
        self._headerWritten = False

    def save(self, statItems, statLabel = None, fileMode = None):
        if not self.enable: return
        label = statLabel if statLabel is not None else self.statLabel
        # 判斷寫入模式與是否需要表頭
        if fileMode is None:
            mode = 'a' if self._headerWritten else 'w'
            writeHeader = not self._headerWritten
        else:
            mode = fileMode
            writeHeader = (mode == 'w')

        # print stat information
        statSummary = ", ".join(f"{name}: {len(seqDict)}" for name, _, seqDict in statItems)
        print(f"[{label} 統計] {statSummary}")

        # write to csv
        with open(self.fastaStatPath, mode, encoding='utf-8') as f:
            if writeHeader:
                f.write("file,count\n")
            for _, csvName, seqDict in statItems:
                f.write(f"{csvName},{len(seqDict)}\n")
        if writeHeader:
            self._headerWritten = True
        print(f"{label} 數量統計已儲存到 {self.fastaStatPath} 中")

    @staticmethod
    def saveDataDictToCsv(dataDict, csvPath):
        """把 dataDict（{-1/0/1: {序列名稱: 序列}}）攤平存成 csv，欄位為 name, sequence, label"""
        dirPath = os.path.dirname(csvPath)
        if dirPath:
            os.makedirs(dirPath, exist_ok=True)
        with open(csvPath, 'w', encoding='utf-8') as f:
            f.write("name,sequence,label\n")
            rowCount = 0
            for label, seqDict in dataDict.items():
                if seqDict is None:
                    continue
                for name, sequence in seqDict.items():
                    f.write(f"{name},{sequence},{label}\n")
                    rowCount += 1
        print(f"{csvPath} 已儲存，共 {rowCount} 筆")