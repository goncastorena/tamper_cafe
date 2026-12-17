"""Export faceted STEP solids from the current STL files and verify round trips."""

import argparse
import math
from pathlib import Path

import trimesh
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeSolid, BRepBuilderAPI_Sewing
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPControl import STEPControl_AsIs, STEPControl_Reader, STEPControl_Writer
from OCP.StlAPI import StlAPI_Reader
from OCP.TopAbs import TopAbs_SHELL
from OCP.TopoDS import TopoDS, TopoDS_Shape

ROOT = Path(__file__).parent


def export(stl_path, step_path):
    triangles = TopoDS_Shape()
    if not StlAPI_Reader().Read(triangles, str(stl_path)):
        raise RuntimeError(f"Could not read {stl_path}")
    sewing = BRepBuilderAPI_Sewing(0.00001)
    sewing.Add(triangles)
    sewing.Perform()
    shell = sewing.SewedShape()
    if shell.ShapeType() != TopAbs_SHELL:
        raise RuntimeError(f"Expected one connected shell in {stl_path}")
    solid = BRepBuilderAPI_MakeSolid(TopoDS.Shell(shell)).Solid()
    if not BRepCheck_Analyzer(solid).IsValid():
        raise RuntimeError(f"Invalid solid in {stl_path}")
    writer = STEPControl_Writer()
    if writer.Transfer(solid, STEPControl_AsIs) != IFSelect_RetDone:
        raise RuntimeError(f"STEP transfer failed: {stl_path}")
    if writer.Write(str(step_path)) != IFSelect_RetDone:
        raise RuntimeError(f"STEP write failed: {step_path}")
    reader = STEPControl_Reader()
    if reader.ReadFile(str(step_path)) != IFSelect_RetDone or reader.TransferRoots() < 1:
        raise RuntimeError(f"STEP re-import failed: {step_path}")
    result = reader.OneShape()
    if not BRepCheck_Analyzer(result).IsValid():
        raise RuntimeError(f"Invalid re-imported STEP: {step_path}")
    properties = GProp_GProps()
    BRepGProp.VolumeProperties_s(result, properties)
    original_volume = trimesh.load_mesh(stl_path).volume
    if not math.isclose(properties.Mass(), original_volume, rel_tol=0.0001, abs_tol=0.01):
        raise RuntimeError(f"STEP volume differs from STL: {step_path}")
    print(f"Verified {step_path.name}: {properties.Mass():.1f} mm3", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parts", nargs="*", help="Optional STL stems to export")
    selected = parser.parse_args().parts
    output = ROOT / "step"
    output.mkdir(exist_ok=True)
    paths = sorted((ROOT / "stl").glob("*.stl"))
    if len(paths) != 21:
        raise RuntimeError(f"Expected 21 STL files, found {len(paths)}")
    unknown = set(selected) - {path.stem for path in paths}
    if unknown:
        raise ValueError(f"Unknown parts: {sorted(unknown)}")
    if selected:
        paths = [path for path in paths if path.stem in selected]
    for path in paths:
        export(path, output / f"{path.stem}.step")


if __name__ == "__main__":
    main()
