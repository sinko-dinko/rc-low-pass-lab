# RC Filter Lab

Ein idealer RC-Tiefpass lässt tiefe Frequenzen fast unverändert durch und
dämpft hohe Frequenzen. Dieses Lernprojekt zeigt, wie Widerstand und
Kondensator die Grenzfrequenz bestimmen. Die Schaltung wurde **analytisch
modelliert**, nicht aufgebaut oder gemessen.

![Bode-Diagramm mit Amplitudengang und Phase](bode.svg)

## Ausprobieren

Python 3.8 oder neuer genügt; keine zusätzlichen Pakete erforderlich.

```sh
python rc_filter.py --r-ohm 1000 --c-uf 0.1 --out output
python -m unittest -v
```

Öffne anschließend `output/bode.svg` im Browser. `output/bode.csv` enthält
Frequenz, Verstärkung (dB) und Phase (Grad) für 121 logarithmisch verteilte
Punkte. Beispiel: **1 kΩ + 100 nF** ergibt eine Grenzfrequenz von etwa
**1,592 kHz** und eine Zeitkonstante von **100 µs**. Auf Windows kann
`py` statt `python` nötig sein.

## Schaltung und Modell

```text
Vin ───── R ────●──── Vout
                │
                C
                │
               GND
```

Der Ausgang liegt am Kondensator. Das Modell nimmt eine ideale
Spannungsquelle, ideale Bauteile und einen unbelasteten Ausgang an.

| Größe | Beziehung | Bedeutung |
| :--- | :--- | :--- |
| Zeitkonstante | τ = R·C | Bei einem Spannungssprung sind nach τ etwa 63,2 % des Endwerts erreicht. |
| Grenzfrequenz | f_c = 1/(2πRC) | Auf dieser Frequenz ist die Amplitude auf 1/√2, also −3,01 dB, gefallen. |
| Übertragungsfunktion | H(jω) = 1/(1+jωRC) | Legt Amplitude und Phase des Ausgangs relativ zum Eingang fest. |
| Phase | φ = −arctan(f/f_c) | Bei f_c eilt der Ausgang dem Eingang um 45° nach. |

Weit oberhalb der Grenzfrequenz fällt die Verstärkung um etwa 20 dB pro Dekade.
Die Ausgabe des Programms deckt 0,01 f_c bis 100 f_c ab.

## Eigener Versuch

1. Erzeuge das Bode-Diagramm für 1 kΩ und dann für 2 kΩ. Wohin verschiebt
   sich die Grenzfrequenz bei gleicher Kapazität?
2. Vergleiche beide Filter bei 1 kHz anhand ihrer CSV-Dateien.
3. Notiere vor dem Rechnen deine Vorhersage und ergänze danach ein Ergebnis.
   Bei einem späteren realen Aufbau können Bauteiltoleranzen und die
   Belastung des Ausgangs Abweichungen verursachen.

Die Tests prüfen Referenzwerte, die logarithmische Abtastung, den
Programmaufruf sowie die erzeugten Dateien und ungültige Eingaben.
