# Perché Trieste perde peso?

Fino a febbraio 2020 quasi metà delle recensioni TripAdvisor sulle attrazioni del Friuli-Venezia Giulia parlava di Trieste. Da marzo ne parla circa una su tre. I turisti però sono tornati. Questo articolo cerca il motivo in 86.148 recensioni.

![La quota di Trieste scende lungo la pagina: 46 nel 2019, 44 a gennaio e febbraio 2020, 29 da marzo](docs/immagini/gradino.jpg)

La pagina è [docs/index.html](docs/index.html): un unico file, da scaricare e aprire nel browser. Il tempo scorre insieme alla pagina. Funziona anche offline e senza JavaScript.

## The story, in English

The idea came from my work, but I built this project on my own. I had 88,810 TripAdvisor reviews of attractions in Friuli-Venezia Giulia, collected in July 2023, and one number kept standing out: Trieste was losing ground.

For five years its share had barely moved, between 45 and 48 reviews in every 100. In January and February 2020 it was still 44. From March it was 29, and it has only partly recovered since.

The obvious explanation is that people stopped going. They didn't: in the summer of 2022 tourists spent 13.3% more nights in Trieste than in 2019, while reviews of the area fell by 73%.

So I went through the suspects one by one. Fewer foreign visitors? A different season? Fewer locals writing? None of them explains more than 1.5 of the 13.6 points lost. Two places do much better: Piazza Unità and Miramare Castle account for 8.1. All over the region, famous places lost more reviews than little-known ones, and Trieste depended on its landmarks more than any other province.

That is still not the whole answer. Had Trieste's places lost as much as equally famous ones elsewhere, the share would have dropped to 41, not 32.5. The rest is a wider decline that these data can describe but not explain.

Reviews are not visits. This is not a story about tourism in Trieste, but about who still writes about it.

*The page shows totals only: no reviews and no users.*

## Risultati

