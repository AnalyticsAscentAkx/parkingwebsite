"""String tables for the four site languages. English is the source; the other
three are written for a driver, not translated word for word. Keys are shared
across languages so a template can call S[lang][key]."""

LANGS = ["en", "nl", "de", "fr"]
PREFIX = {"en": "", "nl": "/nl", "de": "/de", "fr": "/fr"}
CITY_NAME = {  # display names where they differ from English
    "nl": {"The Hague": "Den Haag"}, "de": {"The Hague": "Den Haag"}, "fr": {"The Hague": "La Haye"}, "en": {},
}
CITY_SLUG_WORD = {"nl": "parkeren", "de": "parken", "fr": "stationnement"}   # /nl/parkeren-amsterdam

# The market a page is about, which is not the language it is written in: a
# German page about Antwerp is de + be. Until a second country ships, every
# city is Dutch and the url stays flat, which keeps the indexed urls stable.
# Adding a country then means passing country= here, not reworking the site.
HOME_COUNTRY = "nl"
COUNTRY_SLUG = {                      # market -> path segment, per language
    "be": {"en": "belgium", "nl": "belgie", "de": "belgien", "fr": "belgique"},
    "de": {"en": "germany", "nl": "duitsland", "de": "deutschland", "fr": "allemagne"},
    "fr": {"en": "france", "nl": "frankrijk", "de": "frankreich", "fr": "france"},
    "at": {"en": "austria", "nl": "oostenrijk", "de": "oesterreich", "fr": "autriche"},
    "ch": {"en": "switzerland", "nl": "zwitserland", "de": "schweiz", "fr": "suisse"},
    "it": {"en": "italy", "nl": "italie", "de": "italien", "fr": "italie"},
}

def city_name(lang, en_name): return CITY_NAME.get(lang, {}).get(en_name, en_name)

def city_url(lang, slug, country=HOME_COUNTRY):
    """Url of a city page. The home market keeps the flat url it is indexed
    under; every other market gets its own segment so the two never collide."""
    if country == HOME_COUNTRY:
        return f"/{slug}" if lang == "en" else f"{PREFIX[lang]}/{CITY_SLUG_WORD[lang]}-{slug}"
    seg = COUNTRY_SLUG[country][lang]
    return f"/{seg}/{slug}" if lang == "en" else f"{PREFIX[lang]}/{seg}/{slug}"
def garage_url(lang, slug): return f"{PREFIX[lang]}/garage/{slug}"

def money(lang, v):
    """German and French put the symbol after the amount (DIN 5008 / French
    convention). Writing "€8,05" on a German page next to hand-written
    "82,00 €" in the same paragraph is the clearest machine-translation tell
    there is, and both appeared on every city page."""
    if v is None: return "n/a"
    s = f"{v:,.2f}"
    if lang == "en": return "€" + s
    s = s.replace(",", "X").replace(".", ",").replace("X", ".")
    return s + "\u00a0€" if lang in ("de", "fr") else "€" + s

def num(lang, v):
    if v is None: return "n/a"
    s = f"{v:,}"
    if lang == "en": return s
    return s.replace(",", ".") if lang != "fr" else s.replace(",", " ")

def date_local(lang, iso):
    """ISO dates read as a machine stamp in German, Dutch and French prose."""
    try: y, m, d = iso.split("-")
    except Exception: return iso
    if lang == "en": return iso
    return f"{int(d):02d}.{int(m):02d}.{y}" if lang in ("de", "nl") else f"{int(d):02d}/{int(m):02d}/{y}"


def pct(lang, v, d=0):
    s = f"{v:.{d}f}%"
    if lang == "en": return s
    s = s.replace(".", ",")
    return s.replace("%", "\u00a0%") if lang in ("de", "fr") else s

