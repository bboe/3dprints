# Echo Dot (3rd gen) programming dock, pogo-pin version

![The finished dock with an Echo Dot sitting on it](images/echo-dot-gen3-dock-assembled.jpg)

A 3D-printed dock that connects to the USB test pads on the bottom of an Echo Dot (3rd generation) through spring-loaded pogo pins and brings them out to a USB-C port. No soldering to the Echo, no clips.

The Echo sits on the dock, the normal way up. Four pegs go into its screw recesses (three on the base, one on the sled), and the sled's tower goes into the small test-pad opening. The pogo connector sits on top of the tower and presses onto the pads.

Also on [Snapmaker Space](https://space.snapmaker.com/en/model/57322-echo-dot-gen-3-programming-dock-pogo-pin).

## Files

| File | What it is |
|---|---|
| `echo-dot-gen3-dock-adafruit.3mf` | Ready-to-print project (Snapmaker U1 / Orca Slicer): base for the Adafruit 4090 USB-C board and sled on one plate, settings included |
| `echo-dot-gen3-dock-diann.3mf` | The same project with the base for the DIANN USB-C board |
| `echo-dot-gen3-dock-base-adafruit.stl` | The base, for the Adafruit 4090 USB-C board |
| `echo-dot-gen3-dock-base-diann.stl` | The base, for the DIANN USB-C board (see below) |
| `echo-dot-gen3-dock-sled.stl` | Sled carrying the tower and connector. The pogo pins are pressed in 0.55 mm when the Echo is docked. |
| `images/echo-dot-gen3-dock-wiring-adafruit.png`, `images/echo-dot-gen3-dock-wiring-diann.png` | Wiring diagram from the pogo pins to each USB-C breakout |
| `images/echo-dot-gen3-dock-solder-side.png` | The pogo-pin tails as seen from below while soldering |
| `images/echo-dot-gen3-dock-assembled.jpg` | The finished dock with an Echo Dot sitting on it |
| `images/echo-dot-gen3-dock-in-use.jpg` | Side view of the Echo docked, with power and USB-C plugged in |
| `images/echo-dot-gen3-dock-top.jpg` | The dock from above, showing the pogo pins, pegs and USB-C board |
| `images/echo-dot-gen3-dock-wiring-closeup.jpg` | Close-up of the wires looped round the post and soldered to the board |
| `images/echo-dot-gen3-dock-materials.jpg` | The printed parts, electronics and tools |
| `images/echo-dot-gen3-dock-wire-lengths.jpg` | The three wires cut to length |
| `make_echo_dot_gen3_dock.py` | Script that generates the STLs. Every dimension is a named setting at the top. |
| `make_wiring_diagrams.py` | Script that draws the wiring diagrams from the same geometry |

## Parts needed

The dock is sized for these parts. Use these exact ones, and print the base that matches your USB-C board.

| Item | Part | Link |
|---|---|---|
| Pogo-pin connector | Mill-Max 838-22-006-10-001101: 6-pin (2 × 3), 2 mm pitch | [DigiKey](https://www.digikey.com/en/products/detail/mill-max-manufacturing-corp/838-22-006-10-001101/6573076) |
| USB-C breakout | Adafruit 4090 (downstream / peripheral), with `echo-dot-gen3-dock-base-adafruit.stl` | [DigiKey](https://www.digikey.com/en/products/detail/adafruit-industries-llc/4090/9951930) |
| USB-C breakout (cheaper alternative) | DIANN 6-pin USB-C breakout (red, 21.6 × 12.88 mm, pins CC2 D+ D− CC1 GND VBUS), with `echo-dot-gen3-dock-base-diann.stl` | [Amazon](https://link.amazon/B00QDKbQy) (affiliate link) |

The DIANN base was drawn from caliper measurements by [deadlypantsd](https://github.com/deadlypantsd) ([#1](https://github.com/bboe/3dprints/issues/1)), then remeasured with a board in hand, and its board seat was checked with test prints. The full DIANN base hasn't been printed yet. Both boards pull CC1 and CC2 down with 5.1 kΩ resistors, so either works as a USB device port.

### Materials I used

Any equivalent works for these.

| Item | What I used | Link |
|---|---|---|
| Wire | BNTECHGO 30 AWG enamelled magnet wire | [Amazon](https://link.amazon/B07ZVLOch) (affiliate link) |
| Solder (contains lead) | MAIYUM 63/37 rosin-core, 0.6 mm | [Amazon](https://link.amazon/B02FGStsH) (affiliate link) |
| Flux | Essmetuin no-clean flux paste and desoldering wick kit | [Amazon](https://link.amazon/B0cSlL830) (affiliate link) |
| Filament | Snapmaker SnapSpeed PLA, any colour (mine is green) | [Amazon](https://link.amazon/B0f4Uu9I6) (affiliate link) |
| USB cable | Any USB-C to USB-C cable that carries data (not charge-only) | |

[Add the wire, solder, flux and filament to your Amazon cart](https://www.amazon.com/gp/aws/cart/add.html?AssociateTag=snapmaker01-20&tag=snapmaker01-20&ASIN.1=B07GBMKMKY&Quantity.1=1&ASIN.2=B076QD1W9X&Quantity.2=1&ASIN.3=B0D3H8NZLP&Quantity.3=1&ASIN.4=B0GKPDXY8G&Quantity.4=1) (affiliate link)

Cut three wires, 28–30 AWG (thin enough to pass through a 1.0 mm slot), to about 90 mm (GND), 85 mm (D−) and 80 mm (D+). The different lengths are just so you can tell the wires apart (GND reaches the farthest pad, so it gets the longest); trim any extra when fitting. Enamelled magnet wire works: a hot iron and solder burn the enamel off the ends. Any 28–30 AWG wire will do.

The solder contains lead: solder somewhere ventilated and wash your hands afterwards. Lead-free solder works too, with a hotter iron.

### Tools I used

| Tool | What I used | Link |
|---|---|---|
| Soldering iron | Weller WE1010NA 70 W digital station | [Amazon](https://link.amazon/B01Zgr77s) (affiliate link) |
| Soldering tips | IGREAT 6-pack for Weller ET-series irons | [Amazon](https://link.amazon/B02L4OBYi) (affiliate link) |
| Tip cleaner | Hakko 599B brass wool and pot | [Amazon](https://link.amazon/B06CaZPxY) (affiliate link) |
| Fume extractor | KOTTO solder fume extractor fan | [Amazon](https://link.amazon/B0gM2Svow) (affiliate link) |
| Multimeter | Klein Tools MM720 | [Amazon](https://link.amazon/B0iWaLDXm) (affiliate link) |
| Needle-nose pliers | Knipex 31 11 160 | [Amazon](https://link.amazon/B07RgO9TE) (affiliate link) |
| Flush cutters | IGAN-P6 6" flush cutters | [Amazon](https://link.amazon/B07dWMbIb) (affiliate link) |
| Helping hands | NEIKO 01902, with magnifier | [Amazon](https://link.amazon/B0fpPA7xe) (affiliate link) |
| Soldering mat | Kaisi S-160 heat-resistant silicone mat | [Amazon](https://link.amazon/B07d8MZek) (affiliate link) |
| 3D printer | Snapmaker U1 (any FDM printer works) | [Amazon](https://link.amazon/B05IUkj2e) (affiliate link) |

[Add all the tools except the 3D printer to your Amazon cart](https://www.amazon.com/gp/aws/cart/add.html?AssociateTag=snapmaker01-20&tag=snapmaker01-20&ASIN.1=B077JDGY1J&Quantity.1=1&ASIN.2=B07P1B2535&Quantity.2=1&ASIN.3=B00FZPGDLA&Quantity.3=1&ASIN.4=B07VWDN29F&Quantity.4=1&ASIN.5=B0B57PDQJC&Quantity.5=1&ASIN.6=B003RWS9EW&Quantity.6=1&ASIN.7=B087P191LP&Quantity.7=1&ASIN.8=B000P42O3C&Quantity.8=1&ASIN.9=B073RFKHD6&Quantity.9=1) (affiliate link)

*As an Amazon Associate I earn from qualifying purchases.*

## Printing

PLA with a 0.4 mm nozzle. The two parts need different settings:

| Setting | Sled | Base |
|---|---|---|
| Layer height | 0.12 mm | 0.2 mm |
| First layer | 0.2 mm | 0.2 mm |
| Walls | 2, Arachne wall generator | 4 |
| Infill | 100%, rectilinear | 15%, gyroid |
| Supports, brim, ironing | none | none |

- The sled's walls around the connector pocket are a single line thick, so it needs the Arachne wall generator and the finer layers.
- Both print flat side down, in the orientation the files are in.
- Both 3MF projects already have these settings for the Snapmaker U1 (Snapmaker Orca). The sled uses the project's 0.12 mm preset and the base carries its own per-object overrides, printed by layer on one plate.
- **Other printers or slicers:** load the two STLs and set these per object, for example with per-object settings in Orca, Bambu Studio or PrusaSlicer, or per-model settings in Cura. If your slicer can't use different layer heights on one plate, print the parts separately.

## Assembly

1. **Board:** place the USB-C board component side down in its recess, with the jack pointing out through the rim. Press it onto the two crush-rib pegs.
2. **Connector wires:** solder a wire to each of the connector's three **data** pins. These are the column that goes over the slotted holes in the tower. Starting from the pin nearest the sled's peg, they are **GND, D−, D+**. The other three pins aren't connected.
3. **Thread the wires:** push each wire down its slot in the tower and seat the connector in the pocket on top of the tower.
4. **Strain relief:** under the sled, loop the wires around the post (the lip keeps them on) and lead them out of the sled's inner end.
5. **Slide the sled in** from the rim until it snaps into place.
6. **Route to the board:** press the wires into the lipped channel on the underside of the base, which runs to the board cavity. Leave about 15 mm of spare wire in the cavity so the sled can still slide out.
7. **Solder the board end:** trim each wire to length and solder it to the matching pad on the breakout from underneath: GND to **GND**, D− to **D−**, D+ to **D+**. The wires run straight across without crossing each other.

## Wiring

| Pogo pin (data row, starting nearest the sled's peg) | Echo pad | Breakout pad |
|---|---|---|
| 1 | GND | GND |
| 2 | D− | D− |
| 3 | D+ | D+ |

Adafruit 4090:

![Wiring diagram for the Adafruit 4090: GND black, D− white, D+ green](images/echo-dot-gen3-dock-wiring-adafruit.png)

DIANN:

![Wiring diagram for the DIANN board: GND black, D− white, D+ green](images/echo-dot-gen3-dock-wiring-diann.png)

The data pads are in the same place on both boards: with the jack pointing right, D+ and D− are the two pads just below the middle of the row. GND is the top pad on the Adafruit 4090 and the second pad from the top on the DIANN board.

**DIANN board:** the pads read CC2, D+, D−, CC1, GND, VBUS. D− is the pad nearer the middle of the row.

The diagrams show the route, looking down on the dock from the Echo side with the USB-C jack pointing right. You solder from the other side, so use this view of the pin tails for the connector itself:

![Solder side: GND bottom-left with 2 rows x 3 columns, or top-left with 3 rows x 2 columns](images/echo-dot-gen3-dock-solder-side.png)

Looking at the bottom of the sled, GND is bottom-left with the connector held as 2 rows × 3 columns, or top-left as 3 rows × 2 columns. In both, GND is the corner pin nearest the sled's peg. The wires use the standard USB colours (GND black, D− white, D+ green), but some cables don't follow them, so go by pin position rather than wire colour.

Before soldering the board end, use a multimeter to confirm each pogo pin lands on the Echo pad shown. Afterwards, check that the three wires aren't shorted to each other.

## Using it

Set the Echo down on the dock so the four pegs go into its screw recesses and the tower goes into the test-pad opening, then plug in USB-C. If the Echo doesn't show up reliably, regenerate the sled with a larger `SLED_COMP` (for example 0.75) for firmer pin contact. If it rocks or lifts off the pegs, use a smaller value (for example 0.35) or rest a light weight on it.

For how to unlock the Echo once it's connected, see [firebreak](https://github.com/bboe/firebreak/).

## Changing the design

Everything is generated by `make_echo_dot_gen3_dock.py`:

```
pip install numpy trimesh shapely manifold3d scipy matplotlib
python3 make_echo_dot_gen3_dock.py out
python3 make_wiring_diagrams.py images
```

Useful settings near the top of the script:

| Setting | Controls |
|---|---|
| `SLED_COMP` | How far the pogo pins are pressed in when docked (mm). The pins travel up to 1.4 mm. |
| `SLED_GROW` | How snugly the sled fits its slot |
| `SNAP_P` | How strongly the sled snaps in |
| `ECHO_PEGS` | Peg positions and sizes |
| `ADAFRUIT_4090`, `DIANN` | USB-C board dimensions; `peg_core` and `peg_rib_d` set how tightly the board is gripped |
| `BOARD_TOP` | How far below the surface the board sits |
| `WIRE_HOLE_D`, `WIRE_HOLE_W` | Wire slot size in the tower |
| `TIP_ABOVE_SEAT`, `INS_BOT`, `TAIL` | Measured pogo-connector dimensions |

## Credits

Thanks to user_1390421408, whose ["Echo Dot Gen 3 Donut Programming Dock"](https://makerworld.com/en/models/3394784-echo-dot-gen-3-donut-programming-dock) gave me the idea of using pogo pins for this application.

If this dock saved you some time, you can [buy me a coffee](https://buymeacoffee.com/bboe).

Licensed [CC BY-NC-SA 4.0](../LICENSE).
