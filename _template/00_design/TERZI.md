# Asset di terzi fuori dal repository — __NOME_GIOCO__

Asset che il gioco usa ma che **non si possono ridistribuire** in un repository pubblico: Fab con licenza Standard (anche gratuiti), Megascans, Starter Content e Mannequin di Epic (`_docs/PUBBLICAZIONE.md`, 3). Non sono in questo repository: chi clona li scarica a parte, nella cartella indicata, con il proprio account.

Ogni cartella della colonna "Cartella" ha la sua riga nel `.gitignore` del gioco, sotto "Contenuti di terzi". Un asset di terzi modificato si salva in `Content/__NOME_GIOCO__/`, ma se la base è Fab Standard resta fuori dal repository come l'originale.

| Asset | Fonte (link) | Licenza | Versione o data | Cartella in `Content/` | Usato da |
|---|---|---|---|---|---|
| _nessuno per ora_ | | | | | |

## Come si scaricano
Doppio clic su `PREPARA.bat` nella cartella del gioco. Il comando legge `00_design/da_scaricare.json`, copia da Unreal i contenuti di Epic, apre una pagina con anteprima e link dei pacchetti Fab che mancano e, quando ci sono, rifà da solo le nostre modifiche (ricette). Si può rilanciare quante volte si vuole: alla fine dice "Tutto pronto" oppure che cosa manca ancora.
