"""GPL-isolated QGIS dock interface. Run only inside feat/pyqgis-interface."""

from qgis.PyQt.QtWidgets import QDockWidget, QLabel, QVBoxLayout, QWidget
from qgis.core import QgsProject, QgsVectorLayer


class CoastWatchDock(QDockWidget):
    def __init__(self, iface, geojson_path):
        super().__init__("CoastWatch Casablanca", iface.mainWindow())
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.addWidget(QLabel("Coastal station status"))
        layer = QgsVectorLayer(str(geojson_path), "CoastWatch stations", "ogr")
        if layer.isValid():
            QgsProject.instance().addMapLayer(layer)
            layout.addWidget(QLabel("5 station points loaded"))
        else:
            layout.addWidget(QLabel("Unable to load station GeoJSON"))
        self.setWidget(panel)


def load_coastwatch_dock(iface):
    from pathlib import Path
    geojson = Path(__file__).resolve().parents[1] / "docs" / "data" / "nbiot_stations.geojson"
    dock = CoastWatchDock(iface, geojson)
    iface.addDockWidget(2, dock)
    dock.show()
    return dock
