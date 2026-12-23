# Confini – NewGRF per OpenTTD

![Un confine tra le colline, con un incrocio e alcuni cippi](screenshot.png)

Oggetti 1×1 per segnare i confini sulla mappa: una linea bianca e rossa, con piccoli
cippi, che sembra dipinta sul terreno. Prototipo, provato con OpenTTD 16.0.

- Segue il terreno su qualsiasi pendenza, senza modificarlo.
- Si collega da sola alle caselle di confine vicine.
- Prende luce e ombra dalla pendenza, come l'erba.

## Uso

1. Copia `confini.grf` in `~/Documents/OpenTTD/newgrf/` (macOS) e riavvia il gioco.
2. Attivalo in **Impostazioni NewGRF** prima di creare o caricare la mappa.
3. Posizionalo dalla finestra degli oggetti, classe "Confini" ("Borders" in inglese).

Chi gioca lo scenario deve avere lo stesso NewGRF.

## Tipi di confine

| Oggetto | Cippo |
|---|---|
| Confine (cippi agli angoli) | ad angoli e incroci |
| Confine con cippo | sempre |
| Confine senza cippo | mai |

I tre tipi si collegano tra loro, quindi si possono alternare lungo la stessa linea.
Una casella isolata mostra sempre il cippo, altrimenti non si vedrebbe.

Un confine in diagonale è fatto a gradini, cioè quasi solo di angoli: lì conviene il tipo
senza cippo, con qualche casella "con cippo" dove serve, come nell'immagine.

## Parametro "Cancellabili in partita"

| | No (predefinito) | Sì |
|---|---|---|
| Demolire il confine | no | sì |
| Strade e binari sopra | no | sì, lì la linea si interrompe |
| Modificare il terreno sotto | no | sì |
| Ponti sopra | sì | sì |

Vale per i confini senza proprietario, cioè quelli messi nell'editor di scenari o da uno
script. Quelli costruiti da una compagnia durante la partita restano demolibili da lei.
Nell'editor di scenari si possono sempre cancellare.

Con "No" il confine è una barriera: lascia aperti i varchi dove devono passare strade e
ferrovie.

## Limiti

- Si collega solo lungo i lati delle caselle, non in diagonale.
- Sulla neve il bianco si confonde con il terreno e si leggono soprattutto i tratti rossi.
- Non si può mettere sull'acqua.

## Compilazione

Serve Python 3.10 o superiore con numpy. NML (il compilatore) e Pillow si installano così:

```bash
pip install -r requirements.txt numpy
python3 make_sprites.py
nmlc --grf confini.grf confini.nml
```

`make_sprites.py` disegna `gfx/border.png`, `confini.nml` descrive gli oggetti, `lang/`
contiene i testi in inglese e italiano.
