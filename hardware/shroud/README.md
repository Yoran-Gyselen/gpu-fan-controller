# GPU Fan Shroud

3D-printable fan shroud for the Tesla P40 cooling system used by the
[`gpu-fan-controller`](../../) project.

The shroud adapts the Tesla P40's cooling area to a 120 mm Arctic P12 Pro PST
fan.

## Design

This design is a modified derivative of a model originally created by
**Ali Mohammad** (Thingiverse username: `alawibaba`):

* [Thingiverse Thing 4812903](https://www.thingiverse.com/thing:4812903)
* [Ali Mohammad on Thingiverse](https://www.thingiverse.com/alawibaba/designs)

The original design is licensed under the **Creative Commons Attribution 4.0
International (CC BY 4.0)** license.

The OpenSCAD source in [`model/`](model/) contains the modifications made for
this project. See [`LICENSE`](LICENSE) for attribution and licensing
information.

## Hardware

The shroud is designed for:

* **GPU:** NVIDIA Tesla P40
* **Fan:** Arctic P12 Pro PST
* **Fan size:** 120 mm
* **Fan mounting pattern:** standard 120 mm fan mounting pattern

The GPU mounting geometry is designed specifically around the Tesla P40
cooling area and mounting points.

## Files

| Path                                  | Description                               |
| ------------------------------------- | ----------------------------------------- |
| `model/gpu_fan_shroud.scad`           | Parametric OpenSCAD source model          |
| `output/gpu_fan_shroud.stl`           | Generated STL model for printing          |
| `output/gpu_fan_shroud_ender3pro.3mf` | Cura project for the Creality Ender 3 Pro |
| `preview/gpu_fan_shroud.png`          | Preview image of the shroud               |

The OpenSCAD source is the **canonical source for the geometry**. The STL is a
generated mesh exported from the OpenSCAD model.

The 3MF file contains the Cura slicing project used for the Ender 3 Pro,
including the model orientation and print configuration.

Generated G-code is intentionally not included in the repository. It is
printer-specific output and can be regenerated from the 3MF project.

## Printing

### Printer

The included Cura project is configured for a **Creality Ender 3 Pro**.

### Material

The shroud is intended to be printed in **PETG**.

### Print orientation

Print the shroud with the **fan mounting plate flat on the build plate**.

### Supports

The initial print configuration used **tree supports with support placement
set to everywhere**.

During the first print, one or more tree supports detached from the build
plate. Cura continued printing the detached support structures, causing
loose filament to interfere with and eventually detach additional supports.
The print was stopped before the affected support structures were needed by
the model.

For the subsequent print, **normal supports** are being used instead of tree
supports.

### Print temperature and bed preparation

The initial print used:

* **Nozzle:** 215 °C
* **Build plate:** 70 °C

These were the temperatures recommended by Cura for the selected PETG
configuration.

Because support adhesion was insufficient during the initial print, the next
print uses:

* **Nozzle:** 240 °C
* **Build plate:** 80 °C

The build plate is also being cleaned more thoroughly, and extra attention is
being given to bed leveling before printing.

These settings are intended to improve first-layer and support adhesion.

### Slicer

The included `.3mf` file was prepared using **Ultimaker Cura** and provides
the Cura slicing configuration for the Ender 3 Pro.

Open the 3MF project in Cura and verify the selected printer and material
before starting a print.

## Design structure

The shroud consists of three main sections:

1. **GPU mounting structure** — attaches the shroud to the Tesla P40.
2. **Airflow transition** — transitions from the GPU cooling area to the
   circular fan opening.
3. **Fan mounting plate** — provides the mounting interface for the 120 mm
   fan.

The geometry is parametrically defined in OpenSCAD, allowing dimensions to be
adjusted in the source model without directly modifying the generated mesh.

## Development

The model can be opened and edited using
[OpenSCAD](https://openscad.org/).

To export the STL from the OpenSCAD source:

```bash
openscad -o output/gpu_fan_shroud.stl model/gpu_fan_shroud.scad
```

The STL should be regenerated whenever the OpenSCAD source is changed.

The resulting STL can then be opened in Cura together with the appropriate
printer configuration. The included
`output/gpu_fan_shroud_ender3pro.3mf` provides the Cura project for the
Ender 3 Pro.

## Attribution

Original design:

**Ali Mohammad (`alawibaba`)**

Original work:

**Thingiverse Thing 4812903**

Original license:

**Creative Commons Attribution 4.0 International (CC BY 4.0)**

Modifications contained in this repository were made by **Yoran Gyselen**.

See [`LICENSE`](LICENSE) for the complete attribution and licensing notice.
