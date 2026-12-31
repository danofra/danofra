# Installazione del nuovo profilo danofra

1. Apri https://github.com/danofra/danofra e conserva una copia del README precedente.
2. Copia nella radice di quel repository i file e le cartelle `README.md`, `assets/` e `.github/` presenti in questa cartella. Assicurati di includere anche la cartella nascosta .github.
3. Esegui il commit sul branch predefinito.
4. Per generare il serpente animato apri Actions → Ruby contribution snake → Run workflow. Il workflow pubblica i due SVG sul branch `output` (non sul branch principale) e li aggiorna ogni giorno.
5. Se l'azione non può scrivere nel repository, controlla Settings → Actions → General e le policy del repository. Il workflow richiede la permission `contents: write`. Non occorrono token personali.
6. Dopo un'esecuzione completata, nel README rimuovi i delimitatori del commento HTML attorno al blocco SNAKE ANIMATION, lasciando soltanto il contenuto da `<div align="center">` a `</div>`. Salva e fai commit del README.

Il banner è locale e non dipende da servizi esterni. Le statistiche, i badge, il titolo animato e il grafico di attività sono immagini generate da servizi terzi e possono essere temporaneamente indisponibili. Il portfolio è il link elencato nel profilo pubblico. Puoi aggiornare la selezione dei progetti a piacimento.
