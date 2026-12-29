"""Karten für Josefine Moulin. Körperbeschreibung: Vollprofil, Kapitel II; Stücke und Frisuren: Kleiderschrank."""
NAME = "Josefine Moulin"
KICKER = "Firbrook · Unterstadt, Haselweg (Entwurf)"
BASIS = ("Full-body {P} photorealistic photograph of a 25-year-old woman, 160 cm tall, around 67 kg, with a relatively narrow basic shape, square to slightly triangular, and soft curves, the emphasis on bust and seat; her bearing relaxed, the chest slightly forward. "
"A very voluminous bust, cup size E, elongated in shape with the main volume in the lower part and completely without projection to the sides. "
"A rather straight waist in keeping with her build. A stomach of even volume without noticeable bulges, very soft. "
"A heart-shaped seat with a longer vertical axis, strong projection to the back, medium projection to the sides and a strongly pronounced vertical centre line. "
"Legs, feet, arms and hands balanced in proportion to the whole body. "
"Fair, warm-toned skin; face, arms and legs lightly tanned, décolleté, bust, stomach and seat paler; freckles scattered wildly across face and shoulders, and isolated small moles over the whole body, none of which stands out. "
"Her face is an elongated oval. Fawn-brown, round eyes, slightly upswept at the outer corners, beneath dense, broad, curved eyebrows with a clear contour; a saddle nose of normal width; full, wave-shaped lips with a playful smile around them. "
"Light brown, shoulder-length hair, straight to slightly wavy.")
FRISUREN = {
"6 · a": "Her hair is half up, the top section twisted in strands and pinned at the back of the head, swept back without a visible parting, the lengths falling in large, soft curls.",
"6 · b": "Her hair is half up, a broad, loosened braid running from the hairline along the side to the back of the head and tied there as a half ponytail, without a visible parting, the lengths open with wavy tips.",
"6 · c": "Her hair is a low chignon, a twisted side section laid over the head like a hairband, with volume at the crown, the lengths pinned in loops low at the nape, long fringe strands and curled strands framing the face.",
"6 · d": "Her hair is a high braided bun, braided in at the sides and pinned at the upper back of the head into a large bun of loose loops, without a visible parting, curled strands at the nape and face.",
"6 · e": "Her hair is a curly updo, curled throughout, the sides loosely turned back and individual curls pinned at the lower back of the head, without a visible parting, loose curls at temples and nape.",
"6 · f": "Her hair is a messy bun, twisted into a loose knot high on the crown, without a visible parting, with ends sticking out and long wavy strands falling into the face.",
}
LOA = "A small black fine-line tattoo of a camper van with an open pop-up roof beside a fir tree, a crescent moon and stars above it, is visible on the outside of her left upper arm."
LUI = "A small black fine-line tattoo with delicate dot shading, a tent with a campfire between two fir trees beneath a crescent moon and stars, is visible on the inside of her left forearm."
LUA = "A small black fine-line tattoo of a figure lying with its head outside in a tent opening, with a moon, a star and a ringed planet above and grasses and a small twig by the tent, is visible on the outside of her left forearm."
ROA = "A small black fine-line tattoo of a French press with three coffee beans beside it, with dot shading and black areas on the frame, is visible on the outside of her right upper arm."
RUI = "A small black fine-line tattoo of an octagonal moka pot with a black filled handle is visible on the inside of her right forearm."
HALB = "She wears open gold half hoops made of four parallel arches, two smooth and two set with clear stones."
CREOLE = "She wears a small, sturdy, smooth gold hoop in the earlobe."
BLUETE = "She wears two gold ear studs with teardrop-shaped clear stones, a half blossom with a small round pendant and above it a smaller stud of three leaves."
KLEMME = "She wears a slim gold ear cuff on the outer rim of the ear, set all round with small clear stones."
SNEAKER = "flat rose-gold platform lace-up sneakers with a smooth, slightly glossy surface, three large gold-coloured decorative buttons beside the lacing and a high white platform sole"
KNIE = "camel over-the-knee boots in suede look with a soft, slightly gathered shaft, a rounded toe, a slim platform and a high block heel"
HOSE = "sand-beige trousers with a very high darted waistband, a narrow tapering ankle-length leg, smooth woven fabric and slant pockets"
TASCHE = "a rectangular beige shoulder bag with a hint of rosé, with a flap, fine-grained leather look, gold-coloured buckles and a wide light strap"
BRILLE = "large angular black sunglasses with rounded edges, a wide glossy frame and dark grey lenses"
F, D = "front view", "three-quarter front view"
R, B = "candid and relaxed", "candid and in motion"
def T(t): return f"{t}, worn with {HOSE}, and {SNEAKER}."
GRUPPEN = [
("Kleider", "Komplette Outfits, je eine Karte."),
("Tops & Bodys mit Stoffhose", "Modular: elf Oberteile, jedes genau einmal. Im Kleiderschrank gibt es nur eine Hose, deshalb tragen alle elf Karten die Stoffhose, und keine Kombination kommt doppelt vor."),
("Mäntel", "Beide Mäntel sind geschlossen getragen und bekommen deshalb eine eigene Karte, jeweils mit einer der beiden Strumpfhosen."),
("Ausgehen", "Komplette Outfits, je eine Karte."),
]
KARTEN = [
(0, ["8 · I · a"], "6 · f", F, "beugt sich über das Kühlsieb und riecht", [CREOLE],
 f"A light beige dress with a sand-brown leaf and tendril pattern, a sweetheart neckline, short puff sleeves, a corset bodice with a V-shaped waist seam and a wide flared mini skirt in firm woven fabric, worn with {SNEAKER}.",
 "Standing beside a small drum roaster in a vaulted coffee-roasting cellar, bending over the cooling tray and lifting a handful of fresh beans to her nose, her eyes on the beans.", "warm lamplight under brick vaults", R),
(0, ["8 · I · b"], "6 · a", D, "sitzt in der Schiebetür", [LUA],
 f"A pale vanilla-yellow dress with scattered yellow flowers, a deep V-neck with lacing beneath, short puff sleeves, a corset waist and a wide flared mini skirt, worn with {SNEAKER}.",
 "Sitting in the open sliding door of a blue-grey camper van by a stream, her left side turned towards the viewer, feet on the step, slowly pressing down the plunger of a steel French press and watching the coffee.", "low morning sun over the water", R),
(0, ["8 · I · c"], "6 · d", D, "sitzt an der Nähmaschine", [HALB],
 f"A vanilla-yellow mini dress with pink and red blossoms, a sweetheart neckline, large puff sleeves, a corset bodice with a V-shaped waist seam and a wide flared mini skirt, worn with {SNEAKER}.",
 "Sitting on a stool at an antique black sewing machine with golden scrollwork by a barn-loft window, one foot on the treadle, guiding a pink ribbon under the needle with both hands.", "soft daylight from a side window", B),
(0, ["8 · I · d"], "6 · b", F, "kniet auf der Picknickdecke", [],
 "A cream-white dress with salmon-pink roses, an off-the-shoulder neckline with a frilled edge and tie band, short puff sleeves, a defined waist and a short tiered skirt with pockets; she is barefoot.",
 "Kneeling on a picnic blanket on a lake shore and placing a single wildflower in a glass between bread, cheese and tomatoes, tilting her head to judge the arrangement.", "golden hour light on the lake", R),
(0, ["8 · I · e"], "6 · e", F, "steht auf Zehenspitzen", [BLUETE],
 f"A white dress with flower tendrils in pink, yellow and green, off-the-shoulder with separate puff sleeves, a crosswise gathered corset bodice and a wide flared mini skirt, worn with {SNEAKER}.",
 "Standing on tiptoe in a tiny flower shop and stretching towards a bunch of dried flowers hanging from a beam, looking up at it, buckets of roses around her feet.", "bright midday light through a shop window", B),
(0, ["8 · I · f"], "6 · c", D, "hockt vor einem alten Stein", [KLEMME],
 f"A cream-white dress with pink rose twigs, off-the-shoulder with a frilled flounce, a tightly cut bodice with a deep V-shaped waist seam, a flared mini skirt and lace trim at flounce and hem, worn with {KNIE}.",
 "Crouching in front of an old, ivy-framed gravestone in a well-tended churchyard, brushing autumn leaves from the inscription with her fingertips and reading it with an amused look.", "mild October sunlight through coloured leaves", R),
(0, ["8 · I · g"], "6 · f", F, "hängt mit erhobenen Armen einen Vorhang auf", [LUI, RUI, CREOLE],
 f"A plain white mini dress in textured fabric with floral embroidery, a wide round neckline with a tied bow, puff sleeves with a flounce above, a waisted A-line cut and a scalloped hem, worn with {SNEAKER}.",
 "Standing on the grass at the open rear doors of a camper van with both arms raised, the insides of her forearms facing the viewer, threading a small floral curtain onto a rail and looking up at the hooks.", "bright overcast daylight", B),
(0, ["8 · I · h"], "6 · a", F, "sitzt auf dem hohen Hocker, Knöchel gekreuzt", [],
 f"A white dress with a dense pink rose pattern, an off-the-shoulder neckline with keyhole and tie band, short puff sleeves, a slim waist and a short skirt with a double flounce tier, worn with {SNEAKER}.",
 "Sitting on a high stool in an old-fashioned ice-cream parlour with her ankles crossed, a sundae glass in one hand, dipping the long spoon and looking at the next bite.", "cheerful afternoon light", R),
(0, ["8 · I · i"], "6 · d", F, "geht mit einer Kaffeetüte durch die Gasse", [KLEMME],
 f"A pale pink dress with pink roses, an off-the-shoulder neckline with a frilled edge and tie band, short puff sleeves, a wide smocked waist and a flared mini skirt, worn with {SNEAKER}, and {TASCHE}.",
 "Walking through a narrow old-town lane early in the morning with a small paper bag of coffee with a handwritten note in her hand, looking up at the house doors to find the right one.", "cool dawn light with the first sun on the gables", B),
(0, ["8 · I · j"], "6 · e", D, "beugt sich über den Plattenspieler", [HALB],
 "A plain pink dress with an off-the-shoulder collar with double white lace trim and a tied bow, a corset bodice with a V-shaped waist seam and a wide flared short skirt; she is barefoot.",
 "Leaning over a heavy old chest of drawers in her bedroom and lowering the needle of a record player onto a record with two fingers, watching the groove, fairy lights at the window.", "warm evening lamplight", R),
(0, ["8 · I · k"], "6 · c", F, "lehnt am Brückengeländer", [BLUETE],
 f"A pale pink dress with a tone-on-tone floral texture, a sweetheart neckline, gathered off-the-shoulder sleeves, a corset bodice with a V-shaped waist seam and a wide flared mini skirt with a slightly transparent top layer, worn with {KNIE}.",
 "Leaning back against the stone parapet of an ornate bridge in the evening, both hands resting on the stone beside her, listening to a street fiddler and watching the bow move.", "blue-hour light with golden lanterns", R),
(0, ["8 · I · l"], "6 · b", D, "steht und richtet einer Freundin die Schleife", [LOA, LUA],
 f"A plain light blue dress with a straight neckline, sleeveless with large tied bows on the shoulders, a waisted bodice with lengthwise seams and a short deeply pleated skirt in smooth firm fabric, worn with {SNEAKER}.",
 "Standing in a small boutique with her left side turned towards the viewer, straightening a crooked bow on a friend's sleeve with both hands, her eyes fixed on the loops.", "soft shop light mixed with daylight", R),
(0, ["8 · I · m"], "6 · f", D, "geht mit Korb über die Wiese", [ROA, CREOLE],
 f"A cream dress with small pink scattered flowers and green leaves, a sweetheart neckline, wide straps, a corset bodice and a wide flared calf-length skirt, worn with {SNEAKER}.",
 "Walking up a flowering meadow with a wicker basket on her left arm, her right side turned towards the viewer, lifting the hem a little with her free hand and watching where she steps.", "clear May sunlight", B),
(0, ["8 · I · n"], "6 · a", F, "sitzt auf dem Steg, Füße im Wasser", [LOA, ROA],
 f"A cream-white dress with pink roses, a straight frilled neckline with keyhole, wide straps, a gathered bodice with a corset waist and a flared calf-length skirt, with {BRILLE}; she is barefoot.",
 "Sitting on the end of a wooden jetty with her feet in the shallow water, a romance novel open on her lap, turning the page and smiling at what she reads, seen from the water.", "hazy summer morning light with mist on the lake", R),
(1, ["8 · II · a","8 · III · a"], "6 · b", F, "trägt ein Tablett", [LUA],
 T("A beige top with small bouquets of flowers in red and blue, a sweetheart neckline with keyhole and a long tie band, short puff sleeves and a smocked body"),
 "Weaving between the outdoor tables of a café on a historic main square, balancing a tray with two cups at hip height on her left hand and looking towards the guests she is serving.", "bright Saturday-morning sunlight", B),
(1, ["8 · II · b","8 · III · a"], "6 · d", F, "sitzt im Schneidersitz und schneidet Papier", [CREOLE],
 T("A cream-white cropped top with delicate scattered flowers, a round neckline, short puff sleeves, a gathered bust section with a pink bow and long ribbons, and pink-edged scalloped hems"),
 "Sitting cross-legged on her bedroom rug with an open album with a rose-patterned cover in front of her, cutting out a newspaper clipping with pinking shears and biting back a laugh.", "cosy lamplight on a rainy afternoon", R),
(1, ["8 · II · c","8 · III · a"], "6 · e", D, "sitzt auf der Treppe und bindet die Schuhe", [KLEMME],
 T("A cream top in fine lace throughout, with a square neckline and tied bow, short sleeves, an empire seam and a flared peplum with a handkerchief hem"),
 "Sitting on the front steps of a grey stone house, one foot drawn up a step, tying the laces of her sneaker into a neat bow and concentrating on the loop.", "fresh spring morning light", B),
(1, ["8 · II · d","8 · III · a"], "6 · f", D, "kniet und rollt den Schlafsack", [HALB],
 T("A fir-green cropped top with small white scattered flowers, a wide neckline with a frilled edge and tied bow, short puff sleeves, a smocked body and a frilled hem"),
 "Kneeling on the wooden floor of a converted barn loft, rolling up a sleeping bag with her whole weight on her hands and looking at the escaping end, a tent bag and a camping stove beside her.", "dusty shafts of afternoon sun", B),
(1, ["8 · II · e","8 · III · a"], "6 · a", D, "steigt aus dem Kleinwagen", [LOA],
 T("A pale pink top with yellow scattered flowers, a wide neckline with a flounce, wide frilled straps, a corset cut with lengthwise seams and a straight hem"),
 "Climbing out of a tiny grey two-seat electric car with a black roof parked in a narrow gap, her left side turned towards the viewer, one foot already on the cobbles and one hand on the door, glancing along the street.", "clear noon light", B),
(1, ["8 · II · f","8 · III · a"], "6 · c", F, "greift in die Kleiderstange", [BLUETE],
 T("A white cropped top with old-rose blossom tendrils, a straight gathered neckline with keyhole and tie band, frilled flutter sleeves and a corset cut"),
 "Standing beside a long clothes rail sorted by colour from cream to pink, pushing the hangers apart with one hand and pulling out a dress with the other, comparing two shades of pink.", "soft window light in the late morning", R),
(1, ["8 · II · g","8 · III · a"], "6 · b", D, "lehnt an der Anrichte und isst eine Waffel", [],
 T("A cream-white cropped top with small rosebuds, a V-neck with a frilled edge and tied bow, short puff sleeves and a tightly cut body"),
 "Leaning with her hip against a kitchen sideboard, holding a heart-shaped waffle on a napkin just below her chin and turning towards someone telling a story from the next room.", "warm Sunday-afternoon light", R),
(1, ["8 · II · h","8 · III · a"], "6 · d", D, "wischt den Tresen", [ROA, HALB],
 T("A fir-green bodysuit worn as a top, with underwired cups covered in cream lace and pink rose embroidery, corset seams, a crossed waistband, dotted mesh and small pink satin bows, tucked into the trousers"),
 "Standing at the end of the bar in an old warehouse music venue before the doors open, her right side turned towards the viewer, wiping the wooden counter with a cloth and laughing at something her colleague has said.", "warm bar lights against black walls", B),
(1, ["8 · II · i","8 · III · a"], "6 · c", F, "legt im Flur den Ohrring an", [CREOLE, LOA, ROA],
 T("A dark red bodysuit worn as a top, with satin-look underwired cups, a slim waistband, mesh inserts and blossom embroidery in red, black and gold, tucked into the trousers"),
 "Standing in the hallway of an old stone house before an evening out, fastening an earring with both hands and tilting her head, looking sideways at a wall mirror outside the picture.", "warm hallway light", R),
(1, ["8 · II · j","8 · III · a"], "6 · f", F, "sitzt auf der umgedrehten Kiste", [LUI, KLEMME],
 T("A black bodysuit worn as a top, with a V-neck, wide scallop-edged straps, underwired cups, opaque smooth panels at the centre and sides and floral lace across the front, tucked into the trousers"),
 "Sitting on an upturned drinks crate beside the bar of a music venue, holding out a small flowered tin of earplugs on her open left palm, the inside of her forearm facing up, and looking at the new volunteer in front of her.", "dim amber light with a hint of stage colour", R),
(1, ["8 · II · k","8 · III · a"], "6 · e", D, "sitzt seitlich auf dem Stuhl", [LOA, BLUETE],
 T("A dark violet bodysuit worn as a top, with underwired cups embroidered with blossoms in violet, pink and green, satin-look corset seams, mesh with eyelash lace and small pink bows, tucked into the trousers"),
 "Sitting turned sideways on a wooden chair in a vaulted wine tavern, her left side turned towards the viewer, one elbow on the backrest, shielding a candle flame with her hand and watching it steady itself.", "candlelight", R),
(2, ["8 · III · b","8 · III · c"], "6 · b", D, "macht einen Schritt über die Pfütze", [],
 f"A cream-beige single-breasted coat in trench style, about knee-length, in smooth woven fabric with a shirt collar, a tied belt, buttoned pockets and sleeve tabs, worn closed with sheer black fine-knit tights with small dotted diamonds in loose vertical rows, {SNEAKER}, and {TASCHE}.",
 "Taking a long step over a puddle on a cobbled lane after the rain, holding the bag against her side and looking down at the reflection of the gables.", "silvery light after rain", B),
(2, ["8 · III · e","8 · III · d"], "6 · a", F, "dreht sich im Schnee", [],
 f"A cream single-breasted winter coat with five large covered buttons, fastened to the neck, with a close-fitting bodice, a wide swinging skirt falling in deep pleats from the waist to below the knee, warm coat fabric, side pockets and wide brown faux-fur trim at collar, sleeves and hem, worn with sheer plain dark brown tights, and {SNEAKER}.",
 "Turning on the spot in falling snow in front of a Christmas market so that the skirt of the coat swings out, looking down at the whirling hem and laughing.", "falling snow and warm market lights at dusk", B),
(3, ["8 · IV · a"], "6 · c", D, "lehnt am Flügel", [LOA, HALB],
 "A red floor-length evening dress covered all over in sequins, with a V-neck, spaghetti straps, a figure-hugging cut and a high leg slit.",
 "Leaning with one arm on a grand piano at a ball in a spa house, her left side turned towards the viewer, twirling a small paper cocktail umbrella between her fingers and listening to the pianist.", "glittering chandelier light", R),
(3, ["8 · IV · b"], "6 · e", F, "wirft Blütenblätter", [LUI, CREOLE],
 "A white maxi dress with light blue flower tendrils, off-the-shoulder with separate puff sleeves, a gathered corset bodice and a wide flared long skirt in slightly shiny fabric.",
 "Standing among wedding guests outside a church and throwing a handful of petals into the air with her left arm stretched up, the inside of her forearm facing the viewer, following the petals with her eyes.", "radiant early-summer sunlight", B),
(3, ["8 · IV · c"], "6 · d", F, "springt von der niedrigen Mauer", [LOA, ROA, KLEMME],
 f"A sky-blue dress with white dots, spaghetti straps, a gathered bust section, a slim waist and a calf-length skirt with a high leg slit in light woven fabric, worn with {SNEAKER}.",
 "Hopping down from a low stone wall at a lakeside promenade on a summer evening, arms slightly out for balance, the skirt lifting in the air, her eyes on the landing spot.", "warm sunset light", B),
]
WEGGELASSEN = ["8 · V · a","8 · V · b"]
HINWEISE = [
"Dessous (Kapitel 8 · V, zwei Sets) haben keine Karte.",
"Im Kleiderschrank gibt es keine Sportkleidung, keine Bademode, keine Arbeitskleidung und keinen Rock.",
"Die beiden Bauchnabelpiercings kommen nicht vor, weil kein Outfit den Bauchnabel freilegt; die Stoffhose sitzt sehr hoch.",
"Die Haarlänge folgt dem Vollprofil (schulterlang), die Frisuren geben nur die Form vor.",
"Schriftzüge, Logos und alles, was in der jeweiligen Haltung verdeckt ist, stehen nicht in den Prompts.",
]
