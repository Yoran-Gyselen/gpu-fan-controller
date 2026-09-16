// ============================================================
// GPU Fan Shroud
// ============================================================
//
// Based on:
//   Thingiverse Thing 4812903
//   https://www.thingiverse.com/thing:4812903
//
// Original author:
//   Ali Mohammad (alawibaba)
//
// Original license:
//   Creative Commons Attribution 4.0 International (CC BY 4.0)
//
// This version contains modifications for the
// gpu-fan-controller project.
//
// Modifications:
//   - Refactored OpenSCAD source
//   - Adapted for the Tesla P40 / Arctic P12 Pro PST setup 
//     and my specific PC case
//
// Author of modifications:
//   Yoran Gyselen
//
// ============================================================


// ============================================================
// Design parameters
// ============================================================

// -------------------------
// GPU card envelope
// -------------------------

card_width = 19.3;
card_length = 90;
card_depth = 21;


// -------------------------
// GPU mounting holes
// -------------------------

card_mount_hole_diameter = 3.5;
card_mount_hole_radius = card_mount_hole_diameter / 2;

card_mount_hole_count = 3;
card_mount_hole_x = 4;
card_mount_hole_first_y = 12.3;
card_mount_hole_spacing = 18;


// -------------------------
// GPU frame / clearance
// -------------------------

card_frame_wall = 2;

card_cutout_width = 15.3;
card_cutout_length = 86;

card_inner_cutout_width = 8;
card_inner_cutout_length = 23.4;

card_inner_cutout_y = 15.3;
card_inner_cutout_y_2 = 11.3;


// -------------------------
// GPU mounting plate
// -------------------------

card_mount_plate_width = 7.7;
card_mount_plate_length = 51.3;

card_mount_plate_x = -7.7;
card_mount_plate_y = 38.7;

card_mount_plate_depth = 4;


// -------------------------
// Fan position
// -------------------------

fan_size = 120;

fan_x = -60;
fan_y = 27;
fan_z = 60;


// -------------------------
// Shroud
// -------------------------

shroud_outer_radius = 63;
shroud_inner_radius = 57.5;


// -------------------------
// Fan mounting holes
// -------------------------

fan_mount_hole_diameter = 4;
fan_mount_hole_radius = fan_mount_hole_diameter / 2;

fan_mount_hole_offset = 52.5;


// -------------------------
// Fan mounting plate
// -------------------------

fan_mount_plate_thickness = 3;
fan_mount_corner_radius = 3;


// -------------------------
// Geometry resolution
// -------------------------

small_circle_segments = 20;
large_circle_segments = 128;


// ============================================================
// Derived parameters
// ============================================================

// Position of the GPU mount relative to the global origin.
//
// The GPU occupies:
//   X = 0 .. card_width
//   Y = 0 .. card_length
//   Z = 0 .. card_depth
//
// The fan is positioned relative to this coordinate system.

card_mount_offset = [
    0,
    fan_y - card_length / 2,
    0
];


// ============================================================
// GPU mounting geometry
// ============================================================

module card_mounting_holes() {
    for (i = [0 : card_mount_hole_count - 1]) {
        translate([
            card_mount_hole_x,
            card_mount_hole_first_y + i * card_mount_hole_spacing,
            -1
        ])
        cylinder(
            h = 3,
            r = card_mount_hole_radius,
            $fn = small_circle_segments
        );
    }
}


module card_screw_plate() {
    translate([0, 0, 5])
    scale([1, 1, card_mount_plate_depth])
    translate([
        card_mount_plate_x,
        card_mount_plate_y,
        0
    ])
    difference() {

        // Mounting plate
        scale([
            card_mount_plate_width,
            card_mount_plate_length,
            1
        ])
        cube(1);

        // Screw holes
        card_mounting_holes();
    }
}


module card_frame() {

    scale([
        1,
        1,
        card_depth
    ])
    difference() {

        // Outer frame
        scale([
            card_width,
            card_length,
            1
        ])
        cube(1);


        // Large upper clearance
        translate([
            -1,
            card_inner_cutout_y,
            -0.5
        ])
        scale([
            card_inner_cutout_width,
            card_inner_cutout_length,
            2
        ])
        cube(1);


        // Inner frame
        translate([
            card_frame_wall,
            card_frame_wall,
            -1
        ])
        scale([
            1,
            1,
            3
        ])
        difference() {

            scale([
                card_cutout_width,
                card_cutout_length,
                1
            ])
            cube(1);

            translate([
                -1,
                card_inner_cutout_y_2,
                -0.5
            ])
            scale([
                card_inner_cutout_width,
                27.4,
                2
            ])
            cube(1);
        }


        // ----------------------------------------------------
        // Chamfers
        // ----------------------------------------------------

        // Bottom-right
        translate([
            card_width - 2,
            2,
            0
        ])
        rotate([0, 0, 45])
        translate([0, -3, 0])
        scale([
            10,
            10,
            30 / card_depth
        ])
        cube(1, center = true);


        // Bottom-left
        translate([
            card_width - 2,
            card_length + 2,
            0
        ])
        rotate([0, 0, 45])
        translate([0, -3, 0])
        scale([
            10,
            10,
            30 / card_depth
        ])
        cube(1, center = true);


        // Upper-right
        translate([0, 0, 0])
        rotate([0, 0, -45])
        translate([0, -3.5, 0])
        scale([
            10,
            10,
            30 / card_depth
        ])
        cube(1, center = true);


        // Upper-left
        translate([
            0,
            card_length + 4.5,
            0
        ])
        rotate([0, 0, 45])
        scale([
            10,
            10,
            9.99 / card_depth
        ])
        cube(1, center = true);
    }
}


