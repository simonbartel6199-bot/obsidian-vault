#!/usr/bin/env python3
"""Osterlund (Orte).

Maßstab: 0,2475 Zeichnungseinheiten = 1 m (aus der Maßstabsleiste: 1 km = 247.5 Einheiten), Blatt 1000 x 1120.
Aus der bisherigen SVG überführt (30.12.2026), Element für Element gleich. Kein Zufall: jeder Lauf erzeugt dieselbe Zeichnung.
Nur Python 3; die Zeichenbefehle stehen in ../planlib.py.

Aufruf:  python3 Osterlund_Ortsplan.py      schreibt Osterlund_Ortsplan.svg neben das Skript
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from planlib import Plan

MASSSTAB = 0.2475  # Einheiten je Meter

# Farben; der Name kommt aus der Legende, sonst aus dem Farbton
P = {
    "braun_dunkel": "#4a3320",
    "grau_dunkel": "#2a2622",
    "hofparzellen_keilfoermig": "#e3dcc0",  # Hofparzellen, keilförmig zum Platz
    "creme": "#b6ac8a",
    "niederdeutsche_hallenhaeuser": "#b98a4e",  # Niederdeutsche Hallenhäuser, giebelständig
    "scheunen_stallungen": "#a8946e",  # Scheunen und Stallungen
    "weiss": "#ffffff",
    "schwarz": "#000",
    "braun_dunkel2": "#3a352c",
    "dorfplatz": "#cfd9b8",  # Dorfplatz
    "gruen": "#8a9470",
    "creme2": "#fdfaf0",
    "braun_dunkel3": "#3b3325",
    "weiss2": "#fff",
    "gruen_hell": "#dfe6c4",
    "sand": "#eae2cc",
    "braun": "#8d8271",
    "braun2": "#7c7160",
    "gruen_dunkel": "#3f4a2e",
    "grau": "#555",
    "gruen2": "#5f8442",
    "gruen_dunkel2": "#3f5c2c",
    "gruen3": "#6f9450",
    "braun_dunkel4": "#5a4a2c",
}

p = Plan(__file__, '0 0 1000 1120', 1000, 1120, massstab=MASSSTAB, font_family='Helvetica, Arial, sans-serif')

p.zeichen('rect', width=1000, height=1120, fill=P["weiss"])
p.rechteck(0, 96, 1000, 928, fill=P["gruen_hell"])
p.flaeche([(295.5, 145.1), (260.4, 180.1), (272.1, 390.5), (237.0, 530.8), (108.4, 671.0), (108.4, 741.2), (155.2, 776.2),
            (377.3, 776.2), (482.5, 939.9), (576.0, 974.9), (634.4, 881.4), (634.4, 706.1), (692.9, 659.4), (844.8, 647.7),
            (891.6, 589.2), (879.9, 519.1), (809.7, 472.3), (564.3, 425.6), (447.4, 320.4), (400.6, 191.8), (353.9, 145.1)], fill=P["sand"])

# Hofparzellen, keilförmig zum Platz (14)
for punkte in (
        [(399.1, 544.4), (326.7, 533.4), (328.3, 588.0), (399.9, 572.8)],
        [(410.7, 513.6), (349.1, 474.1), (328.3, 524.6), (399.9, 539.8)],
        [(433.9, 490.1), (393.7, 429.0), (354.2, 466.7), (413.4, 509.7)],
        [(464.6, 478.1), (452.8, 405.9), (401.3, 424.3), (437.9, 487.7)],
        [(497.6, 479.7), (516.1, 408.9), (461.6, 404.7), (469.2, 477.5)],
        [(527.0, 494.5), (572.7, 437.4), (524.7, 411.4), (502.0, 481.0)],
        [(547.9, 520.0), (612.9, 486.4), (579.6, 443.1), (530.6, 497.5)],
        [(556.6, 551.8), (629.7, 547.6), (616.8, 494.5), (549.9, 524.2)],
        [(551.6, 584.4), (620.1, 610.2), (629.9, 556.5), (556.7, 556.4)],
        [(533.8, 612.1), (585.9, 663.6), (616.7, 618.5), (549.9, 588.7)],
        [(506.3, 630.2), (532.9, 698.4), (579.4, 669.8), (530.5, 615.3)],
        [(473.8, 635.6), (470.3, 708.7), (524.5, 701.4), (501.9, 631.8)],
        [(441.9, 627.2), (409.0, 692.6), (461.4, 708.0), (469.1, 635.2)],
        [(416.1, 606.6), (359.5, 653.0), (401.1, 688.4), (437.8, 625.0)],
):
    p.flaeche(punkte, fill=P["hofparzellen_keilfoermig"], stroke=P["creme"], stroke_width=1.2)

# Dorfplatz
p.kreis(477.5, 556.4, 78.0, fill=P["dorfplatz"], stroke=P["gruen"], stroke_width=2)
p.linienzuege([[(304.8, 196.5), (309.2, 205.7), (313.6, 214.9), (318.1, 224.1), (322.5, 233.3), (326.9, 242.5), (331.3, 251.8),
                (335.7, 261.0), (340.2, 270.2), (344.6, 279.4), (349.0, 288.6), (353.4, 297.8), (357.8, 307.0), (362.2, 316.2),
                (366.7, 325.4), (371.1, 334.6), (375.5, 343.9), (379.9, 353.1), (384.3, 362.3), (388.8, 371.5), (393.2, 380.7),
                (397.6, 389.9), (402.0, 399.1), (406.4, 408.3), (410.8, 417.5)],
                [(304.8, 196.5), (309.2, 205.7), (313.6, 214.9), (318.1, 224.1), (322.5, 233.3), (326.9, 242.5), (331.3, 251.8),
                (335.7, 261.0), (340.2, 270.2), (344.6, 279.4), (349.0, 288.6), (353.4, 297.8), (357.8, 307.0), (362.2, 316.2),
                (366.7, 325.4), (371.1, 334.6), (375.5, 343.9), (379.9, 353.1), (384.3, 362.3), (388.8, 371.5), (393.2, 380.7),
                (397.6, 389.9), (402.0, 399.1), (406.4, 408.3), (410.8, 417.5)],
                [(564.3, 914.2), (562.2, 905.5), (560.1, 896.8), (558.0, 888.1), (555.9, 879.5), (553.8, 870.8), (551.7, 862.1),
                (549.6, 853.5), (547.4, 844.8), (545.3, 836.1), (543.2, 827.4), (541.1, 818.8), (539.0, 810.1), (536.9, 801.4),
                (534.8, 792.8), (532.7, 784.1), (530.6, 775.4), (528.5, 766.7), (526.4, 758.1), (524.3, 749.4), (522.2, 740.7),
                (520.1, 732.1), (518.0, 723.4), (515.9, 714.7), (513.8, 706.0)],
                [(850.6, 567.0), (841.5, 566.8), (832.4, 566.5), (823.2, 566.2), (814.1, 566.0), (805.0, 565.7), (795.8, 565.5),
                (786.7, 565.2), (777.6, 564.9), (768.4, 564.7), (759.3, 564.4), (750.2, 564.2), (741.0, 563.9), (731.9, 563.6),
                (722.8, 563.4), (713.6, 563.1), (704.5, 562.8), (695.3, 562.6), (686.2, 562.3), (677.1, 562.1), (667.9, 561.8),
                (658.8, 561.5), (649.7, 561.3), (640.5, 561.0), (631.4, 560.8)],
                [(564.3, 914.2), (562.2, 905.5), (560.1, 896.8), (558.0, 888.1), (555.9, 879.5), (553.8, 870.8), (551.7, 862.1),
                (549.6, 853.5), (547.4, 844.8), (545.3, 836.1), (543.2, 827.4), (541.1, 818.8), (539.0, 810.1), (536.9, 801.4),
                (534.8, 792.8), (532.7, 784.1), (530.6, 775.4), (528.5, 766.7), (526.4, 758.1), (524.3, 749.4), (522.2, 740.7),
                (520.1, 732.1), (518.0, 723.4), (515.9, 714.7), (513.8, 706.0)]], fill='none', stroke=P["braun"], stroke_width=9, stroke_linecap='round', stroke_linejoin='round')
p.linienzuege([[(304.8, 196.5), (309.2, 205.7), (313.6, 214.9), (318.1, 224.1), (322.5, 233.3), (326.9, 242.5), (331.3, 251.8),
                (335.7, 261.0), (340.2, 270.2), (344.6, 279.4), (349.0, 288.6), (353.4, 297.8), (357.8, 307.0), (362.2, 316.2),
                (366.7, 325.4), (371.1, 334.6), (375.5, 343.9), (379.9, 353.1), (384.3, 362.3), (388.8, 371.5), (393.2, 380.7),
                (397.6, 389.9), (402.0, 399.1), (406.4, 408.3), (410.8, 417.5)],
                [(304.8, 196.5), (309.2, 205.7), (313.6, 214.9), (318.1, 224.1), (322.5, 233.3), (326.9, 242.5), (331.3, 251.8),
                (335.7, 261.0), (340.2, 270.2), (344.6, 279.4), (349.0, 288.6), (353.4, 297.8), (357.8, 307.0), (362.2, 316.2),
                (366.7, 325.4), (371.1, 334.6), (375.5, 343.9), (379.9, 353.1), (384.3, 362.3), (388.8, 371.5), (393.2, 380.7),
                (397.6, 389.9), (402.0, 399.1), (406.4, 408.3), (410.8, 417.5)],
                [(564.3, 914.2), (562.2, 905.5), (560.1, 896.8), (558.0, 888.1), (555.9, 879.5), (553.8, 870.8), (551.7, 862.1),
                (549.6, 853.5), (547.4, 844.8), (545.3, 836.1), (543.2, 827.4), (541.1, 818.8), (539.0, 810.1), (536.9, 801.4),
                (534.8, 792.8), (532.7, 784.1), (530.6, 775.4), (528.5, 766.7), (526.4, 758.1), (524.3, 749.4), (522.2, 740.7),
                (520.1, 732.1), (518.0, 723.4), (515.9, 714.7), (513.8, 706.0)],
                [(850.6, 567.0), (841.5, 566.8), (832.4, 566.5), (823.2, 566.2), (814.1, 566.0), (805.0, 565.7), (795.8, 565.5),
                (786.7, 565.2), (777.6, 564.9), (768.4, 564.7), (759.3, 564.4), (750.2, 564.2), (741.0, 563.9), (731.9, 563.6),
                (722.8, 563.4), (713.6, 563.1), (704.5, 562.8), (695.3, 562.6), (686.2, 562.3), (677.1, 562.1), (667.9, 561.8),
                (658.8, 561.5), (649.7, 561.3), (640.5, 561.0), (631.4, 560.8)],
                [(564.3, 914.2), (562.2, 905.5), (560.1, 896.8), (558.0, 888.1), (555.9, 879.5), (553.8, 870.8), (551.7, 862.1),
                (549.6, 853.5), (547.4, 844.8), (545.3, 836.1), (543.2, 827.4), (541.1, 818.8), (539.0, 810.1), (536.9, 801.4),
                (534.8, 792.8), (532.7, 784.1), (530.6, 775.4), (528.5, 766.7), (526.4, 758.1), (524.3, 749.4), (522.2, 740.7),
                (520.1, 732.1), (518.0, 723.4), (515.9, 714.7), (513.8, 706.0)]], fill='none', stroke=P["creme2"], stroke_width=5.4, stroke_linecap='round', stroke_linejoin='round')
p.linienzug([(412.5, 587.5), (407.7, 589.9), (402.9, 592.2), (398.0, 594.5), (393.2, 596.8), (388.3, 599.2), (383.5, 601.5),
              (378.6, 603.8), (373.8, 606.1), (369.0, 608.5), (364.1, 610.8), (359.3, 613.1), (354.4, 615.4), (349.6, 617.8),
              (344.7, 620.1), (339.9, 622.4), (335.1, 624.7), (330.2, 627.1), (325.4, 629.4), (320.5, 631.7), (315.7, 634.0),
              (310.8, 636.4), (306.0, 638.7), (301.2, 641.0), (296.3, 643.3), (291.5, 645.7), (286.6, 648.0), (281.8, 650.3),
              (276.9, 652.6), (272.1, 655.0), (267.3, 657.3), (262.4, 659.6), (257.6, 661.9), (252.7, 664.2), (247.9, 666.6),
              (243.0, 668.9), (238.2, 671.2), (233.4, 673.5), (228.5, 675.9), (223.7, 678.2), (218.8, 680.5), (214.0, 682.8),
              (209.1, 685.2), (204.3, 687.5), (199.4, 689.8), (194.6, 692.1), (189.8, 694.5), (184.9, 696.8), (180.1, 699.1),
              (175.2, 701.4), (170.4, 703.8)], fill='none', stroke=P["braun2"], stroke_width=12, stroke_linecap='round', stroke_linejoin='round')
p.linienzug([(412.5, 587.5), (407.7, 589.9), (402.9, 592.2), (398.0, 594.5), (393.2, 596.8), (388.3, 599.2), (383.5, 601.5),
              (378.6, 603.8), (373.8, 606.1), (369.0, 608.5), (364.1, 610.8), (359.3, 613.1), (354.4, 615.4), (349.6, 617.8),
              (344.7, 620.1), (339.9, 622.4), (335.1, 624.7), (330.2, 627.1), (325.4, 629.4), (320.5, 631.7), (315.7, 634.0),
              (310.8, 636.4), (306.0, 638.7), (301.2, 641.0), (296.3, 643.3), (291.5, 645.7), (286.6, 648.0), (281.8, 650.3),
              (276.9, 652.6), (272.1, 655.0), (267.3, 657.3), (262.4, 659.6), (257.6, 661.9), (252.7, 664.2), (247.9, 666.6),
              (243.0, 668.9), (238.2, 671.2), (233.4, 673.5), (228.5, 675.9), (223.7, 678.2), (218.8, 680.5), (214.0, 682.8),
              (209.1, 685.2), (204.3, 687.5), (199.4, 689.8), (194.6, 692.1), (189.8, 694.5), (184.9, 696.8), (180.1, 699.1),
              (175.2, 701.4), (170.4, 703.8)], fill='none', stroke=P["creme2"], stroke_width=7.6, stroke_linecap='round', stroke_linejoin='round')

# Niederdeutsche Hallenhäuser, giebelständig
p.flaeche([(397.8, 570.7), (345.8, 570.5), (345.2, 549.8), (397.1, 546.7)], fill=P["niederdeutsche_hallenhaeuser"], stroke=P["braun_dunkel"], stroke_width=1.3)

# Scheunen und Stallungen
p.flaeche([(327.9, 575.7), (327.1, 545.7), (303.1, 546.4), (304.0, 576.4)], fill=P["scheunen_stallungen"], stroke=P["braun_dunkel"], stroke_width=1.1)

# Niederdeutsche Hallenhäuser, giebelständig
p.flaeche([(398.9, 537.0), (351.5, 515.7), (359.3, 496.6), (408.0, 514.9)], fill=P["niederdeutsche_hallenhaeuser"], stroke=P["braun_dunkel"], stroke_width=1.3)

# Scheunen und Stallungen
p.flaeche([(333.0, 513.2), (344.4, 485.4), (322.2, 476.3), (310.8, 504.1)], fill=P["scheunen_stallungen"], stroke=P["braun_dunkel"], stroke_width=1.1)

# Niederdeutsche Hallenhäuser, giebelständig
p.flaeche([(413.6, 506.8), (378.9, 468.0), (393.8, 453.7), (430.9, 490.2)], fill=P["niederdeutsche_hallenhaeuser"], stroke=P["braun_dunkel"], stroke_width=1.3)

# Scheunen und Stallungen
p.flaeche([(363.1, 458.2), (384.8, 437.5), (368.2, 420.1), (346.5, 440.8)], fill=P["scheunen_stallungen"], stroke=P["braun_dunkel"], stroke_width=1.1)

# Niederdeutsche Hallenhäuser, giebelständig
p.flaeche([(439.3, 485.1), (423.4, 435.5), (442.8, 428.6), (461.9, 477.0)], fill=P["niederdeutsche_hallenhaeuser"], stroke=P["braun_dunkel"], stroke_width=1.3)

# Scheunen und Stallungen
p.flaeche([(412.9, 420.1), (441.2, 410.1), (433.1, 387.5), (404.8, 397.5)], fill=P["scheunen_stallungen"], stroke=P["braun_dunkel"], stroke_width=1.1)

# Niederdeutsche Hallenhäuser, giebelständig
p.flaeche([(471.6, 475.7), (477.2, 424.0), (497.8, 425.5), (495.5, 477.5)], fill=P["niederdeutsche_hallenhaeuser"], stroke=P["braun_dunkel"], stroke_width=1.3)

# Scheunen und Stallungen
p.flaeche([(473.9, 405.7), (503.8, 408.0), (505.6, 384.0), (475.7, 381.7)], fill=P["scheunen_stallungen"], stroke=P["braun_dunkel"], stroke_width=1.1)

# Niederdeutsche Hallenhäuser, giebelständig
p.flaeche([(504.9, 480.3), (531.1, 435.3), (549.2, 445.1), (526.0, 491.7)], fill=P["niederdeutsche_hallenhaeuser"], stroke=P["braun_dunkel"], stroke_width=1.3)

# Scheunen und Stallungen
p.flaeche([(535.5, 417.3), (561.9, 431.5), (573.3, 410.4), (546.9, 396.1)], fill=P["scheunen_stallungen"], stroke=P["braun_dunkel"], stroke_width=1.1)

# Niederdeutsche Hallenhäuser, giebelständig
p.flaeche([(533.5, 498.0), (575.7, 467.6), (588.3, 483.9), (548.1, 517.0)], fill=P["niederdeutsche_hallenhaeuser"], stroke=P["braun_dunkel"], stroke_width=1.3)

# Scheunen und Stallungen
p.flaeche([(587.1, 452.9), (605.4, 476.7), (624.4, 462.0), (606.1, 438.2)], fill=P["scheunen_stallungen"], stroke=P["braun_dunkel"], stroke_width=1.1)

# Niederdeutsche Hallenhäuser, giebelständig
p.flaeche([(552.4, 525.9), (603.3, 515.2), (608.2, 535.3), (558.0, 549.2)], fill=P["niederdeutsche_hallenhaeuser"], stroke=P["braun_dunkel"], stroke_width=1.3)

# Scheunen und Stallungen
p.flaeche([(619.7, 506.4), (626.8, 535.6), (650.1, 529.9), (643.0, 500.8)], fill=P["scheunen_stallungen"], stroke=P["braun_dunkel"], stroke_width=1.1)

# Niederdeutsche Hallenhäuser, giebelständig
p.flaeche([(558.3, 559.0), (609.2, 570.0), (605.5, 590.3), (554.0, 582.6)], fill=P["niederdeutsche_hallenhaeuser"], stroke=P["braun_dunkel"], stroke_width=1.3)

# Scheunen und Stallungen
p.flaeche([(627.7, 568.6), (622.3, 598.1), (645.9, 602.4), (651.3, 572.9)], fill=P["scheunen_stallungen"], stroke=P["braun_dunkel"], stroke_width=1.1)

# Niederdeutsche Hallenhäuser, giebelständig
p.flaeche([(550.3, 591.6), (592.2, 622.4), (580.6, 639.4), (536.7, 611.4)], fill=P["niederdeutsche_hallenhaeuser"], stroke=P["braun_dunkel"], stroke_width=1.3)

# Scheunen und Stallungen
p.flaeche([(609.7, 628.7), (592.8, 653.4), (612.6, 667.0), (629.6, 642.2)], fill=P["scheunen_stallungen"], stroke=P["braun_dunkel"], stroke_width=1.1)

# Niederdeutsche Hallenhäuser, giebelständig
p.flaeche([(529.6, 618.2), (555.5, 663.3), (537.9, 674.2), (509.2, 630.8)], fill=P["niederdeutsche_hallenhaeuser"], stroke=P["braun_dunkel"], stroke_width=1.3)

# Scheunen und Stallungen
p.flaeche([(568.9, 676.2), (543.4, 692.0), (556.0, 712.4), (581.5, 696.7)], fill=P["scheunen_stallungen"], stroke=P["braun_dunkel"], stroke_width=1.1)

# Niederdeutsche Hallenhäuser, giebelständig
p.flaeche([(500.0, 634.1), (505.2, 685.8), (484.8, 688.6), (476.2, 637.3)], fill=P["niederdeutsche_hallenhaeuser"], stroke=P["braun_dunkel"], stroke_width=1.3)

# Scheunen und Stallungen
p.flaeche([(512.3, 703.1), (482.5, 707.0), (485.7, 730.8), (515.5, 726.8)], fill=P["scheunen_stallungen"], stroke=P["braun_dunkel"], stroke_width=1.1)

# Niederdeutsche Hallenhäuser, giebelständig
p.flaeche([(466.4, 636.5), (450.2, 685.9), (430.4, 680.1), (443.4, 629.8)], fill=P["niederdeutsche_hallenhaeuser"], stroke=P["braun_dunkel"], stroke_width=1.3)

# Scheunen und Stallungen
p.flaeche([(449.6, 704.5), (420.8, 696.1), (414.1, 719.1), (442.8, 727.6)], fill=P["scheunen_stallungen"], stroke=P["braun_dunkel"], stroke_width=1.1)

# Niederdeutsche Hallenhäuser, giebelständig
p.flaeche([(434.8, 625.1), (399.8, 663.6), (384.1, 650.3), (416.5, 609.6)], fill=P["niederdeutsche_hallenhaeuser"], stroke=P["braun_dunkel"], stroke_width=1.3)

# Scheunen und Stallungen
p.flaeche([(391.7, 680.4), (368.9, 661.0), (353.3, 679.3), (376.2, 698.7)], fill=P["scheunen_stallungen"], stroke=P["braun_dunkel"], stroke_width=1.1)
p.text(477.5, 492.0, 'Dorfplatz', font_size=13, text_anchor='middle', fill='none', stroke=P["weiss"], stroke_width=3.4, font_weight='bold')
p.text(477.5, 492.0, 'Dorfplatz', font_size=13, text_anchor='middle', fill=P["gruen_dunkel"], font_weight='bold')
p.text(243.0, 654.9, 'Zufahrt', font_size=11, text_anchor='middle', fill='none', stroke=P["weiss"], stroke_width=3.4, font_weight='bold')
p.text(243.0, 654.9, 'Zufahrt', font_size=11, text_anchor='middle', fill=P["braun_dunkel3"], font_weight='bold')
p.text(357.8, 295.0, 'Feldweg', font_size=10, text_anchor='middle', fill='none', stroke=P["weiss"], stroke_width=3.4)
p.text(357.8, 295.0, 'Feldweg', font_size=10, text_anchor='middle', fill=P["braun_dunkel3"])
p.text(60, 58, 'Osterlund', fill=P["grau_dunkel"], font_size=30, font_weight='bold')
p.text(60, 84, 'Ortsplan – 180 Einwohner auf 4,75 km² · vollständiger Rundling mit vierzehn Höfen', font_size=15, fill=P["grau"])
p.linienzug([(345.0, 560.4), (285.1, 563.5)], stroke=P["weiss"], stroke_width=3.4, fill='none')
p.linienzug([(345.0, 560.4), (285.1, 563.5)], stroke=P["braun_dunkel2"], stroke_width=1.3, fill='none')
p.text(279.1, 567.5, 'Feuerwehr', font_size=12, text_anchor='end', fill='none', stroke=P["weiss"], stroke_width=3.6, font_weight='bold')
p.text(279.1, 567.5, 'Feuerwehr', font_size=12, text_anchor='end', fill=P["grau_dunkel"], font_weight='bold')
p.linienzug([(431.5, 433.2), (407.4, 378.3)], stroke=P["weiss"], stroke_width=3.4, fill='none')
p.linienzug([(431.5, 433.2), (407.4, 378.3)], stroke=P["braun_dunkel2"], stroke_width=1.3, fill='none')
p.text(401.4, 382.3, 'Schule', font_size=12, text_anchor='end', fill='none', stroke=P["weiss"], stroke_width=3.6, font_weight='bold')
p.text(401.4, 382.3, 'Schule', font_size=12, text_anchor='end', fill=P["grau_dunkel"], font_weight='bold')
p.linienzug([(605.3, 525.2), (663.8, 511.7)], stroke=P["weiss"], stroke_width=3.4, fill='none')
p.linienzug([(605.3, 525.2), (663.8, 511.7)], stroke=P["braun_dunkel2"], stroke_width=1.3, fill='none')
p.text(669.8, 515.7, 'Apotheke', font_size=12, text_anchor='start', fill='none', stroke=P["weiss"], stroke_width=3.6, font_weight='bold')
p.text(669.8, 515.7, 'Apotheke', font_size=12, text_anchor='start', fill=P["grau_dunkel"], font_weight='bold')
p.linienzug([(545.0, 670.1), (572.6, 723.3)], stroke=P["weiss"], stroke_width=3.4, fill='none')
p.linienzug([(545.0, 670.1), (572.6, 723.3)], stroke=P["braun_dunkel2"], stroke_width=1.3, fill='none')
p.text(578.6, 727.3, 'Kirche', font_size=12, text_anchor='start', fill='none', stroke=P["weiss"], stroke_width=3.6, font_weight='bold')
p.text(578.6, 727.3, 'Kirche', font_size=12, text_anchor='start', fill=P["grau_dunkel"], font_weight='bold')
p.kreis(484.3, 553.1, 26, fill=P["gruen2"], stroke=P["gruen_dunkel2"], stroke_width=2)
p.kreis(484.3, 553.1, 17, fill=P["gruen3"], stroke='none')
p.linienzug([(484.3, 577.1), (484.3, 587.1)], stroke=P["braun_dunkel4"], stroke_width=4)
p.text(484.3, 605.1, 'Dorflinde', font_size=11, text_anchor='middle', fill='none', stroke=P["weiss"], stroke_width=3.6, font_weight='bold')
p.text(484.3, 605.1, 'Dorflinde', font_size=11, text_anchor='middle', fill=P["grau_dunkel"], font_weight='bold')
p.rechteck(60, 882, 360, 126, fill=P["weiss"], fill_opacity=0.92, stroke=P["schwarz"], stroke_width=1)

# Niederdeutsche Hallenhäuser, giebelständig
p.rechteck(76, 896, 26, 13, fill=P["niederdeutsche_hallenhaeuser"], stroke=P["braun_dunkel"], stroke_width=1)
p.text(112, 906, 'Niederdeutsche Hallenhäuser, giebelständig', fill=P["grau_dunkel"], font_size=11)

# Scheunen und Stallungen
p.rechteck(76, 920, 26, 13, fill=P["scheunen_stallungen"], stroke=P["braun_dunkel"], stroke_width=1)
p.text(112, 930, 'Scheunen und Stallungen', fill=P["grau_dunkel"], font_size=11)

# Hofparzellen, keilförmig zum Platz
p.rechteck(76, 944, 26, 13, fill=P["hofparzellen_keilfoermig"], stroke=P["creme"], stroke_width=1)
p.text(112, 954, 'Hofparzellen, keilförmig zum Platz', fill=P["grau_dunkel"], font_size=11)

# Dorfplatz
p.rechteck(76, 968, 26, 13, fill=P["dorfplatz"], stroke=P["gruen"], stroke_width=1)
p.text(112, 978, 'Dorfplatz', fill=P["grau_dunkel"], font_size=11)
p.rechteck(60.0, 1050.0, 61.9, 12, fill=P["schwarz"], stroke=P["schwarz"], stroke_width=0.8)
p.rechteck(121.9, 1050.0, 61.9, 12, fill=P["weiss2"], stroke=P["schwarz"], stroke_width=0.8)
p.rechteck(183.7, 1050.0, 61.9, 12, fill=P["schwarz"], stroke=P["schwarz"], stroke_width=0.8)
p.rechteck(245.6, 1050.0, 61.9, 12, fill=P["weiss2"], stroke=P["schwarz"], stroke_width=0.8)
for x, y, t in (
        (60.0, 1042.0, '0'), (121.9, 1042.0, '0.25'), (183.7, 1042.0, '0.5'), (245.6, 1042.0, '0.75'), (307.4, 1042.0, '1'),
):
    p.text(x, y, t, fill=P["grau_dunkel"], font_size=11, text_anchor='middle')
p.text(319.4, 1042.0, 'km', fill=P["grau_dunkel"], font_size=11)
p.flaeche([(930.0, 60.0), (940.0, 86.0), (920.0, 86.0)], fill=P["schwarz"])
p.text(930.0, 104.0, 'N', fill=P["grau_dunkel"], font_size=14, font_weight='bold', text_anchor='middle')

p.fertig()
