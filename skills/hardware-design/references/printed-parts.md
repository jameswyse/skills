# Designing printed parts

James prints on Bambu FDM printers. The numbers here assume a 0.4 mm nozzle and 0.2 mm layers, and they are starting values. A printed test settles any fit or finish that matters.

## Concept first

When James asks for ideas or options, give each concept its overall size, part count and a rough filament figure, and model only after he picks one. A new direction from him is another concept round, not approval to model. Estimate filament as wall area × wall thickness × 1.24 g/cm³ for PLA. When the look matters, show it with a concept image or an early screenshot before detailing.

## Premium look and feel

- Give the object one continuous form and carry loads through its main walls. Posts, tabs and brackets added to a simple box read as flimsy.
- Make it stiff. A panel that flexes or a drawer that rattles feels cheap however it looks. Get stiffness from ribs, returned edges and curvature on concealed faces, not from mass.
- Use one wall thickness, a few radii and one gap width across every part of a product.
- Design each seam. Put a join where the form changes direction, or give it an even reveal of 0.5 to 1 mm. A reveal hides the print variation that a flush butt joint shows.
- Hide the working features. Ribs, cut-outs, locating keys and fasteners go on concealed faces, and pulls are recessed into the form.
- Choose the show faces early. The face on the textured plate and the vertical walls print cleanest. Faces above supports, undersides of bridges and shallow slopes print worst.
- Chamfer the edge that sits on the plate by 0.5 mm. It hides the flare of the squashed first layer.
- Colour by part, with one filament per part. A colour change inside a part purges filament at every change.

## Print orientation

Choose each part's print orientation before detailing it, because it decides which edges can be rounded, where the part is weak and which faces look good. Pick the orientation that meets these, in order:

1. The part prints without supports.
2. Loads run along the layers, not across them.
3. Show faces lie on the plate or stand vertical.
4. A broad flat face sits on the plate.

When they conflict, split the part so each piece gets its own orientation. A designed seam is better than supports on a show face or a load across the layers. In SolidCraft, mark the plate face with `body.print_face` and export with `lay_on_print_faces`, so the file arrives in print orientation.

## Overhangs, chamfers and fillets

A face that leans up to 45° from vertical prints cleanly unsupported. Past that the underside roughens, and a horizontal underside needs a bridge or support. Treat each edge by its direction in the print:

| Edge in print orientation                  | Treatment               | Reason                                                                                                                                  |
| ------------------------------------------ | ----------------------- | --------------------------------------------------------------------------------------------------------------------------------------- |
| Vertical, parallel to Z                    | Fillet, any radius      | The nozzle draws the curve in the XY plane at full resolution.                                                                          |
| On the plate or facing down                | 45° chamfer             | A fillet tangent to the plate starts horizontal. A 6.5 mm radius steps out 1.6 mm in its first 0.2 mm layer and prints rough or curled. |
| Facing up                                  | Chamfer or small fillet | Both print unsupported. A large radius shows stepped contour lines where it flattens towards the top.                                   |
| Inside corner at the root of a loaded wall | Fillet of 1 mm or more  | A sharp inside corner concentrates stress and starts cracks.                                                                            |

To keep a large rounded edge as a feature, orient or split the part so that edge stands vertical, or tell James it will show layer steps.

Close every ceiling with a slope. Give horizontal holes over about 8 mm a teardrop or flat-topped profile. End recesses, grooves and pockets on 45° ramps or a pointed arch, and use diamonds for cut-outs in vertical walls. Keep bridges under about 30 mm and off show faces, because their undersides sag and print rough.

## Strength