- **Il calo arriva tutto insieme.** Tra il 2015 e il 2019 Trieste resta tra 45 e 48 recensioni su 100. A gennaio e febbraio 2020 è a 44, da marzo a dicembre a 29. Nei primi sei mesi del 2023 risale a 40, contro 48 degli stessi mesi del 2017-2019.
- **Non mancano i turisti.** Tra maggio e agosto 2022 le notti a Trieste sono il 13,3% in più del 2019, secondo i dati della Regione riportati da [TriesteAllNews](https://www.triesteallnews.it/2022/10/turismo-boom-del-fvg-nel-2022-trieste-la-piu-visitata-dagli-stranieri/) e [Telefriuli](https://telefriuli.it/cronaca/turismo-record-presenze-fvg-estate/2/236533/art/). Negli stessi mesi le recensioni sulla provincia calano del 73%.
- **Non è cambiato chi scrive.** Lingua, mese, provenienza e compagnia di viaggio spiegano al massimo 1,5 punti ciascuno, sui 13,6 persi tra il 2017-2019 e il 2020-2022. Il tipo di luogo ne spiega 3,6.
- **Pesano i simboli.** Piazza Unità e Miramare fanno da soli 8,1 punti. Prima della pandemia raccoglievano il 36% delle recensioni della provincia. Nelle altre province i due luoghi più recensiti arrivano al massimo al 17%.
- **Ma non bastano.** Se i luoghi di Trieste avessero perso quanto quelli altrettanto noti altrove, la quota sarebbe scesa a 41,2. È scesa a 32,5.

![I 13,6 punti persi: Piazza Unità 5,0, Miramare 3,1, San Giusto 1,1, Risiera 1,0, tutti gli altri 3,4](docs/immagini/punti_persi.jpg)

### Il risultato regge?

Recensioni su Trieste ogni 100, cambiando il modo di contare:

| Prova | 2017-2019 | 2020-2022 |
|---|---:|---:|
| Tutte le recensioni | 46,1 | 32,5 |
| Senza Piazza Unità e Miramare | 35,4 | 26,4 |
| Ogni persona conta una volta l'anno | 42,1 | 30,7 |
| Solo luoghi già recensiti nel 2017-2019 | 46,1 | 33,8 |

Estraendo a caso le persone mille volte, la quota resta quasi sempre tra 44,7 e 47,5 nel primo periodo e tra 29,5 e 35,2 nel secondo (intervalli al 95%). La quota attesa di 41,2 resta tra 40,9 e 41,5 anche cambiando le soglie con cui si misura la fama di un luogo.

## Scelte sui dati

- **Copie.** Su 88.810 recensioni raccolte, 125 erano copie. Contano una volta sola.
- **Periodo.** Le visite vanno da gennaio 2012 a giugno 2023. Restano fuori quelle precedenti, quelle senza data e luglio 2023, perché la raccolta è finita in quel mese.
- **Trieste.** È la provincia, quindi comprende anche Duino, Muggia e il Carso. Le poche attrazioni senza una provincia certa sono escluse.
- **Fama.** Un luogo è tanto più noto quante più recensioni aveva fino al 2016, cioè prima dei due periodi confrontati.
- **Punti spiegati.** Misurano quanto sarebbe cambiata la quota se fosse cambiato solo il peso dei gruppi, per esempio degli stranieri. È la parte di composizione della [scomposizione di Kitagawa](https://en.wikipedia.org/wiki/Blinder%E2%80%93Oaxaca_decomposition), calcolata per un aspetto alla volta: i punti non si possono sommare.
- **Tipi di luogo.** Le categorie di TripAdvisor sono ricondotte a 13 tipi con una [tabella](config/tipi_visita.csv). Per 25 attrazioni la categoria era fuorviante e il tipo è [corretto a mano](config/correzioni.csv).
- **Nomi.** L'articolo nomina solo i luoghi in un [elenco scritto a mano](config/nomi.csv).

## Come funziona

| File | Cosa fa |
|---|---|
| [dati.py](friuli/dati.py) | Legge il database SQLite e assegna il tipo ai luoghi |
| [analisi.py](friuli/analisi.py) | Riduce le recensioni ai totali in [risultati/friuli.json](risultati/friuli.json) |
| [testi.py](friuli/testi.py) | Scrive le frasi con i numeri calcolati e si ferma se una conclusione non è più vera |
| [articolo.py](friuli/articolo.py) | Impagina l'articolo dai totali e dai file in [web](web) |

La pagina pubblicata si rigenera dai totali, senza le recensioni:

```
python -m friuli.articolo
```

## Provare il codice con dati inventati

I totali non si possono ricalcolare, perché le recensioni reali non sono incluse. Si può però vedere tutto il codice in funzione con attrazioni, utenti e recensioni **inventati**. Serve Python 3.11 o successivo:

```
pip install -r requirements.txt
python esempio/genera_dati.py
python -m friuli.articolo --esempio
python -m pytest
```

Il risultato è in `esempio/dati/index.html`. La pagina pubblicata non cambia.

## Dati, diritti e privacy

- Le recensioni sono state raccolte da TripAdvisor nel luglio 2023. I termini del sito non permettono di raccoglierle in automatico né di ridistribuirle senza autorizzazione, quindi **qui non ci sono** né i dati né gli script di raccolta.
- Dei dati reali restano solo i totali, le tabelle di configurazione e i nomi dei luoghi che vi compaiono.
- L'idea è nata dal mio lavoro, ma ho svolto il progetto per conto mio. Non ha alcun legame con TripAdvisor.

## Limiti

- Una recensione non è una visita: chi recensisce non rappresenta tutti i turisti.
- Dopo il 2019 le recensioni sono molte meno: 9.220 in tre anni, contro 35.282 nei tre precedenti. Il 2023 ha solo 926 recensioni e un margine di circa 7 punti.
- Le notti dei turisti vengono da due articoli di giornale che riportano dati regionali, e coprono solo maggio-agosto.
- Fuori da Trieste i luoghi molto noti sono pochi: il confronto a parità di fama è meno sicuro per loro.
- I dati dicono dove si perde peso, non perché le persone abbiano smesso di scriverne.
- I tour sono contati nella provincia indicata da TripAdvisor, anche se ne toccano altre.

## Licenza

Il codice è distribuito con [licenza MIT](LICENSE). La licenza non riguarda i dati di TripAdvisor.
