"""
"Do you come to <place>?" answered by RULE, never by a model or by word overlap.

WHAT IS A COMPANY FACT AND WHAT IS NOT
--------------------------------------
The company's facts come from the knowledge base (areas.ts, AreaSection.tsx,
AboutSection.tsx): its teams go to every town and city in Limpopo and, in Gauteng,
to Pretoria only. The towns the site names are read from there too.

The lists below are plain geography: which province a place is in, and older or
other names for the same town. They are what lets "every town in Limpopo" cover
Zebediela, which the site does not name, and lets Sandton get an honest no. They
are not a list of places anybody has been to. If a place is in neither, the reply
is the rule itself ("every town in Limpopo, and Pretoria") and the phone number.

Left out on purpose, because they are ordinary words or names in a question:
Springs, George, Welkom, Nigel, Alexandra, Nobody, Settlers, Radium.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from vocabulary import closest

LIMPOPO = """
    Pietersburg|Turfloop|Sovenga|Boyne|Moria|Dikgale|Ga-Dikgale|Ga-Mothapo|Ga-Mamabolo|
    Ga-Molepo|Ga-Maja|Ga-Chuene|Mothapo|Mentz|Moletjie|Ga-Moletjie|Ga-Matlala|Westenburg|
    Bendor|Flora Park|Nirvana|Dalmada|Mogaladi|Mogaladi Park|Mamotintane|Makotopong|
    Bochum|Dendron|Soekmekaar|Vivo|Blouberg|Molemole|Zebediela|Lebowa Kgomo|Chuniespoort|
    Mphahlele|Ga-Mphahlele|Mafefe|Lepelle-Nkumpi|
    Louis Trichardt|Makhado|Messina|Dzanani|Nzhelele|Siloam|Mutale|Tshilwavhusiku|Tshipise|
    Makwarela|Mukula|Levubu|Tshakhuma|Waterval|Bungeni|Hlanganani|Saselamani|Mhinga|
    Punda Maria|Mopane|Waterpoort|Buysdorp|Collins Chabane|Thulamela|Venda|
    Namakgale|Lulekani|Ba-Phalaborwa|Kgapane|Ga-Kgapane|Duiwelskloof|Ga-Modjadji|Bolobedu|
    Mooketsi|Senwamokgope|Sekgosese|Ga-Sekgopo|Politsi|Magoebaskloof|Lenyenye|Tickeyline|
    Ofcolaco|Trichardtsdal|The Oaks|Maruleng|Kampersrus|Letaba|Greater Letaba|Mopani|
    Potgietersrus|Mahwelereng|Mogalakwena|Bakenberg|Rebone|Marken|Baltimore|Tom Burke|
    Swartwater|Steilloopbrug|Ellisras|Onverwacht|Marapong|Nylstroom|Phagameng|Warmbaths|
    Warmbad|Bela Bela|Belabela|Naboomspruit|Mookgopong|Roedtan|Rooiberg|Leeupoort|
    Dwaalboom|Waterberg|
    Praktiseer|Driekop|Mecklenburg|Penge|Atok|Apel|Ga-Nkoana|Schoonoord|Ga-Masemola|
    Glen Cowie|Nebo|Monsterlus|Motetema|Tafelkop|Dennilton|Sekhukhune|Ga-Sekhukhune|
    Fetakgomo|Tubatse|Makhuduthamaga|Capricorn|Vhembe|Seshego Zone
"""

#: Pretoria under other names, or a part of it people name on its own. The site says
#: "Pretoria", not where its edge is, so these get "we work in Pretoria, phone to check".
PRETORIA_PARTS = """
    Tshwane|Mamelodi|Atteridgeville|Soshanguve|Mabopane|Ga-Rankuwa|Hammanskraal|Hatfield|
    Menlyn|Silverton|Montana Park|Wonderboom|Sunnyside|Arcadia|Garsfontein|Faerie Glen|
    Moreleta Park|Waterkloof|Brooklyn|Lynnwood|Akasia|Cullinan|Bronkhorstspruit|Rayton
"""

GAUTENG = """
    Johannesburg|Joburg|Jhb|Jozi|Joburg CBD|Sandton|Midrand|Centurion|Soweto|Randburg|
    Roodepoort|Boksburg|Benoni|Germiston|Kempton Park|Alberton|Edenvale|Ekurhuleni|Krugersdorp|
    Vereeniging|Vanderbijlpark|Vaal|Tembisa|Thembisa|Brakpan|Lenasia|Heidelberg|Fourways|
    Rosebank|Katlehong|Vosloorus|Thokoza|Daveyton|Tsakane|Randfontein|Westonaria|
    Carletonville|Orange Farm|Sebokeng|Diepsloot|Ivory Park|Bryanston|Meyerton|East Rand|
    West Rand|Honeydew|Bedfordview
