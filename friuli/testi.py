"""Testi della dashboard.

I numeri sono calcolati dai dati. Le conclusioni sono scritte a mano, quindi `verifica` ferma il
programma se con dati nuovi una di esse non è più vera.
"""
import html
from collections import Counter

from .dati import PROVINCE, TIPI
from .rete import PERIODI, etichetta, legami_interni, province_visitate

TOTALE, PRIMA, COVID, DOPO = PERIODI[:4]
PIAZZA_UNITA, MIRAMARE = 602729, 246577


def it(x, decimali=1):
    """Formato italiano: 1234.5 -> '1.234,5'"""
    return f"{x:,.{decimali}f}".translate(str.maketrans(",.", ".,"))


def intero(x):
    return it(x, 0)


def verifica(condizione, conclusione):
    if not condizione:
        raise ValueError(f"i dati non confermano più «{conclusione}»: aggiorna testi.py")


def quota(righe, condizione):
    righe = list(righe)
    return 100 * sum(map(condizione, righe)) / len(righe) if righe else 0


class Riepilogo:
    """Scorciatoie per i numeri citati nei testi."""

    def __init__(self, recensioni, attrazioni, periodi):
        self.recensioni = recensioni
        self.attrazioni = attrazioni
        self.validi = [r for r in recensioni if r.nel_periodo]
        self.anni = Counter(r.anno for r in self.validi)
        self.mesi = Counter(r.mese for r in self.validi)
        self.rete = {p["etichetta"]: p for p in periodi}

    def periodo(self, estremi):
        return [r for r in self.validi if estremi[0] <= r.anno <= estremi[1]]

    def tipo(self, nome):
        return lambda r: self.attrazioni[r.attrazione].tipo == nome

    def provincia(self, nome):
        return lambda r: self.attrazioni[r.attrazione].provincia == nome

    def piu_attrazioni(self, anno):
        """Quota di chi ha recensito almeno due attrazioni. Solo anni singoli: più è lungo il periodo, più sale."""
        p = self.rete[str(anno)]
        return 100 * p["persone_con_piu"] / p["persone"]

    def prima_dopo(self, condizione):
        return quota(self.periodo(PRIMA), condizione), quota(self.periodo(DOPO), condizione)


def voto_medio(recensioni):
    return sum(r.voto for r in recensioni) / len(recensioni)