S = {
"en": dict(
  lang_name="English", site="Charge + Park", tagline="The Netherlands",
  home="Home", parking_in="Parking {city}", garage_dir="Garage directory",
  g_title="{name}, {city}: Parking Rates & Info {year}",
  g_suffix=", {city}: parking rates {year}",
  # 2026-11-30: NL price-first titles took /nl/garage/ CTR 0.37% -> 0.59% while
  # EN/DE/FR (unchanged) fell; same pattern rolled out here.
  g_suffix_paid=" {city}: {h1} per hour, rates {year}",
  g_suffix_flat=" {city}: {day} per day, rates {year}",
  g_suffix_none=": parking {city}",
  g_desc_paid="Parking at {name} in {city} costs {h1} for 1 hour, {h3} for 3 hours and {day} for 24 hours (official {year} drive-in tariff). Rank, alternatives and charging nearby.",
  g_desc_free="{name} in {city} is free to use according to the national parking register. Details, alternatives and charging nearby.",
  g_desc_none="{name} is a registered parking facility in {city}; its operator publishes no tariff in the national register. Nearby priced alternatives and charging.",
  g_sub_pr="P+R site in {city} · listed in the national parking register", g_sub_garage="Parking facility in {city} · listed in the national parking register",
  btn_directions="Directions", btn_compare="Compare nearby", btn_guide="{city} parking guide", btn_operator="Operator website", btn_charge="Charge here: {n} EV point(s)", btn_phone="Send to my phone",
  qr_hint="Scan with your phone camera to open this garage with directions.",
  h_rates="Parking rates", h_facts="Facility details", h_hours="Paid hours and tariff windows", h_compare="How {name} compares in {city}", h_nearby="Nearby alternatives", h_faq="Questions",
  price_paid="Parking at {name} in {city} costs {h1} for 1 hour, {h3} for 3 hours and {day} for 24 hours (official {year} drive-in tariff).",
  price_free="{name} in {city} is free to use according to the national parking register.",
  price_none="{name} is a registered parking facility in {city}; its operator does not publish tariffs in the national parking register. Check signage on arrival.",
  th_stay="Stay", th_tariff="Official tariff", th_eff="Effective per hour", r_1h="1 hour", r_3h="3 hours", r_24h="24 hours",
  tariff_note="Drive-in rates computed from the national parking register (NPR) tariff table for a weekday stay. Operators may offer cheaper pre-booked online rates or apply day caps not encoded in the register.",
  free_badge="Free parking", free_note="the national register lists a €0.00 tariff for this facility.", none_badge="Tariff not published", none_note="this operator does not publish rates in the national register. Check signage on arrival, or compare nearby garages below.",
  calc_h="Cost calculator", calc_dur="Stay duration", calc_est="Estimated cost",
  f_capacity="Capacity", f_spaces="{n} spaces", f_ev="EV charging points", f_none="none listed", f_height="Max vehicle height", f_exit="Leaving", f_exit_any="Any time", f_exit_no="Only while open", f_entry="Entry hours", f_year="Open all year", f_year_no="Closed part of the year", b_locked="You cannot collect the car outside opening hours", access_note="Opening behaviour from the national parking register. The sign at the barrier is what counts.", f_type="Type", f_type_pr="P+R (park and ride)", f_type_garage="Parking garage / lot", f_coords="Coordinates", f_code="NPR area code",
  th_garage="Garage", th_distance="Distance", th_rate="Rate",
  c_lead="At {h1} for the first hour, {name} ranks {rank} of {n} priced garages in {city}, which makes it {pos} in the city. The {city} median is {medh} per hour and {medd} per 24 hours, so this garage is {relh} and {reld} (ranked {rankd} of {n} on the day rate).",
  pos_cheapest="one of the cheapest options", pos_cheaper="cheaper than most", pos_mid="mid-priced", pos_dear="one of the more expensive options",
  rel_same="in line with the median for {what}", rel_above="{p}% above the median for {what}", rel_below="{p}% below the median for {what}", what_hour="an hour", what_day="a full day",
  th_median="{city} median", th_diff="Difference", same="same as median",
  typical="Typical weekday stays under the stepped tariff: {list}.", typical_item="{h} hours {v}",
  breakeven="The 24-hour rate equals about {n} hours at the first-hour price, so a long day here is {verdict}.", be_good="good value", be_ok="priced like the hourly rate", be_bad="expensive; look at a P+R site instead",
  alt_saves='Cheapest alternative within 1 km: <a href="{url}">{alt}</a> at {m} m, {h1} per hour. Walking there saves {save} on a 3-hour stay.',
  alt_none='No priced garage within 1 km beats {name} on a 3-hour stay. The nearest, <a href="{url}">{alt}</a> at {m} m, charges {h3} for 3 hours.',
  alt_isolated="There is no other priced garage within 1 km in the register, so {name} has little direct competition on price at this spot.",
  best="Best for", b_short="short stays: among the cheapest first-hour rates in {city}", b_day="full days: day rate {p}% under the city median", b_ev="EV drivers: {n} charging points on site", b_pr="park and ride: leave the car here and take public transport into the centre", b_big="busy days: {n} spaces, well above the {city} median of {med}", b_low="cars only: the {h} m height limit rules out most vans and roof boxes", b_typical="a typical {city} garage on price; compare the alternatives above before you commit", b_small="note: only {n} garages in {city} publish a tariff, so the city median is indicative",
  flat_lead="{name} is a flat-fee facility: the register lists {fee} whether you stay one hour or 24.", flat_cmp="Priced garages in {city} charge a median {medh} per hour and {medd} per 24 hours, so a whole day here costs {cmp} a single hour in a typical {city} garage.", flat_less="less than", flat_same="about the same as", flat_pr="Flat P+R fees usually require a public-transport ticket for the group and a same-day exit; check the signage.", flat_other="Flat fees usually come with a maximum stay; check the signage.", flat_best_pr="park and ride: leave the car here for a flat fee and take public transport into the centre", flat_best="full days at a flat fee",
  anom_lead="The register tariff for {name} ({h1} for the first hour, {day} for 24 hours) does not look like a normal hourly product; it is most likely a season, coach or event product, so we leave it out of the {city} comparison.",
  none_lead="The operator of {name} does not publish a tariff in the national register, which is the case for {k} of the {n} register-listed facilities in {city}.", none_cmp="Priced garages in {city} charge a median {medh} per hour and {medd} per 24 hours; treat that as your benchmark when you read the signage.",
  nearest_priced='The nearest garage with a published hourly tariff is <a href="{url}">{alt}</a> at {m} m, {h1} per hour and {day} per day.',
  free_lead="The register lists {name} at €0.00, one of {k} free facilities among the {n} register-listed garages and P+R sites in {city}.", free_cmp="A paid garage in {city} costs a median {medh} per hour and {medd} per day, so parking here and walking or taking transit in is the cheapest option in the city.", free_catch="Free registers often hide a catch: a public-transport ticket condition, a maximum stay, or a barrier that closes at night. Check signage on arrival.",
  see_index='See <a href="/parking-price-index#{slug}">{city} in the Netherlands Parking Price Index</a>.',
  hours_lead="Paid hours by weekday as encoded in the register for this facility. Outside these windows the register applies no tariff; the operator's own opening hours and barrier times may still apply.",
  th_day="Day", th_window="Paid window", th_first="First hour", th_dayrate="24 hours", d_mon="Monday", d_tue="Tuesday", d_wed="Wednesday", d_thu="Thursday", d_fri="Friday", d_sat="Saturday", d_sun="Sunday", allday="all day", notpaid="not paid",
  faq_q_cost="How much does parking cost at {name} in {city}?", faq_q_where="Where is {name} located?", faq_a_where="{name} is in {city}, Netherlands, at coordinates {lat}, {lng}.", faq_a_cap=" The facility has approximately {n} parking spaces.",
  faq_q_cheap="Is {name} cheap compared with other garages in {city}?", faq_a_cheap="{name} charges {h1} for the first hour, ranked {rank} of {n} priced garages in {city}. The city median is {medh} per hour and {medd} per 24 hours; this garage is {relh}.",
  faq_q_free="Is {name} really free?", faq_a_free="The national parking register lists a €0.00 tariff for {name} in {city}. Conditions such as a maximum stay or a transit-ticket requirement are not encoded in the register; check signage on arrival.",
  faq_q_flat="How much does a full day at {name} cost?", faq_a_flat="{name} in {city} charges a flat {fee} for any stay up to 24 hours according to the national parking register.",
  faq_q_near="What do garages near {name} charge?",
  source="Source: the national parking register (NPR), CC0 open data · Register snapshot {snap} · Found an error? <a href=\"/about#contact\">Let us know</a>.",
  other_langs="This page in other languages",
),
"nl": dict(
  lang_name="Nederlands", site="Charge + Park", tagline="Nederland",
  home="Home", parking_in="Parkeren {city}", garage_dir="Garage-overzicht",
  g_title="{name}, {city}: parkeertarieven en info {year}",
  g_suffix=", {city}: parkeertarieven {year}",
  # 2026-11-09: 7,167 impressions and 23 clicks in 28 days at position ~10.
  # The searches say "kosten"; the price goes in the title. The other
  # languages keep the old suffix as the control.
  g_suffix_paid=" {city}: {h1} per uur, kosten {year}",
  g_suffix_flat=" {city}: {day} per dag, kosten {year}",
  g_suffix_none=": parkeren {city}",   # short, so long names are not clipped mid-word
  g_desc_paid="Parkeren bij {name} in {city} kost {h1} per uur, {h3} voor 3 uur en {day} voor 24 uur volgens het nationaal parkeerregister ({year}). Ligging, alternatieven en laden in de buurt.",
  # amsterdam.nl, checked 2026-10-05 (data/tariff-overrides.json)
  g_desc_pr_ams="{name} kost {day} per 24 uur als u na 10:00 inrijdt, €13,00 ervoor. Alleen met in- en uitchecken in het OV op een OV-chipkaart of GVB-kaart. Ligging en laden in de buurt.",
  g_desc_free="{name} in {city} is volgens het nationaal parkeerregister gratis. Details, alternatieven en laden in de buurt.",
  g_desc_none="{name} in {city} staat in het nationaal parkeerregister, zonder gepubliceerd tarief. Betaalde alternatieven en laden in de buurt.",
  g_sub_pr="P+R-terrein in {city} · opgenomen in het nationaal parkeerregister", g_sub_garage="Parkeervoorziening in {city} · opgenomen in het nationaal parkeerregister",
  btn_directions="Routebeschrijving", btn_compare="Vergelijk in de buurt", btn_guide="Parkeergids {city}", btn_operator="Website exploitant", btn_charge="Hier laden: {n} laadpunt(en)", btn_phone="Naar mijn telefoon",
  qr_hint="Scan met de camera van je telefoon om deze garage met routebeschrijving te openen.",
  h_rates="Parkeertarieven", h_facts="Gegevens van de voorziening", h_hours="Betaalde uren en tariefvensters", h_compare="Zo verhoudt {name} zich tot {city}", h_nearby="Alternatieven in de buurt", h_faq="Vragen",
  price_paid="Parkeren bij {name} in {city} kost {h1} voor 1 uur, {h3} voor 3 uur en {day} per 24 uur (officieel dagtarief {year} uit het nationaal parkeerregister).",
  price_free="{name} in {city} is volgens het nationaal parkeerregister gratis.",
  price_none="{name} is een geregistreerde parkeervoorziening in {city}; de exploitant publiceert geen tarief in het nationaal parkeerregister. Kijk op de borden bij aankomst.",
  th_stay="Parkeerduur", th_tariff="Officieel tarief", th_eff="Effectief per uur", r_1h="1 uur", r_3h="3 uur", r_24h="24 uur",
  tariff_note="Dagtarieven berekend uit de tarieftabel van het nationaal parkeerregister (NPR) voor een doordeweekse dag. Exploitanten kunnen online goedkopere vooruitboekingen aanbieden of dagmaxima hanteren die niet in het register staan.",
  free_badge="Gratis parkeren", free_note="het nationaal register vermeldt een tarief van €0,00 voor deze voorziening.", none_badge="Tarief niet gepubliceerd", none_note="deze exploitant publiceert geen tarieven in het nationaal register. Kijk op de borden bij aankomst of vergelijk de garages hieronder.",
  calc_h="Kostenberekening", calc_dur="Parkeerduur", calc_est="Geschatte kosten",
  f_capacity="Capaciteit", f_spaces="{n} plaatsen", f_ev="Laadpunten", f_none="geen vermeld", f_height="Maximale voertuighoogte", f_exit="Uitrijden", f_exit_any="Altijd mogelijk", f_exit_no="Alleen tijdens openingstijden", f_entry="Inrijtijden", f_year="Hele jaar open", f_year_no="Deel van het jaar gesloten", b_locked="Buiten openingstijden kun je de auto niet ophalen", access_note="Openingsgegevens uit het nationale parkeerregister. Het bord bij de slagboom is bepalend.", f_type="Soort", f_type_pr="P+R (park and ride)", f_type_garage="Parkeergarage / terrein", f_coords="Coördinaten", f_code="NPR-gebiedscode",
  th_garage="Garage", th_distance="Afstand", th_rate="Tarief",
  c_lead="Met {h1} voor het eerste uur staat {name} op plek {rank} van {n} betaalde garages in {city}, en is daarmee {pos} in de stad. De mediaan in {city} is {medh} per uur en {medd} per 24 uur; deze garage zit {relh} en {reld} (plek {rankd} van {n} op het dagtarief).",
  pos_cheapest="een van de goedkoopste opties", pos_cheaper="goedkoper dan de meeste", pos_mid="gemiddeld geprijsd", pos_dear="een van de duurdere opties",
  rel_same="op de mediaan voor {what}", rel_above="{p}% boven de mediaan voor {what}", rel_below="{p}% onder de mediaan voor {what}", what_hour="een uur", what_day="een hele dag",
  th_median="Mediaan {city}", th_diff="Verschil", same="gelijk aan mediaan",
  typical="Gebruikelijke doordeweekse parkeerduur volgens het staffeltarief: {list}.", typical_item="{h} uur {v}",
  breakeven="Het 24-uurstarief staat gelijk aan ongeveer {n} uur tegen het eerste-uurtarief; een lange dag is hier dus {verdict}.", be_good="voordelig", be_ok="ongeveer het uurtarief", be_bad="duur; kijk liever naar een P+R",
  alt_saves='Goedkoopste alternatief binnen 1 km: <a href="{url}">{alt}</a> op {m} m, {h1} per uur. Daarheen lopen scheelt {save} bij 3 uur parkeren.',
  alt_none='Geen betaalde garage binnen 1 km verslaat {name} bij 3 uur parkeren. De dichtstbijzijnde, <a href="{url}">{alt}</a> op {m} m, rekent {h3} voor 3 uur.',
  alt_isolated="Er staat geen andere betaalde garage binnen 1 km in het register, dus {name} heeft hier weinig directe concurrentie op prijs.",
  best="Geschikt voor", b_short="kort parkeren: een van de laagste eerste-uurtarieven in {city}", b_day="hele dagen: dagtarief {p}% onder de stadsmediaan", b_ev="EV-rijders: {n} laadpunten ter plaatse", b_pr="park and ride: auto hier laten staan en met het ov naar het centrum", b_big="drukke dagen: {n} plaatsen, ruim boven de mediaan van {med} in {city}", b_low="alleen auto's: de hoogtelimiet van {h} m sluit de meeste bussen en dakkoffers uit", b_typical="een gemiddelde garage in {city} qua prijs; vergelijk eerst de alternatieven hierboven", b_small="let op: slechts {n} garages in {city} publiceren een tarief, de stadsmediaan is dus indicatief",
  flat_lead="{name} heeft een vast tarief: het register vermeldt {fee}, of je nu een uur of 24 uur blijft.", flat_cmp="Betaalde garages in {city} rekenen mediaan {medh} per uur en {medd} per 24 uur; een hele dag hier kost dus {cmp} één uur in een gemiddelde garage in {city}.", flat_less="minder dan", flat_same="ongeveer evenveel als", flat_pr="Bij P+R-vaste tarieven geldt meestal een ov-voorwaarde en dezelfde dag uitrijden; zie de borden.", flat_other="Bij vaste tarieven geldt meestal een maximale parkeerduur; zie de borden.", flat_best_pr="park and ride: auto hier laten staan voor een vast bedrag en met het ov naar het centrum", flat_best="hele dagen tegen een vast tarief",
  anom_lead="Het registertarief van {name} ({h1} voor het eerste uur, {day} per 24 uur) lijkt geen gewoon uurtarief; waarschijnlijk een seizoen-, touringcar- of evenemententarief, daarom laten we het buiten de vergelijking voor {city}.",
  none_lead="De exploitant van {name} publiceert geen tarief in het nationaal register, zoals bij {k} van de {n} geregistreerde voorzieningen in {city}.", none_cmp="Betaalde garages in {city} rekenen mediaan {medh} per uur en {medd} per 24 uur; houd dat als maatstaf bij het lezen van de borden.",
  nearest_priced='De dichtstbijzijnde garage met een gepubliceerd uurtarief is <a href="{url}">{alt}</a> op {m} m, {h1} per uur en {day} per dag.',
  free_lead="Het register vermeldt {name} met €0,00, een van {k} gratis voorzieningen onder de {n} geregistreerde garages en P+R-terreinen in {city}.", free_cmp="Een betaalde garage in {city} kost mediaan {medh} per uur en {medd} per dag; hier parkeren en lopen of met het ov verder is dus de goedkoopste optie in de stad.", free_catch="Gratis staat vaak niet zonder voorwaarde: een ov-kaartje, een maximale parkeerduur of een slagboom die 's nachts dichtgaat. Kijk op de borden.",
  see_index='Zie <a href="/parking-price-index#{slug}">{city} in de Netherlands Parking Price Index</a>.',
  hours_lead="Betaalde uren per weekdag zoals vastgelegd in het register voor deze voorziening. Buiten deze vensters past het register geen tarief toe; openingstijden en slagboomtijden van de exploitant kunnen wel gelden.",
  th_day="Dag", th_window="Betaald venster", th_first="Eerste uur", th_dayrate="24 uur", d_mon="Maandag", d_tue="Dinsdag", d_wed="Woensdag", d_thu="Donderdag", d_fri="Vrijdag", d_sat="Zaterdag", d_sun="Zondag", allday="hele dag", notpaid="niet betaald",
  faq_q_cost="Wat kost parkeren bij {name} in {city}?", faq_q_where="Waar ligt {name}?", faq_a_where="{name} ligt in {city}, op coördinaten {lat}, {lng}.", faq_a_cap=" De voorziening heeft ongeveer {n} parkeerplaatsen.",
  faq_q_cheap="Is {name} goedkoop vergeleken met andere garages in {city}?", faq_a_cheap="{name} rekent {h1} voor het eerste uur, plek {rank} van {n} betaalde garages in {city}. De stadsmediaan is {medh} per uur en {medd} per 24 uur; deze garage zit {relh}.",
  faq_q_free="Is {name} echt gratis?", faq_a_free="Het nationaal parkeerregister vermeldt een tarief van €0,00 voor {name} in {city}. Voorwaarden zoals een maximale parkeerduur of ov-kaartje staan niet in het register; kijk op de borden.",
  faq_q_flat="Wat kost een hele dag bij {name}?", faq_a_flat="{name} in {city} rekent een vast tarief van {fee} voor elke parkeerduur tot 24 uur volgens het nationaal parkeerregister.",
  faq_q_near="Wat rekenen garages in de buurt van {name}?",
  source="Bron: het nationaal parkeerregister (NPR), CC0 open data · Registerstand {snap} · Fout gezien? <a href=\"/about#contact\">Laat het weten</a>.",
  other_langs="Deze pagina in andere talen",
),
"de": dict(
  lang_name="Deutsch", site="Charge + Park", tagline="Niederlande",
  home="Start", parking_in="Parken {city}", garage_dir="Parkhaus-Verzeichnis",
  g_title="{name}, {city}: Parkgebühren und Infos {year}",
  g_suffix=", {city}: Parkgebühren {year}",
  g_suffix_paid=" {city}: {h1} pro Stunde, Preise {year}",
  g_suffix_flat=" {city}: {day} pro Tag, Preise {year}",
  g_suffix_none=": Parken {city}",
  g_desc_paid="Parken bei {name} in {city} kostet {h1} für 1 Stunde, {h3} für 3 Stunden und {day} für 24 Stunden (offizieller Tarif {year}). Rang in der Stadt, Alternativen und Laden in der Nähe.",
  g_desc_free="{name} in {city} ist laut nationalem Parkregister kostenlos. Details, Alternativen und Laden in der Nähe.",
  g_desc_none="{name} ist eine registrierte Parkeinrichtung in {city}; der Betreiber veröffentlicht keinen Tarif im nationalen Parkregister. Bezahlte Alternativen und Laden in der Nähe.",
  g_sub_pr="P+R-Platz in {city} · im nationalen Parkregister geführt", g_sub_garage="Parkeinrichtung in {city} · im nationalen Parkregister geführt",
  btn_directions="Route", btn_compare="In der Nähe vergleichen", btn_guide="Parkführer {city}", btn_operator="Website des Betreibers", btn_charge="Hier laden: {n} Ladepunkt(e)", btn_phone="Aufs Handy schicken",
  qr_hint="Mit der Handykamera scannen, um dieses Parkhaus mit Route zu öffnen.",
  h_rates="Parkgebühren", h_facts="Angaben zur Einrichtung", h_hours="Gebührenpflichtige Zeiten", h_compare="So steht {name} in {city} da", h_nearby="Alternativen in der Nähe", h_faq="Fragen",
  price_paid="Parken bei {name} in {city} kostet {h1} für 1 Stunde, {h3} für 3 Stunden und {day} für 24 Stunden (offizieller Tarif {year} aus dem nationalen Parkregister).",
  price_free="{name} in {city} ist laut nationalem Parkregister kostenlos.",
  price_none="{name} ist eine registrierte Parkeinrichtung in {city}; der Betreiber veröffentlicht keine Tarife im nationalen Parkregister. Beschilderung vor Ort beachten.",
  th_stay="Parkdauer", th_tariff="Offizieller Tarif", th_eff="Effektiv pro Stunde", r_1h="1 Stunde", r_3h="3 Stunden", r_24h="24 Stunden",
  tariff_note="Tarife aus der Gebührentabelle des nationalen Parkregisters (NPR) für einen Wochentag berechnet. Betreiber bieten online oft günstigere Vorausbuchungen oder Tageshöchstsätze an, die nicht im Register stehen.",
  free_badge="Kostenlos parken", free_note="das nationale Register führt für diese Einrichtung einen Tarif von 0,00 €.", none_badge="Kein Tarif veröffentlicht", none_note="dieser Betreiber veröffentlicht keine Tarife im nationalen Register. Beschilderung beachten oder die Parkhäuser unten vergleichen.",
  calc_h="Kostenrechner", calc_dur="Parkdauer", calc_est="Geschätzte Kosten",
  f_capacity="Stellplätze", f_spaces="{n} Plätze", f_ev="Ladepunkte", f_none="keine angegeben", f_height="Maximale Fahrzeughöhe", f_exit="Ausfahrt", f_exit_any="Jederzeit möglich", f_exit_no="Nur während der Öffnungszeiten", f_entry="Einfahrtszeiten", f_year="Ganzjährig geöffnet", f_year_no="Zeitweise geschlossen", b_locked="Außerhalb der Öffnungszeiten kommen Sie nicht an das Auto", access_note="Öffnungsdaten aus dem nationalen Parkregister. Maßgeblich ist das Schild an der Schranke.", f_type="Art", f_type_pr="P+R (Park and Ride)", f_type_garage="Parkhaus / Parkplatz", f_coords="Koordinaten", f_code="NPR-Gebietscode",
  th_garage="Parkhaus", th_distance="Entfernung", th_rate="Tarif",
  c_lead="Mit {h1} für die erste Stunde liegt {name} auf Platz {rank} von {n} bezahlten Parkhäusern in {city} und ist damit {pos} der Stadt. Der Median in {city} beträgt {medh} pro Stunde und {medd} pro 24 Stunden; dieses Parkhaus liegt {relh} und {reld} (Platz {rankd} von {n} beim Tagestarif).",
  pos_cheapest="eine der günstigsten Optionen", pos_cheaper="günstiger als die meisten", pos_mid="im mittleren Preisbereich", pos_dear="eine der teureren Optionen",
  rel_same="auf dem Median für {what}", rel_above="{p}% über dem Median für {what}", rel_below="{p}% unter dem Median für {what}", what_hour="eine Stunde", what_day="einen ganzen Tag",
  th_median="Median {city}", th_diff="Differenz", same="wie der Median",
  typical="Übliche Parkdauern an Wochentagen nach dem Staffeltarif: {list}.", typical_item="{h} Stunden {v}",
  breakeven="Der 24-Stunden-Tarif entspricht etwa {n} Stunden zum Erststundenpreis; ein langer Tag ist hier also {verdict}.", be_good="günstig", be_ok="etwa zum Stundentarif", be_bad="teuer; besser einen P+R-Platz wählen",
  alt_saves='Günstigste Alternative im Umkreis von 1 km: <a href="{url}">{alt}</a> in {m} m, {h1} pro Stunde. Der Fußweg spart {save} bei 3 Stunden.',
  alt_none='Kein bezahltes Parkhaus im Umkreis von 1 km schlägt {name} bei 3 Stunden. Das nächste, <a href="{url}">{alt}</a> in {m} m, verlangt {h3} für 3 Stunden.',
  alt_isolated="Im Register steht kein weiteres bezahltes Parkhaus im Umkreis von 1 km; {name} hat hier also kaum direkte Preiskonkurrenz.",
  best="Geeignet für", b_short="Kurzparken: einer der niedrigsten Erststundentarife in {city}", b_day="ganze Tage: Tagestarif {p}% unter dem Stadtmedian", b_ev="E-Autos: {n} Ladepunkte vor Ort", b_pr="Park and Ride: Auto hier abstellen und mit dem Nahverkehr ins Zentrum", b_big="volle Tage: {n} Plätze, deutlich über dem Median von {med} in {city}", b_low="nur Pkw: die Höhenbegrenzung von {h} m schließt die meisten Transporter und Dachboxen aus", b_typical="ein preislich durchschnittliches Parkhaus in {city}; vorher die Alternativen oben vergleichen", b_small="Hinweis: nur {n} Parkhäuser in {city} veröffentlichen einen Tarif, der Stadtmedian ist daher ein Richtwert",
  flat_lead="{name} hat einen Pauschaltarif: das Register führt {fee}, egal ob eine Stunde oder 24.", flat_cmp="Bezahlte Parkhäuser in {city} verlangen im Median {medh} pro Stunde und {medd} pro 24 Stunden; ein ganzer Tag hier kostet also {cmp} eine einzige Stunde in einem typischen Parkhaus in {city}.", flat_less="weniger als", flat_same="etwa so viel wie", flat_pr="P+R-Pauschalen setzen meist ein Nahverkehrsticket und die Ausfahrt am selben Tag voraus; Beschilderung beachten.", flat_other="Pauschaltarife haben meist eine Höchstparkdauer; Beschilderung beachten.", flat_best_pr="Park and Ride: Auto zum Pauschalpreis abstellen und mit dem Nahverkehr ins Zentrum", flat_best="ganze Tage zum Pauschalpreis",
  anom_lead="Der Registertarif für {name} ({h1} für die erste Stunde, {day} für 24 Stunden) sieht nicht wie ein normaler Stundentarif aus; vermutlich ein Saison-, Reisebus- oder Veranstaltungstarif, daher bleibt er im Vergleich für {city} außen vor.",
  none_lead="Der Betreiber von {name} veröffentlicht keinen Tarif im nationalen Register, wie bei {k} der {n} registrierten Einrichtungen in {city}.", none_cmp="Bezahlte Parkhäuser in {city} verlangen im Median {medh} pro Stunde und {medd} pro 24 Stunden; das ist Ihr Maßstab beim Lesen der Beschilderung.",
  nearest_priced='Das nächste Parkhaus mit veröffentlichtem Stundentarif ist <a href="{url}">{alt}</a> in {m} m, {h1} pro Stunde und {day} pro Tag.',
  free_lead="Das Register führt {name} mit 0,00 €, eine von {k} kostenlosen Einrichtungen unter den {n} registrierten Parkhäusern und P+R-Plätzen in {city}.", free_cmp="Ein bezahltes Parkhaus in {city} kostet im Median {medh} pro Stunde und {medd} pro Tag; hier parken und zu Fuß oder mit dem Nahverkehr weiter ist also die günstigste Option der Stadt.", free_catch="Kostenlos hat oft einen Haken: ein Nahverkehrsticket als Bedingung, eine Höchstparkdauer oder eine Schranke, die nachts schließt. Beschilderung beachten.",
  see_index='Siehe <a href="/parking-price-index#{slug}">{city} im Netherlands Parking Price Index</a>.',
  hours_lead="Gebührenpflichtige Zeiten je Wochentag, wie im Register für diese Einrichtung hinterlegt. Außerhalb dieser Fenster gilt laut Register kein Tarif; Öffnungs- und Schrankenzeiten des Betreibers können trotzdem gelten.",
  th_day="Tag", th_window="Gebührenpflichtig", th_first="Erste Stunde", th_dayrate="24 Stunden", d_mon="Montag", d_tue="Dienstag", d_wed="Mittwoch", d_thu="Donnerstag", d_fri="Freitag", d_sat="Samstag", d_sun="Sonntag", allday="ganztägig", notpaid="gebührenfrei",
  faq_q_cost="Was kostet Parken bei {name} in {city}?", faq_q_where="Wo liegt {name}?", faq_a_where="{name} liegt in {city}, Niederlande, bei den Koordinaten {lat}, {lng}.", faq_a_cap=" Die Einrichtung hat etwa {n} Stellplätze.",
  faq_q_cheap="Ist {name} im Vergleich zu anderen Parkhäusern in {city} günstig?", faq_a_cheap="{name} verlangt {h1} für die erste Stunde, Platz {rank} von {n} bezahlten Parkhäusern in {city}. Der Stadtmedian beträgt {medh} pro Stunde und {medd} pro 24 Stunden; dieses Parkhaus liegt {relh}.",
  faq_q_free="Ist {name} wirklich kostenlos?", faq_a_free="Das nationale Parkregister führt für {name} in {city} einen Tarif von 0,00 €. Bedingungen wie eine Höchstparkdauer oder ein Nahverkehrsticket stehen nicht im Register; Beschilderung beachten.",
  faq_q_flat="Was kostet ein ganzer Tag bei {name}?", faq_a_flat="{name} in {city} verlangt laut nationalem Parkregister pauschal {fee} für jede Parkdauer bis 24 Stunden.",
  faq_q_near="Was verlangen Parkhäuser in der Nähe von {name}?",
  source="Quelle: das nationale Parkregister (NPR), CC0 Open Data · Registerstand {snap} · Fehler gefunden? <a href=\"/about#contact\">Sagen Sie es uns</a>.",
  other_langs="Diese Seite in anderen Sprachen",
),
"fr": dict(
  lang_name="Français", site="Charge + Park", tagline="Pays-Bas",
  home="Accueil", parking_in="Stationnement {city}", garage_dir="Annuaire des parkings",
  g_title="{name}, {city} : tarifs de stationnement et infos {year}",
  g_suffix=", {city} : tarifs parking {year}",
  g_suffix_paid=" {city} : {h1} par heure, tarifs {year}",
  g_suffix_flat=" {city} : {day} par jour, tarifs {year}",
  g_suffix_none=" : stationnement {city}",
  g_desc_paid="Stationner au {name} à {city} coûte {h1} pour 1 heure, {h3} pour 3 heures et {day} pour 24 heures (tarif officiel {year}). Classement dans la ville, alternatives et recharge à proximité.",
  g_desc_free="{name} à {city} est gratuit selon le registre national du stationnement. Détails, alternatives et recharge à proximité.",
  g_desc_none="{name} est un parking enregistré à {city} ; l'exploitant ne publie aucun tarif dans le registre national. Alternatives payantes et recharge à proximité.",
  g_sub_pr="Parc relais (P+R) à {city} · inscrit au registre national du stationnement", g_sub_garage="Parking à {city} · inscrit au registre national du stationnement",
  btn_directions="Itinéraire", btn_compare="Comparer à proximité", btn_guide="Guide stationnement {city}", btn_operator="Site de l'exploitant", btn_charge="Recharger ici : {n} point(s) de charge", btn_phone="Envoyer sur mon téléphone",
  qr_hint="Scannez avec l'appareil photo de votre téléphone pour ouvrir ce parking avec l'itinéraire.",
  h_rates="Tarifs de stationnement", h_facts="Caractéristiques", h_hours="Heures payantes et plages tarifaires", h_compare="{name} comparé au reste de {city}", h_nearby="Alternatives à proximité", h_faq="Questions",
  price_paid="Stationner au {name} à {city} coûte {h1} pour 1 heure, {h3} pour 3 heures et {day} pour 24 heures (tarif officiel {year} du registre national du stationnement).",
  price_free="{name} à {city} est gratuit selon le registre national du stationnement.",
  price_none="{name} est un parking enregistré à {city} ; l'exploitant ne publie pas de tarif dans le registre national. Vérifiez la signalisation à l'arrivée.",
  th_stay="Durée", th_tariff="Tarif officiel", th_eff="Effectif par heure", r_1h="1 heure", r_3h="3 heures", r_24h="24 heures",
  tariff_note="Tarifs calculés à partir de la grille du registre national du stationnement (NPR) pour un jour de semaine. Les exploitants proposent souvent des réservations en ligne moins chères ou des plafonds journaliers absents du registre.",
  free_badge="Stationnement gratuit", free_note="le registre national indique un tarif de 0,00 € pour ce parking.", none_badge="Tarif non publié", none_note="cet exploitant ne publie pas ses tarifs dans le registre national. Vérifiez la signalisation ou comparez les parkings ci-dessous.",
  calc_h="Calcul du coût", calc_dur="Durée de stationnement", calc_est="Coût estimé",
  f_capacity="Capacité", f_spaces="{n} places", f_ev="Points de charge", f_none="aucun indiqué", f_height="Hauteur maximale", f_exit="Sortie", f_exit_any="À toute heure", f_exit_no="Seulement aux heures d'ouverture", f_entry="Heures d'entrée", f_year="Ouvert toute l'année", f_year_no="Fermé une partie de l'année", b_locked="Vous ne pouvez pas récupérer la voiture en dehors des heures d'ouverture", access_note="Données d'ouverture du registre national de stationnement. Le panneau à la barrière fait foi.", f_type="Type", f_type_pr="P+R (parc relais)", f_type_garage="Parking couvert / en surface", f_coords="Coordonnées", f_code="Code de zone NPR",
  th_garage="Parking", th_distance="Distance", th_rate="Tarif",
  c_lead="À {h1} la première heure, {name} se classe {rank} sur {n} parkings payants à {city}, ce qui en fait {pos} de la ville. La médiane à {city} est de {medh} par heure et {medd} par 24 heures ; ce parking est {relh} et {reld} ({rankd} sur {n} au tarif journalier).",
  pos_cheapest="l'une des options les moins chères", pos_cheaper="moins cher que la plupart", pos_mid="dans la moyenne", pos_dear="l'une des options les plus chères",
  rel_same="dans la médiane pour {what}", rel_above="{p}% au-dessus de la médiane pour {what}", rel_below="{p}% en dessous de la médiane pour {what}", what_hour="une heure", what_day="une journée entière",
  th_median="Médiane {city}", th_diff="Écart", same="égal à la médiane",
  typical="Durées habituelles en semaine selon le tarif par paliers : {list}.", typical_item="{h} heures {v}",
  breakeven="Le tarif 24 heures équivaut à environ {n} heures au prix de la première heure ; une longue journée ici est donc {verdict}.", be_good="avantageuse", be_ok="au prix de l'heure", be_bad="chère ; préférez un parc relais",
  alt_saves='Alternative la moins chère à moins de 1 km : <a href="{url}">{alt}</a> à {m} m, {h1} par heure. Y aller à pied économise {save} sur 3 heures.',
  alt_none='Aucun parking payant à moins de 1 km ne bat {name} sur 3 heures. Le plus proche, <a href="{url}">{alt}</a> à {m} m, demande {h3} pour 3 heures.',
  alt_isolated="Le registre ne recense aucun autre parking payant à moins de 1 km ; {name} a donc peu de concurrence directe sur le prix à cet endroit.",
  best="Idéal pour", b_short="les arrêts courts : l'un des tarifs de première heure les plus bas de {city}", b_day="la journée : tarif journalier {p}% sous la médiane de la ville", b_ev="les véhicules électriques : {n} points de charge sur place", b_pr="le parc relais : laisser la voiture ici et rejoindre le centre en transports", b_big="les jours d'affluence : {n} places, bien au-dessus de la médiane de {med} à {city}", b_low="les voitures uniquement : la hauteur limite de {h} m exclut la plupart des utilitaires et coffres de toit", b_typical="un parking au prix moyen pour {city} ; comparez d'abord les alternatives ci-dessus", b_small="note : seuls {n} parkings de {city} publient un tarif, la médiane est donc indicative",
  flat_lead="{name} applique un forfait : le registre indique {fee}, que vous restiez une heure ou 24.", flat_cmp="Les parkings payants de {city} demandent en médiane {medh} par heure et {medd} par 24 heures ; une journée entière ici coûte donc {cmp} une seule heure dans un parking typique de {city}.", flat_less="moins que", flat_same="à peu près autant que", flat_pr="Les forfaits P+R exigent généralement un titre de transport et une sortie le jour même ; voir la signalisation.", flat_other="Les forfaits s'accompagnent généralement d'une durée maximale ; voir la signalisation.", flat_best_pr="le parc relais : laisser la voiture ici pour un forfait et rejoindre le centre en transports", flat_best="la journée entière au forfait",
  anom_lead="Le tarif du registre pour {name} ({h1} la première heure, {day} pour 24 heures) ne ressemble pas à un tarif horaire normal ; il s'agit sans doute d'un produit saisonnier, autocar ou événementiel, exclu de la comparaison pour {city}.",
  none_lead="L'exploitant de {name} ne publie aucun tarif dans le registre national, comme {k} des {n} parkings enregistrés à {city}.", none_cmp="Les parkings payants de {city} demandent en médiane {medh} par heure et {medd} par 24 heures ; prenez cela comme repère en lisant la signalisation.",
  nearest_priced='Le parking le plus proche avec un tarif horaire publié est <a href="{url}">{alt}</a> à {m} m, {h1} par heure et {day} par jour.',
  free_lead="Le registre indique {name} à 0,00 €, l'un des {k} parkings gratuits parmi les {n} parkings et parcs relais enregistrés à {city}.", free_cmp="Un parking payant à {city} coûte en médiane {medh} par heure et {medd} par jour ; se garer ici et continuer à pied ou en transports est donc l'option la moins chère de la ville.", free_catch="Le gratuit cache souvent une condition : un titre de transport, une durée maximale ou une barrière fermée la nuit. Vérifiez la signalisation.",
  see_index='Voir <a href="/parking-price-index#{slug}">{city} dans le Netherlands Parking Price Index</a>.',
  hours_lead="Heures payantes par jour de la semaine telles qu'enregistrées pour ce parking. En dehors de ces plages, le registre n'applique aucun tarif ; les horaires d'ouverture et de barrière de l'exploitant peuvent s'appliquer.",
  th_day="Jour", th_window="Plage payante", th_first="Première heure", th_dayrate="24 heures", d_mon="Lundi", d_tue="Mardi", d_wed="Mercredi", d_thu="Jeudi", d_fri="Vendredi", d_sat="Samedi", d_sun="Dimanche", allday="toute la journée", notpaid="gratuit",
  faq_q_cost="Combien coûte le stationnement au {name} à {city} ?", faq_q_where="Où se trouve {name} ?", faq_a_where="{name} se trouve à {city}, aux Pays-Bas, aux coordonnées {lat}, {lng}.", faq_a_cap=" Le parking compte environ {n} places.",
  faq_q_cheap="{name} est-il bon marché par rapport aux autres parkings de {city} ?", faq_a_cheap="{name} demande {h1} la première heure, {rank} sur {n} parkings payants à {city}. La médiane de la ville est de {medh} par heure et {medd} par 24 heures ; ce parking est {relh}.",
  faq_q_free="{name} est-il vraiment gratuit ?", faq_a_free="Le registre national du stationnement indique un tarif de 0,00 € pour {name} à {city}. Les conditions telles qu'une durée maximale ou un titre de transport ne figurent pas dans le registre ; vérifiez la signalisation.",
  faq_q_flat="Combien coûte une journée entière au {name} ?", faq_a_flat="{name} à {city} applique un forfait de {fee} pour toute durée jusqu'à 24 heures selon le registre national du stationnement.",
  faq_q_near="Que demandent les parkings proches de {name} ?",
  source="Source : le registre national du stationnement (NPR), données ouvertes CC0 · État du registre {snap} · Une erreur ? <a href=\"/about#contact\">Signalez-la</a>.",
  other_langs="Cette page dans d'autres langues",
),
}