"""

ELSEWHERE = """
    Durban|KwaZulu-Natal|KwaZulu Natal|KZN|Pietermaritzburg|Richards Bay|Newcastle|Umhlanga|
    Ladysmith|Cape Town|Western Cape|Stellenbosch|Paarl|Worcester|Bloemfontein|Free State|
    Bethlehem|Sasolburg|Kroonstad|Mpumalanga|Nelspruit|Mbombela|White River|Hazyview|
    Bushbuckridge|Acornhoek|Witbank|Emalahleni|Middelburg|Secunda|Ermelo|Standerton|Lydenburg|
    Mashishing|Sabie|Graskop|Dullstroom|Belfast|Siyabuswa|KwaMhlanga|Barberton|Komatipoort|
    Rustenburg|Brits|Mahikeng|Mafikeng|Klerksdorp|Potchefstroom|North West|Hartbeespoort|
    Sun City|Zeerust|Lichtenburg|Vryburg|Kimberley|Upington|Northern Cape|Eastern Cape|
    Port Elizabeth|Gqeberha|East London|Mthatha|Umtata|Queenstown|Botswana|Gaborone|Zimbabwe|
    Harare|Bulawayo|Mozambique|Maputo|Lesotho|Swaziland|Eswatini|Namibia
"""

YES, ASK, NO_GAUTENG, NO = "yes", "ask", "no_gauteng", "no"


@dataclass(frozen=True)
class Place:
    name: str
    verdict: str


def _names(block: str) -> list[str]:
    return [
        " ".join(n.split()) for n in block.replace("\n", " ").split("|") if n.strip()
    ]


def _key(name: str) -> str:
    return " ".join(re.findall(r"[a-z0-9]+", name.lower().replace("'", "")))


class Places:
    def __init__(self, site_towns: list[str]):
        table: dict[str, Place] = {}
        for block, verdict in (
            (ELSEWHERE, NO),
            (GAUTENG, NO_GAUTENG),
            (PRETORIA_PARTS, ASK),
            (LIMPOPO, YES),
        ):
            for name in _names(block):
                table[_key(name)] = Place(name, verdict)
        # The site's own towns last: what the site says always wins.
        for town in site_towns:
            # "Louis Trichardt (Makhado)" is one town with two names.
            for name in re.split(r"[()]", town):
                if name.strip():
                    table[_key(name)] = Place(name.strip(), YES)
        table["pretoria"] = Place("Pretoria", YES)
        table["pta"] = Place("Pretoria", YES)
        table["limpopo"] = Place("Limpopo", YES)
        table["gauteng"] = Place("Gauteng", NO_GAUTENG)
        self._table = table
        self._longest = max(len(k.split()) for k in table)
        self._single = sorted(k for k in table if " " not in k and len(k) >= 6)

    def find(self, text: str, known_words: frozenset[str] | set[str] = frozenset()):
        """(places named in `text`, the text with them removed).

        A slip in a one-word name of six letters or more is allowed for
        ("tzanen", "johanesburg") unless the word is one the service knows.
        """
        words = [
            (m.group(), _key(m.group()))
            for m in re.finditer(r"[\w'’]+", text.replace("-", " "))
        ]
        found: list[Place] = []
        rest: list[str] = []
        i = 0
        while i < len(words):
            for n in range(min(self._longest, len(words) - i), 0, -1):
                place = self._table.get(" ".join(k for _, k in words[i : i + n]))
                if place:
                    break
            else:
                n, place = 1, None
                key = words[i][1]
                if key not in known_words:
                    near = closest(key, self._single, min_len=6)
                    place = self._table[near] if near else None
            if place:
                if place not in found:
                    found.append(place)
            else:
                rest.append(words[i][0])
            i += n
        return found, " ".join(rest)


def _and(names: list[str]) -> str:
    return names[0] if len(names) == 1 else f"{', '.join(names[:-1])} and {names[-1]}"


def reply(found: list[Place], facts: dict, say_yes: bool) -> str:
    """The whole answer about these places, from the site's own area rule."""
    phone, base = facts["phone"], facts["base"].split(",")[0]
    everywhere, pretoria_only = facts["everywhere"], facts["pretoria_only"]
    yes = "Yes, we" if say_yes else "We"
    # "Giyani in Limpopo" is one place, not two.
    provinces = {"Limpopo", "Gauteng"}
    if any(p.name not in provinces for p in found):
        found = [p for p in found if p.name not in provinces]
    out: list[str] = []

    good = [p.name for p in found if p.verdict == YES]
    limpopo = [n for n in good if n != "Pretoria"]
    if limpopo == ["Limpopo"] and len(good) == 1:
        out.append(f"{'Yes. ' if say_yes else ''}{everywhere}")
    elif good:
        verb = "work in" if set(good) <= {base, "Limpopo", "Pretoria"} else "come to"
        out.append(f"{yes} {verb} {_and(good)}.")
        if limpopo == [base]:
            out.append(f"{base} is our base.")
        if limpopo:
            out.append(everywhere)

    asks = [p.name for p in found if p.verdict == ASK]
    if asks:
        out.append(
            f"{pretoria_only} Please phone us on {phone} to check that we come to "
            f"{_and(asks)}."
        )

    refused = [p for p in found if p.verdict in (NO, NO_GAUTENG)]
    if refused:
        names = [p.name for p in refused if p.name != "Gauteng"]
        gauteng = any(p.verdict == NO_GAUTENG for p in refused)
        rule = pretoria_only if gauteng else everywhere
        if rule not in " ".join(out):
            out.append(rule)
        if names:
            out.append(
                f"{_and(names)} {'is' if len(names) == 1 else 'are'} outside that area. "
                f"If you want to ask about a job there, phone us on {phone}."
            )
        else:
            out.append(f"If you are not sure about your address, phone us on {phone}.")
    return " ".join(out)