def risultati_friuli(s):
    """Risultati principali: (titolo, testo, nota, scheda, etichetta del link)."""
    a = s.anni
    mesi = {m: 100 * n / len(s.validi) for m, n in s.mesi.items()}
    per_peso = sorted(mesi, key=mesi.get)

    def agosto(condizione):
        return quota(filter(condizione, s.validi), lambda r: r.mese == 8)

    ago_tipo = {t: agosto(s.tipo(t)) for t in TIPI}
    ago_provincia = {p: agosto(s.provincia(p)) for p in PROVINCE[:4]}
    trieste, udine = s.prima_dopo(s.provincia("Trieste")), s.prima_dopo(s.provincia("Udine"))
    senza_simboli = [
        quota([r for r in s.periodo(p) if r.attrazione not in (PIAZZA_UNITA, MIRAMARE)], s.provincia("Trieste"))
        for p in (PRIMA, DOPO)]
    # Il 2023 è parziale: si confronta solo il primo semestre con lo stesso semestre degli altri anni.
    semestre = [quota([r for r in s.recensioni if r.anno in anni and r.mese <= 6], s.provincia("Trieste"))
                for anni in (range(PRIMA[0], PRIMA[1] + 1), [2023])]
    gusto, tour = s.prima_dopo(s.tipo("Enogastronomia e locali")), s.prima_dopo(s.tipo("Tour e trasporti"))
    luoghi_gusto = Counter(r.attrazione for r in s.periodo(DOPO) if s.tipo("Enogastronomia e locali")(r))
    voti = {t: voto_medio([r for r in s.recensioni if s.tipo(t)(r)]) for t in TIPI if t != "Altro"}
    migliore, peggiore = max(voti, key=voti.get), min(voti, key=voti.get)
    conteggi = province_visitate(s.rete[etichetta(*TOTALE)]["visite"], s.attrazioni)
    una, due, tre = (100 * n / sum(conteggi) for n in conteggi)

    verifica(max(a, key=a.get) == 2016 and a[2016] > a[2019] > a[2022], "le recensioni calano dal 2016")
    verifica(per_peso[-1] == 8 and mesi[8] > 1.5 * mesi[per_peso[-2]], "agosto è il picco")
    verifica(max(ago_tipo, key=ago_tipo.get) == "Mare e spiagge", "il mare è il più concentrato in agosto")
    verifica(min(ago_provincia, key=ago_provincia.get) == "Trieste"
             and max(ago_provincia, key=ago_provincia.get) == "Udine", "Trieste dipende meno da agosto")
    verifica(trieste[1] < trieste[0] - 5 and udine[1] > udine[0] + 5, "Trieste scende, Udine sale")
    verifica(senza_simboli[1] < senza_simboli[0] - 5, "Trieste scende anche senza i due simboli")
    verifica(trieste[1] < semestre[1] < semestre[0] - 5, "nel 2023 Trieste recupera solo in parte")
    verifica(gusto[1] > 1.5 * gusto[0] and tour[1] > 1.5 * tour[0], "crescono enogastronomia e tour")
    verifica(max(luoghi_gusto.values()) < 0.1 * luoghi_gusto.total(), "la crescita non dipende da un solo locale")
    verifica((migliore, peggiore) == ("Piazze e vie", "Eventi e cultura"), "voti migliori e peggiori")
    verifica(una > due + tre, "si resta in una provincia")
    verifica(s.piu_attrazioni(2016) > s.piu_attrazioni(2019) > s.piu_attrazioni(2022), "si combinano meno tappe")
    return [
        ("Le recensioni crescono fino al 2016, poi calano.",
         f"Da {intero(a[2016])} nel 2016 a {intero(a[2019])} nel 2019, {intero(a[2021])} nel 2021 "
         f"e {intero(a[2022])} nel 2022.",
         "Il calo inizia prima del Covid. Può dipendere da un minor uso di TripAdvisor: non dimostra che i "
         "turisti siano diminuiti.", "anni", "Vedi il trend annuale"),
        ("Una visita su cinque è in agosto.",
         f"Agosto vale il {it(mesi[8])}% (luglio: {it(mesi[7])}%). Il mese più debole è febbraio "
         f"({it(mesi[2])}%). Il picco è più forte al mare ({it(ago_tipo['Mare e spiagge'])}%).",
         f"Trieste è la provincia che dipende meno da agosto ({it(ago_provincia['Trieste'])}%), Udine quella "
         f"che ne dipende di più ({it(ago_provincia['Udine'])}%).", "stagioni", "Vedi la stagionalità"),
        ("Trieste perde peso.",
         "Tra il 2017-2019 e il 2022 Trieste passa dal {}% al {}% delle visite recensite, Udine dal {}% al "
         "{}%.".format(*(it(x) for x in trieste + udine)),
         "Non dipende solo da Piazza Unità e Miramare: senza di loro Trieste scende comunque dal {}% al "
         "{}%. ".format(*(it(x) for x in senza_simboli))
         + f"Nei primi sei mesi del 2023 recupera in parte: {it(semestre[1])}%, contro il {it(semestre[0])}% "
         "degli stessi mesi del 2017-2019.", "anni", "Confronta le province"),
        ("Crescono enogastronomia e tour.",
         "Bar, cantine e locali salgono dal {}% al {}%, tour e trasporti dal {}% al {}%.".format(
             *(it(x) for x in gusto + tour)),
         f"Nel 2022 le recensioni di enogastronomia riguardano {len(luoghi_gusto)} luoghi diversi: la crescita "
         "non dipende da un solo locale.", "anni", "Vedi i tre periodi"),
        ("Chi visita più luoghi di solito resta nella stessa provincia.",
         f"Tra chi ha recensito almeno due attrazioni, il {intero(una)}% è rimasto in una sola provincia e "
         f"il {intero(tre)}% ne ha viste tre o quattro.", None, "collegamenti", "Apri la mappa"),
        ("Si combinano meno tappe.",
         f"Chi nello stesso anno recensisce almeno due attrazioni scende dal {it(s.piu_attrazioni(2016))}% del "
         f"2016 al {it(s.piu_attrazioni(2019))}% del 2019 e al {it(s.piu_attrazioni(2022))}% del 2022.",
         None, "collegamenti", "Vedi anno per anno"),
        ("Piazze e vie hanno i voti migliori.",
         f"Voto medio {it(voti[migliore], 2)}, contro {it(voto_medio(s.recensioni), 2)} in generale. "
         f"In fondo ci sono eventi e cultura ({it(voti[peggiore], 2)}), soprattutto cinema e teatri.",
         None, "cosa", "Confronta i tipi di visita"),
    ]