module card_chamfer_edges() {

    // Bottom-right
    intersection() {

        translate([
            card_width - 2,
            2,
            0
        ])
        rotate([0, 0, 45])
        translate([0, 0.9, 0])
        scale([
            10,
            2.2,
            30
        ])
        cube(1, center = true);

        scale([
            card_width,
            card_length,
            card_depth
        ])
        cube(1);
    }


    // Bottom-left
    intersection() {

        translate([
            card_width - 2,
            85.2,
            0
        ])
        rotate([0, 0, -45])
        translate([0, 0.9, 0])
        scale([
            15,
            2.2,
            30
        ])
        cube(1, center = true);

        scale([
            card_width,
            card_length,
            card_depth
        ])
        cube(1);
    }
}


module card_clearance() {

    translate([
        0,
        15.3,
        -1
    ])
    scale([
        7,
        23.4,
        1
    ])
    cube(1);
}


module gpu_mount() {

    union() {
        card_screw_plate();
        card_frame();
        card_chamfer_edges();
    }
}


// ============================================================
// Airflow transition
// ============================================================

module airflow_transition() {

    difference() {

        // Outer surface
        hull() {

            translate([
                fan_x,
                fan_y,
                fan_z
            ])
            translate([0, 0, -1])
            cylinder(
                h = 3,
                r = shroud_outer_radius,
                $fn = large_circle_segments
            );

            translate([
                0,
                0,
                card_depth
            ])
            translate(card_mount_offset)
            scale([
                card_width,
                card_length,
                1
            ])
            cube(1);
        }


        // Inner airflow passage
        hull() {

            translate([
                fan_x,
                fan_y,
                fan_z
            ])
            translate([0, 0, -1])
            cylinder(
                h = 3,
                r = shroud_inner_radius,
                $fn = large_circle_segments
            );

            translate([
                0,
                0,
                card_depth
            ])
            translate(card_mount_offset)
            translate([4, 2, -1])
            scale([
                11.3,
                86,
                1
            ])
            cube(1);
        }
    }
}


// ============================================================
// Fan mounting plate
// ============================================================

module fan_mounting_holes() {

    translate([
        -fan_mount_hole_offset,
        -fan_mount_hole_offset,
        -1
    ])
    union() {

        cylinder(
            h = 3,
            r = fan_mount_hole_radius,
            $fn = small_circle_segments
        );

        translate([
            fan_mount_hole_offset * 2,
            0,
            0
        ])
        cylinder(
            h = 3,
            r = fan_mount_hole_radius,
            $fn = small_circle_segments
        );

        translate([
            0,
            fan_mount_hole_offset * 2,
            0
        ])
        cylinder(
            h = 3,
            r = fan_mount_hole_radius,
            $fn = small_circle_segments
        );

        translate([
            fan_mount_hole_offset * 2,
            fan_mount_hole_offset * 2,
            0
        ])
        cylinder(
            h = 3,
            r = fan_mount_hole_radius,
            $fn = small_circle_segments
        );
    }
}


module fan_mount_plate() {

    translate([
        fan_x,
        fan_y,
        fan_z + 1
    ])
    scale([
        1,
        1,
        fan_mount_plate_thickness
    ])
    difference() {

        // Rounded fan plate
        minkowski() {

            scale([
                fan_size,
                fan_size,
                0
            ])
            cube(
                1,
                center = true
            );

            cylinder(
                h = 0.5,
                r = fan_mount_corner_radius,
                $fn = small_circle_segments
            );
        }


        // Fan mounting holes
        fan_mounting_holes();


        // Central airflow opening
        translate([0, 0, -1])
        cylinder(
            h = 3,
            r = shroud_inner_radius,
            $fn = large_circle_segments
        );
    }
}


// ============================================================
// Assembly
// ============================================================

module gpu_fan_shroud() {

    // GPU mounting structure
    translate(card_mount_offset) {

        gpu_mount();

        // GPU clearance
        translate([
            0,
            0,
            card_depth
        ])
        card_clearance();
    }


    // Airflow transition
    airflow_transition();


    // Fan mounting plate
    fan_mount_plate();
}


gpu_fan_shroud();