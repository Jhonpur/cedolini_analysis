# Cedolini Analysis




## Struttura Progetto
- `parser`: posizione del parser del documento
- `api`: API per le richieste
- `database`: database relazionale e non relazionale per memorizzare i dati
- `frontend`: cartella con piccola interfaccia utente implementata con WebUI

### Comandi utili per lavorare in locale con gitlab
- `git fetch origin` (scarica gli aggiornamenti da gitlab)
- `git checkout nomebranch` --> `git merge origin/main` (per aggiornare il proprio branch con i dati del main)
- `git branch` (per vedere tutti i branch locali)


### Database
 - useremo 


# Docker
- installare queste estensioni: Docker (Microsoft), Dev Containers (Microsoft), Python (Microsoft), ESLint (per Node)
- creare il file `.devcontainer/devcontainer.json`
- dockerfile: è il file principale per creare l'immagine docker
- docker-compose.yml: strumento per avviare più container insieme, collegati tra loro. In questo caso a noi servirà per il database ed anche per il modello LLM.
- bisogna aprire il Dev Container.
- VSCode monta la cartella project-root dentro al container