def risultati_generici(s):
    """Usati con i dati di esempio, dove le attrazioni sono inventate."""
    anno, n = s.anni.most_common(1)[0]
    return [
        ("Anno con più recensioni.", f"{anno}, con {intero(n)} visite recensite.", None,
         "anni", "Vedi il trend annuale"),
        ("Voto medio.", f"{it(voto_medio(s.recensioni), 2)} su 5.", None, "cosa", "Confronta i tipi di visita"),
    ]


def protetto(testo):
    return html.escape(testo, quote=False)


def elenco_risultati(risultati):
    voci = []
    for titolo, testo, nota, scheda, link in risultati:
        dopo = f'<span class="ip">{protetto(nota)}</span>' if nota else "<br>"
        voci.append(f'<li><strong>{protetto(titolo)}</strong>{protetto(testo)}{dopo}'
                    f'<a href="#{scheda}" data-tab="{scheda}">{protetto(link)}</a></li>')
    return "\n".join(voci)


NOTA_RETE = ("Un collegamento indica che le stesse persone hanno recensito entrambe le attrazioni, non che siano "
             "passate direttamente dall'una all'altra.")


def rete_friuli(s):
    totale = s.rete[etichetta(*TOTALE)]
    osservata, attesa = legami_interni(totale["visite"], s.attrazioni)
    coppia = tuple(sorted((PIAZZA_UNITA, MIRAMARE)))
    for estremi in (PRIMA, COVID, DOPO):
        posizione = s.rete[etichetta(*estremi)]["posizione"]
        verifica({posizione[PIAZZA_UNITA], posizione[MIRAMARE]} == {1, 2}, "il cuore della rete resta lo stesso")
    verifica(totale["archi"].most_common(1)[0][0] == coppia, "Piazza Unità e Miramare sono la coppia più forte")
    verifica(osservata > 1.5 * attesa, "i legami restano nella provincia")
    return [
        "Il cuore resta lo stesso: Piazza Unità d'Italia e il Castello di Miramare sono le attrazioni più "
        f"collegate prima, durante e dopo il Covid. In tutto le hanno recensite entrambe "
        f"{intero(totale['archi'][coppia])} persone.",
        f"Il {intero(osservata)}% dei legami unisce luoghi della stessa provincia. Se contasse solo la popolarità "
        f"dei luoghi sarebbe circa il {intero(attesa)}%.",
        f"Si combinano meno tappe: chi nello stesso anno ha recensito almeno due attrazioni scende dal "
        f"{it(s.piu_attrazioni(2016))}% del 2016 al {it(s.piu_attrazioni(2022))}% del 2022.",
    ]


def elenco(voci):
    return "<ul>\n" + "\n".join(f"<li>{v}</li>" for v in voci) + "\n</ul>"


def limiti(s, n_lette):
    r = s.recensioni
    senza_mese = sum(x.anno is None for x in r)
    fuori = len(r) - senza_mese - len(s.validi)
    recensite = {x.attrazione for x in r}
    vuote = [a for a in s.attrazioni.values() if a.recensioni_dichiarate and a.id not in recensite]
    senza_viaggio = [quota([x for x in s.validi if x.anno == anno], lambda x: not x.viaggio) for anno in (2018, 2022)]
    return [
        f"<strong>Totali.</strong> Le recensioni raccolte sono {intero(n_lette)}. Ne sono contate "
        f"{intero(len(r))}: {intero(n_lette - len(r))} erano copie nella stessa attrazione.",
        f"<strong>Periodo.</strong> Trend e stagionalità usano {intero(len(s.validi))} recensioni. Restano fuori "
        f"{intero(senza_mese)} senza mese di visita e {intero(fuori)} di anni troppo scarsi o parziali.",
        f"<strong>Raccolta incompleta.</strong> Per {intero(len(vuote))} attrazioni TripAdvisor dichiara "
        f"{intero(sum(a.recensioni_dichiarate for a in vuote))} recensioni in tutto, ma non ne è stata raccolta "
        "nessuna. Sono quasi tutte molto piccole.",
        "<strong>Dopo il Covid.</strong> Le recensioni sono molte meno, quindi le quote del 2022 sono meno precise.",
        "<strong>Tipo di viaggio.</strong> Manca nel {}% delle recensioni del 2018 e nel {}% di quelle del "
        "2022.".format(*(intero(x) for x in senza_viaggio)),
        "<strong>Provincia.</strong> È ricavata dall'indirizzo della pagina TripAdvisor. I tour possono toccare "
        "anche altre province.",
        "<strong>Privacy.</strong> Questa versione non contiene testi, titoli, date di pubblicazione, nomi utente "
        "o luoghi di origine. Per ogni recensione restano attrazione, mese della visita, voto, tipo di viaggio e "
        "lingua.",
    ]
