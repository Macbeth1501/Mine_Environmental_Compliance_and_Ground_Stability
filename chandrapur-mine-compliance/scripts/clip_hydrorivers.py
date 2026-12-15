from pathlib import Path
import geopandas as gpd
import pyogrio

GDB = Path(r"C:\Users\Rochan\Downloads\HydroRIVERS_v10_as.gdb\HydroRIVERS_v10_as.gdb")
OUT = Path("data/vectors/external/hydrorivers.shp")
BBOX = (79.0, 19.5, 79.5, 20.2)  # slightly wider than the Chandrapur AOI

layers = pyogrio.list_layers(GDB)
print("Layers found:", layers.tolist())
layer_name = layers[0][0]

gdf = gpd.read_file(GDB, layer=layer_name, bbox=BBOX)

OUT.parent.mkdir(parents=True, exist_ok=True)
gdf.to_file(OUT)
print("Saved:", OUT, "| layer:", layer_name, "| features:", len(gdf), "| CRS:", gdf.crs)	