# ---- chrome (nav + footer) labels: English source text -> localized. Keys use the HTML form (&amp;).
CHROME = {
"nl": {"Some links are partner links: we may earn a commission at no extra cost to you · Not affiliated with any municipality · ":"Sommige links zijn partnerlinks: wij kunnen een commissie ontvangen, zonder extra kosten voor jou · "+{"nl":"Niet verbonden aan een gemeente · ","de":"Unabhängig von jeder Gemeinde · ","fr":"Indépendant de toute commune · "}["nl"],"Price my stop":"Wat kost mijn stop","Charging":"Laden","Live":"Live","Charger map, priced with parking":"Laadpalenkaart, met parkeerprijs","Laadpalen per stad (NL)":"Laadpalen per stad","Storingen per exploitant (NL)":"Storingen per exploitant","Data &amp; guides":"Data &amp; gidsen","EV adoption by municipality":"Elektrische auto's per gemeente","EV parking rules":"Parkeerregels voor EV's","What charging costs":"Wat laden kost","Fast charging":"Snelladen","Open the map":"Open de kaart","Parking":"Parkeren","Find a space":"Een plek vinden","Garages &amp; P+R near an address":"Garages &amp; P+R bij een adres","Garage &amp; P+R map":"Kaart garages &amp; P+R","Street tariff map":"Straattarievenkaart","Garage directory":"Garage-overzicht","Price index 2026":"Prijsindex 2026","Save money":"Geld besparen","Free parking":"Gratis parkeren","Street parking &amp; blue zones":"Straatparkeren &amp; blauwe zones","Long-term parking":"Langparkeren","Parking tips":"Parkeertips","Schiphol parking":"Parkeren Schiphol","Know the rules":"Ken de regels","Fines &amp; appeals":"Boetes &amp; bezwaar","Parking apps":"Parkeerapps","Belgium":"België","Cities":"Steden","Major":"Grote steden","Other":"Overige","Stations":"Stations","All 14 cities compared":"Alle 14 steden vergeleken","About":"Over ons","Parking only":"Alleen parkeren","The Hague":"Den Haag","Schiphol Airport":"Schiphol","Stations &amp; site":"Stations &amp; site","Charger map":"Laadpalenkaart","EV adoption map":"Kaart elektrische auto's","Parking search":"Parkeerzoeker","Fines guide":"Boetegids","All 14 cities":"Alle 14 steden","Link to us":"Link naar ons","Privacy &amp; cookies":"Privacy &amp; cookies","Privacy":"Privacy","Privacy choices":"Privacykeuzes","Built &amp; maintained by ":"Gebouwd &amp; onderhouden door ","100% free, no sign-up. If it saved you money: ":"100% gratis, geen account. Heeft het je geld bespaard? ","support the project":"Steun het project","Not affiliated with any municipality · ":"Niet verbonden aan een gemeente · ","100% FREE &middot; NO SIGN-UP":"100% GRATIS &middot; GEEN ACCOUNT","The Netherlands":"Nederland","by Analytics Ascent":"door Analytics Ascent","Every public charger and every register-listed garage in the Netherlands, priced for your exact stop. Independent, free, built on open data.":"Elke publieke laadpaal en elke geregistreerde garage in Nederland, geprijsd voor jouw stop. Onafhankelijk, gratis, gebouwd op open data."},
"de": {"Some links are partner links: we may earn a commission at no extra cost to you · Not affiliated with any municipality · ":"Einige Links sind Partnerlinks: wir erhalten unter Umständen eine Provision, ohne Mehrkosten für Sie · "+{"nl":"Niet verbonden aan een gemeente · ","de":"Unabhängig von jeder Gemeinde · ","fr":"Indépendant de toute commune · "}["de"],"Price my stop":"Was kostet mein Stopp","Charging":"Laden","Live":"Live","Charger map, priced with parking":"Ladekarte mit Parkpreis","Laadpalen per stad (NL)":"Ladesäulen je Stadt (NL)","Storingen per exploitant (NL)":"Störungen je Betreiber (NL)","Data &amp; guides":"Daten &amp; Ratgeber","EV adoption by municipality":"E-Autos je Gemeinde","EV parking rules":"Parkregeln für E-Autos","What charging costs":"Was Laden kostet","Fast charging":"Schnellladen","Open the map":"Karte öffnen","Parking":"Parken","Find a space":"Platz finden","Garages &amp; P+R near an address":"Parkhäuser &amp; P+R nahe einer Adresse","Garage &amp; P+R map":"Karte Parkhäuser &amp; P+R","Street tariff map":"Straßentarif-Karte","Garage directory":"Parkhaus-Verzeichnis","Price index 2026":"Preisindex 2026","Save money":"Geld sparen","Free parking":"Kostenlos parken","Street parking &amp; blue zones":"Straßenparken &amp; blaue Zonen","Long-term parking":"Langzeitparken","Parking tips":"Parktipps","Schiphol parking":"Parken am Flughafen Schiphol","Know the rules":"Regeln kennen","Fines &amp; appeals":"Knöllchen &amp; Einspruch","Parking apps":"Park-Apps","Belgium":"Belgien","Cities":"Städte","Major":"Große Städte","Other":"Weitere","Stations":"Bahnhöfe","All 14 cities compared":"Alle 14 Städte im Vergleich","About":"Über uns","Parking only":"Nur parken","The Hague":"Den Haag","Schiphol Airport":"Flughafen Schiphol","Stations &amp; site":"Bahnhöfe &amp; Website","Charger map":"Ladekarte","EV adoption map":"Karte E-Autos","Parking search":"Parkplatzsuche","Fines guide":"Knöllchen-Ratgeber","All 14 cities":"Alle 14 Städte","Link to us":"Verlinken Sie uns","Privacy &amp; cookies":"Datenschutz &amp; Cookies","Privacy":"Datenschutz","Privacy choices":"Datenschutz-Einstellungen","Built &amp; maintained by ":"Erstellt &amp; gepflegt von ","100% free, no sign-up. If it saved you money: ":"100% kostenlos, ohne Anmeldung. Hat es Ihnen Geld gespart? ","support the project":"Projekt unterstützen","Not affiliated with any municipality · ":"Unabhängig von jeder Gemeinde · ","100% FREE &middot; NO SIGN-UP":"100% KOSTENLOS &middot; OHNE ANMELDUNG","The Netherlands":"Niederlande","by Analytics Ascent":"von Analytics Ascent","Every public charger and every register-listed garage in the Netherlands, priced for your exact stop. Independent, free, built on open data.":"Jede öffentliche Ladesäule und jedes registrierte Parkhaus in den Niederlanden, mit dem Preis für Ihren Stopp. Unabhängig, kostenlos, auf offenen Daten."},
"fr": {"Some links are partner links: we may earn a commission at no extra cost to you · Not affiliated with any municipality · ":"Certains liens sont des liens partenaires : nous pouvons percevoir une commission, sans coût supplémentaire pour vous · "+{"nl":"Niet verbonden aan een gemeente · ","de":"Unabhängig von jeder Gemeinde · ","fr":"Indépendant de toute commune · "}["fr"],"Price my stop":"Le prix de mon arrêt","Charging":"Recharge","Live":"En direct","Charger map, priced with parking":"Carte des bornes, avec le stationnement","Laadpalen per stad (NL)":"Bornes par ville (NL)","Storingen per exploitant (NL)":"Pannes par opérateur (NL)","Data &amp; guides":"Données &amp; guides","EV adoption by municipality":"Voitures électriques par commune","EV parking rules":"Règles de stationnement VE","What charging costs":"Le coût de la recharge","Fast charging":"Recharge rapide","Open the map":"Ouvrir la carte","Parking":"Stationnement","Find a space":"Trouver une place","Garages &amp; P+R near an address":"Parkings &amp; P+R près d'une adresse","Garage &amp; P+R map":"Carte des parkings &amp; P+R","Street tariff map":"Carte des tarifs de rue","Garage directory":"Annuaire des parkings","Price index 2026":"Indice des prix 2026","Save money":"Économiser","Free parking":"Stationnement gratuit","Street parking &amp; blue zones":"Stationnement en rue &amp; zones bleues","Long-term parking":"Longue durée","Parking tips":"Conseils","Schiphol parking":"Parking à Schiphol","Know the rules":"Connaître les règles","Fines &amp; appeals":"Amendes &amp; recours","Parking apps":"Applications","Belgium":"Belgique","Cities":"Villes","Major":"Grandes villes","Other":"Autres","Stations":"Gares","All 14 cities compared":"Les 14 villes comparées","About":"À propos","Parking only":"Stationnement seul","The Hague":"La Haye","Schiphol Airport":"Aéroport de Schiphol","Stations &amp; site":"Gares &amp; site","Charger map":"Carte des bornes","EV adoption map":"Carte des voitures électriques","Parking search":"Recherche de parking","Fines guide":"Guide des amendes","All 14 cities":"Les 14 villes","Link to us":"Faire un lien","Privacy &amp; cookies":"Confidentialité &amp; cookies","Privacy":"Confidentialité","Privacy choices":"Choix de confidentialité","Built &amp; maintained by ":"Conçu &amp; maintenu par ","100% free, no sign-up. If it saved you money: ":"100% gratuit, sans inscription. Cela vous a fait économiser ? ","support the project":"Soutenir le projet","Not affiliated with any municipality · ":"Indépendant de toute commune · ","100% FREE &middot; NO SIGN-UP":"100% GRATUIT &middot; SANS INSCRIPTION","The Netherlands":"Pays-Bas","by Analytics Ascent":"par Analytics Ascent","Every public charger and every register-listed garage in the Netherlands, priced for your exact stop. Independent, free, built on open data.":"Chaque borne publique et chaque parking enregistré aux Pays-Bas, au prix de votre arrêt. Indépendant, gratuit, bâti sur des données ouvertes."},
}
# localized page paths that replace the English href when the file exists
HREF = {
"nl": {"/garage/": "/nl/garage/", "/parking-fines": "/nl/parkeerboete", "/laadpalen#storingen": "/laadpalen#storingen"},
"de": {"/garage/": "/de/garage/", "/parking-fines": "/de/parkstrafe-niederlande", "/free-parking": "/de/kostenlos-parken-niederlande", "/parking-apps": "/de/park-apps-niederlande"},
"fr": {"/garage/": "/fr/garage/", "/parking-fines": "/fr/amende-stationnement-pays-bas", "/free-parking": "/fr/stationnement-gratuit-pays-bas", "/parking-apps": "/fr/applications-stationnement-pays-bas"},
}
