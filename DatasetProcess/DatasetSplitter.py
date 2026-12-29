import os
from difflib import SequenceMatcher
from sklearn.model_selection import GroupShuffleSplit


class DatasetSplitter:
    def __init__(self, test_size=0.1, random_state=42, identity=0.6):
        """
        test_size: 驗證集比例（例如 0.1 代表 9:1 切分）
        random_state: 隨機種子
        identity: 模擬 CD-HIT 分群的序列相似度門檻
        """
        self.test_size = test_size
        self.random_state = random_state
        self.identity = identity

    def _cdhitClusters(self, seqDict):
        """純 Python 模擬 CD-HIT 貪婪分群，回傳 {短序列名稱: 群編號}"""
        # 1. 依照序列長度由長到短排序（與 CD-HIT 核心邏輯相同）
        sorted_items = sorted(seqDict.items(), key=lambda x: len(x[1]), reverse=True)
        representatives = []  # 存放各群的代表序列
        clusterOf = {}

        # 2. 逐一比對相似度並分群
        for name, seq in sorted_items:
            # 配合原本取空白前第一個字的邏輯
            short_name = name.split()[0]
            assigned = False
            for cid, rep_seq in enumerate(representatives):
                if SequenceMatcher(None, seq, rep_seq).ratio() >= self.identity:
                    clusterOf[short_name] = cid
                    assigned = True
                    break
            if not assigned:
                clusterOf[short_name] = len(representatives)
                representatives.append(seq)

        return clusterOf

    def splitSeqDictByCluster(self, seqDict, tmpPrefix=""):
        """依序列相似度分群後，以 GroupShuffleSplit 切分為 train / val"""
        clusterOf = self._cdhitClusters(seqDict)
        keys = list(seqDict.keys())
        groups = [clusterOf[k.split()[0]] for k in keys]  # CD-HIT 只取名稱第一個空白前的字

        gss = GroupShuffleSplit(
            n_splits=1,
            test_size=self.test_size,
            random_state=self.random_state
        )
        trIdx, vaIdx = next(gss.split(keys, groups=groups))
        train = {keys[i]: seqDict[keys[i]] for i in trIdx}
        val = {keys[i]: seqDict[keys[i]] for i in vaIdx}

        print(f'{tmpPrefix}: {len(set(groups))} 群 → train {len(train)} 條, val {len(val)} 條')
        return train, val

    @staticmethod
    def saveSeqDictToFasta(seqDict, fastaPath):
        """把 {序列名稱: 序列} 存成 fasta，名稱中的空白換成底線，避免 cd-hit 只讀到第一個字"""
        with open(fastaPath, 'w', encoding='utf-8') as f:
            for name, seq in seqDict.items():
                f.write(f">{str(name).replace(' ', '_')}\n{seq}\n")
        return len(seqDict)

    @staticmethod
    def saveSplitFastaSet(splitFastaItems, splitFastaDir):
        """
        把切好的資料集（格式：{dsName: (posDict, negDict)}）各存成 pos、neg、all 三份 fasta，
        供 cd-hit / cd-hit-2d 驗證 Train 與 Val / Indp 之間的序列相似度。
        """
        os.makedirs(splitFastaDir, exist_ok=True)
        for dsName, (posDict, negDict) in splitFastaItems.items():
            nPos = DatasetSplitter.saveSeqDictToFasta(posDict, os.path.join(splitFastaDir, f'{dsName}_pos.fasta'))
            nNeg = DatasetSplitter.saveSeqDictToFasta(negDict, os.path.join(splitFastaDir, f'{dsName}_neg.fasta'))
            nAll = DatasetSplitter.saveSeqDictToFasta({**posDict, **negDict}, os.path.join(splitFastaDir, f'{dsName}_all.fasta'))
            print(f"[fasta] {dsName}: pos {nPos}, neg {nNeg}, all {nAll} → {splitFastaDir}")
            if nAll != nPos + nNeg:
                print(f"{dsName} 的正負樣本有 {nPos + nNeg - nAll} 個序列名稱重複，合併檔筆數變少，請檢查 fasta 名稱")