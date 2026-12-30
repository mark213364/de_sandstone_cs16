#!/usr/bin/env python3
"""Read-only inventory report for a GLB/GLTF scene."""

from __future__ import annotations

import argparse
from pathlib import Path

import trimesh


def main() -> int:
    parser = argparse.ArgumentParser(description="Inspect a GLB model for the CS 1.6 port.")
    parser.add_argument("model", type=Path, help="Path to .glb or .gltf file")
    args = parser.parse_args()

    if not args.model.is_file():
        parser.error(f"File not found: {args.model}")

    scene = trimesh.load(args.model, force="scene")
    if not isinstance(scene, trimesh.Scene):
        print("Loaded object is not a trimesh.Scene")
        return 2

    print(f"File: {args.model}")
    print(f"Geometry objects: {len(scene.geometry)}")
    print(f"Scene nodes: {len(scene.graph.nodes)}")

    total_vertices = 0
    total_faces = 0
    bounds = []

    for index, (name, geometry) in enumerate(scene.geometry.items(), start=1):
        vertices = len(getattr(geometry, "vertices", []))
        faces = len(getattr(geometry, "faces", []))
        total_vertices += vertices
        total_faces += faces

        print(f"\n[{index}] {name}")
        print(f"  Type: {type(geometry).__name__}")
        print(f"  Vertices: {vertices}")
        print(f"  Faces: {faces}")

        if hasattr(geometry, "bounds"):
            geom_bounds = geometry.bounds
            print(f"  Bounds: {geom_bounds.tolist()}")
            bounds.append(geom_bounds)

        visual = getattr(geometry, "visual", None)
        material = getattr(visual, "material", None)
        if material is not None:
            print(f"  Material: {getattr(material, 'name', None) or '(unnamed)'}")
            image = getattr(material, "baseColorTexture", None)
            if image is not None:
                print(f"  Base color texture: {getattr(image, 'size', 'embedded image')}")

    print("\n=== Totals ===")
    print(f"Vertices: {total_vertices}")
    print(f"Faces: {total_faces}")
    if bounds:
        import numpy as np

        combined = np.vstack(bounds)
        minimum = combined.min(axis=0)
        maximum = combined.max(axis=0)
        print(f"Scene bounds min: {minimum.tolist()}")
        print(f"Scene bounds max: {maximum.tolist()}")
        print(f"Scene dimensions: {(maximum - minimum).tolist()}")

    print("\nNote: this is an inventory only; no geometry or textures were modified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
