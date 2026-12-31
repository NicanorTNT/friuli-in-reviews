# Friuli-Venezia Giulia: cosa si visita, quando e come cambia

Che cosa visitano le persone in Friuli-Venezia Giulia, in quali mesi, e quanto si spostano da una provincia all'altra? Ho provato a rispondere con 88.685 recensioni TripAdvisor di 2.198 attrazioni, dal 2010 a luglio 2023.

## The story, in English

The idea came from my work, but I built this project on my own. It started with a simple question: where do people go in Friuli-Venezia Giulia, and do they travel around the region or stay in one area?

I had 88,810 TripAdvisor reviews of 2,198 attractions, collected in July 2023. Only 125 were copies. The hard part was working out what each place really was: TripAdvisor used 170 categories, and one of them listed Trieste's Canal Grande as a body of water. I grouped them into 13 types and corrected 25 attractions by hand.

Then the region's habits began to show. One visit in five is in August. Trieste's share fell from 46% in 2017-2019 to 33% in 2022, then partly recovered in early 2023. Food, wine and local venues doubled their share, from 5% to 10%. And people who visit several places usually stay within one province: 73% of the links between places do, against 41% at most when visits are matched at random. Covid did not change that.

Reviews are not visits, so this is not the whole story of tourism in the region. It is the trail its reviewers left behind.

*The results come from the real data. The dashboard included here uses made-up data, because the reviews cannot be redistributed.*

## La dashboard

![Scheda Sintesi della dashboard](docs/immagini/sintesi.jpg)

Le immagini e i risultati di questa pagina vengono dai dati reali. La dashboard da provare, [docs/index.html](docs/index.html), funziona allo stesso modo ma usa **dati inventati**, perché quelli reali [non si possono ridistribuire](#dati-diritti-e-privacy). È un unico file: scaricalo e aprilo nel browser, funziona anche offline.

## Risultati

- **Le recensioni calano da prima del Covid.** Passano da 17.158 nel 2016 a 9.346 nel 2019 e 2.761 nel 2022. Può dipendere da un minor uso di TripAdvisor: non dimostra che i turisti siano diminuiti.
- **Una visita su cinque è in agosto** (20,5%). La provincia di Udine dipende da agosto più di Trieste: 24,5% contro 17,5%.
- **Trieste perde peso.** Scende dal 46,1% delle visite nel 2017-2019 al 33,4% nel 2022, e il calo resta anche senza contare Piazza Unità e Miramare. Nei primi sei mesi del 2023 recupera in parte: 39,9%, contro il 47,9% degli stessi mesi del 2017-2019.
- **Crescono enogastronomia e locali.** Passano dal 5,1% al 10,3%, con recensioni distribuite su 113 luoghi diversi.
- **Si combinano meno tappe.** Chi nello stesso anno recensisce almeno due luoghi scende dal 34,2% del 2016 al 27,4% del 2019 e al 18,4% del 2022.

## La rete dei luoghi visitati insieme

![Mappa dei collegamenti tra attrazioni](docs/immagini/collegamenti.jpg)

Due luoghi sono collegati quando le stesse persone li hanno recensiti entrambi. La posizione dei cerchi dipende solo da questi legami, non dalla geografia: eppure i luoghi della stessa provincia tendono a finire vicini.

Per capire se è un effetto reale ho confrontato i dati con visite abbinate a caso, lasciando uguali la popolarità dei luoghi e il numero di visite di ogni persona:

| Periodo | Legami nella stessa provincia | Massimo in 20 prove casuali |
|---|---:|---:|
| 2012-2022 | 72,8% | 40,7% |
| 2017-2019 | 75,7% | 40,0% |
| 2020-2021 | 72,0% | 33,6% |
| 2022 | 71,0% | 35,8% |

Chi visita più luoghi, quindi, di solito resta nella stessa provincia, e il Covid non ha cambiato questa abitudine.

## Scelte sui dati

- **Copie.** Su 88.810 recensioni raccolte, 125 erano copie della stessa recensione nella stessa attrazione. Contano una volta sola.
- **Attrazioni ripetute.** La stessa attrazione può comparire in più elenchi, per esempio "Attractions" e "Shopping". È riconosciuta dal codice nel link, non dal nome.
- **Tipi di visita.** Le 170 categorie di TripAdvisor sono ricondotte a 13 tipi con una [tabella](config/tipi_visita.csv). Per 25 attrazioni la categoria era fuorviante e il tipo è [corretto a mano](config/correzioni.csv): il Canale Grande di Trieste, per esempio, risultava tra gli specchi d'acqua.
- **Province.** Sono ricavate dal link della pagina. Quando il link è troncato, vale la provincia delle altre attrazioni della stessa località.
- **Periodo.** Trend e stagioni usano solo gli anni completi, dal 2012 al 2022.
- **Confronti nel tempo.** Più è lungo un periodo, più è facile che una persona recensisca due luoghi. Per questo le tappe si confrontano solo tra anni singoli.

## Come funziona

| File | Cosa fa |
|---|---|
| [dati.py](friuli/dati.py) | Legge i CSV, converte i campi, assegna tipo e provincia, toglie le copie |
| [rete.py](friuli/rete.py) | Costruisce la rete delle visite in comune |
| [testi.py](friuli/testi.py) | Calcola i numeri citati e si ferma se una conclusione non è più vera |
| [dashboard.py](friuli/dashboard.py) | Crea la pagina HTML dai file in [web](web) |
| [controlli.py](friuli/controlli.py) | Confronta la rete con le visite abbinate a caso |

## Provare il codice con dati inventati

I risultati qui sopra non si possono riprodurre, perché le recensioni reali non sono incluse. Si può però vedere il codice in funzione con attrazioni, utenti e recensioni **inventati**. Serve Python 3.11 o successivo:

```
pip install -r requirements.txt
python esempio/genera_dati.py
python -m friuli.dashboard --esempio
python -m pytest
```

Il risultato è in `docs/index.html`.

## Dati, diritti e privacy

- Le recensioni sono state raccolte da TripAdvisor nel luglio 2023. I termini del sito non permettono di raccoglierle in automatico né di ridistribuirle senza autorizzazione, quindi **qui non ci sono** né i dati né gli script di raccolta.
- Dei dati reali restano solo i risultati complessivi, le immagini, la tabella delle categorie e i nomi delle 25 attrazioni corrette a mano.
- L'idea è nata dal mio lavoro, ma ho svolto il progetto per conto mio. Non ha alcun legame con TripAdvisor.

## Limiti

- Una recensione non è una visita: chi recensisce non rappresenta tutti i turisti.
- Dopo il 2019 i numeri sono molto più piccoli. Nel 2022 i visitatori con più tappe sono 299, contro 2.835 nel 2016.
- Il 2022 è un solo anno: non basta per dire se i cambiamenti siano stabili.
- Per 1.248 attrazioni TripAdvisor dichiarava recensioni che non sono state raccolte: 2.569 in tutto, quasi sempre poche per ciascuna.
- Con chi si viaggia è indicato molto meno di prima: mancava nel 7% delle recensioni del 2018, manca nel 44% di quelle del 2022.
- I tour sono contati nella provincia indicata da TripAdvisor, anche se ne toccano altre.


## Licenza

Il codice è distribuito con [licenza MIT](LICENSE). La licenza non riguarda i dati di TripAdvisor.
