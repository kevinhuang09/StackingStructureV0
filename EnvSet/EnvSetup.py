import os, sys, matplotlib, warnings

class EnvSetup:
    @classmethod
    def setMatplotlibBackend(cls, disablePlot : bool = True):
        if disablePlot:
            matplotlib.use("Agg")
            warnings.filterwarnings(
                "ignore",
                message = ".*non-GUI backend.*",
                category = UserWarning
            )            

    @classmethod
    def setupParentPath(cls, useVscodeParentPath : bool = True):
        if useVscodeParentPath:
            currentDir = os.path.dirname(os.path.abspath(__file__))
            parent = os.path.abspath(os.path.join(currentDir, ".."))
            if parent not in sys.path:
                sys.path.append(parent)

    @classmethod
    def applyAll(cls, disablePlot : bool = True, useVscodeParentPath : bool = True):
        cls.setMatplotlibBackend(disablePlot)
        # cls.setupParentPath(useVscodeParentPath)