- A printed part splits between layers far more easily than across them. Orient it so bending and tension run along the layers. A clip, hook, peg or boss printed standing up snaps at its root. Print it lying down, make it a separate part, or use a screw or metal pin.
- Walls carry the load and infill only holds them apart. For a stronger part add wall loops before infill, with `wall_loops` when slicing, and name the setting at handoff so James prints with it.
- Size walls in multiples of the 0.42 mm line: 0.8 mm at least, 1.2 to 1.6 mm for panels and dividers, and 2 to 2.4 mm where a wall carries load or takes a screw.
- Stiffen a thin panel with ribs, a returned edge or curvature instead of thickness.
- Brace a handle or pull into the main structure, so the force doesn't peel one thin wall.
- Screws driven into printed plastic survive a few assemblies. Use heat-set inserts or captive nuts for anything James will open repeatedly.
- PLA is stiff and prints cleanly, but it creeps under constant load and softens near 55 °C. Suggest PETG or ASA for a part that stays flexed or sits in a car or the sun. ASA needs an enclosed printer, the H2C or P1S. The `bambu` app lists the loaded filaments.

## Fits

Leave this clearance on each side between mating printed faces:

| Fit                                               | Clearance per side |
| ------------------------------------------------- | ------------------ |
| Press fit                                         | 0 to 0.1 mm        |
| Locating fit that holds position                  | 0.15 to 0.25 mm    |
| Free sliding or lift-off fit, such as a stack key | 0.3 to 0.5 mm      |
| Long drawer or large nested part                  | 0.6 to 0.8 mm      |

- Vertical holes print 0.1 to 0.3 mm undersized. Add 0.2 mm to the diameter of a clearance hole.
- The first layer flares outwards by 0.1 to 0.2 mm, so the 0.5 mm plate-edge chamfer matters most on a mating part.
- Put a lead-in chamfer on every mating edge.
- Prefer joints that tolerate variation: tapered keys, gravity seats, and slots instead of matched holes.
- Offer a fit test before a large print. Cut it from the real geometry and print it in the full part's orientation, so it includes the plate-facing edges and the actual mating faces.

## Filament

At the default two walls and 15% infill, most of a thin-walled part's plastic is in its walls, floors and roofs. Reduce surface and thickness in this order:

1. Remove doubled walls where parts nest or stack, such as a sleeve around a drawer or a roof under the next floor. Open one of the pair to a frame.
2. Open concealed faces with cut-outs that print unsupported. Keep the perimeter, runners and joints solid. Steps 1 and 2 took the lace cabinet's sleeve from 480 g to 295 g.
3. Thin panels to 1.2 to 1.6 mm and add ribs.
4. Core out thick or solid sections to a shell with ribs.
5. Remove the need for supports.
6. Only then lower slicer settings, such as 10% infill on a part that carries no load.

Keep show faces continuous, and hold the lighter part to the premium rules above. Slice before and after with the same settings and report grams per part. Only a print shows whether a thinner panel still feels stiff, so say that.

## Check and report

Check the final export of each part with Printlint, including fit tests. Match the printer, nozzle mode, filament, nozzle diameter and layer height to the intended slice. Inspect flagged locations. When designing or revising, fix confirmed problems in the editable source, export again and repeat the check.

Slice each part for its printer through the `bambu` app, in its print orientation and without `orient`, which would turn it.

- Slice with `enable_support: true`. In `slicer_result.sliced_plates[]`, a `Support` entry in `feature_type_times` means the slicer added supports. A slice with supports off succeeds without a warning on the same part, so it shows only that the part fits the plate.
- Fix whatever a `warning_message` names, such as a floating region.
- The support check doesn't judge surface finish, so check the model against the edge rules above as well.
- Read filament from `filaments[].total_used_g` and print time, in seconds, from `total_predication`.

Run Printlint on each sliced plate while the Bambu output is still available. Recheck after changes. Report unresolved findings, any checks you could not run and why. A pass still needs the slice checks above and a physical test for critical fits.

At handoff, give James for each part: the face that goes on the plate, whether it needs supports and how you checked, and grams and print time with the layer height, walls, infill and material assumed. Name any setting the part's strength depends on. Add the total filament, the fits no print has tested yet, and the purpose of any feature he could read as a mistake, such as a gap or an opening.
