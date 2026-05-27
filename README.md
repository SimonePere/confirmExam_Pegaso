# 🎓 Monitor Esami Pegaso — Guida completa

Questo script controlla automaticamente i tuoi esami su Pegaso (Multiversity) e ti avvisa su **Telegram** + **notifica desktop Windows** quando un esame cambia stato — in particolare quando puoi finalmente **confermare o rifiutare il voto**.

Non devi controllare il sito manualmente. Lo script lavora in background da solo.

---

## Indice

1. [Requisiti](#1-requisiti)
2. [Installazione](#2-installazione)
3. [Configurare Telegram](#3-configurare-telegram)
4. [Configurare lo script](#4-configurare-lo-script)
   - [Sezione 1 — Credenziali di login](#sezione-1--credenziali-di-login)
   - [Sezione 2 — Bot Telegram](#sezione-2--bot-telegram)
   - [Sezione 3 — Esami da monitorare](#sezione-3--esami-da-monitorare)
   - [Metodo A — Facile (course_code)](#metodo-a--facile-course_code)
   - [Metodo B — Preciso (exam_id)](#metodo-b--preciso-exam_id)
5. [Avviare lo script](#5-avviare-lo-script)
6. [Avvio automatico con Windows](#6-avvio-automatico-con-windows)
7. [Cosa ricevi su Telegram](#7-cosa-ricevi-su-telegram)
8. [Domande frequenti](#8-domande-frequenti)

---

## 1. Requisiti

- **Windows** (10 o 11)
- **Python 3.8 o superiore** — scaricalo da [python.org](https://www.python.org/downloads/)
  - ⚠️ Durante l'installazione spunta **"Add Python to PATH"** — obbligatorio
- **Connessione internet** attiva mentre lo script gira
- **Account Telegram** — per ricevere le notifiche

---

## 2. Installazione

1. Scarica i due file: `controlla_esami.py` e `AVVIA_MONITOR.bat`
2. Mettili nella **stessa cartella**, es. `C:\Monitor Esami\`
3. Il file `.bat` installa automaticamente le librerie necessarie al primo avvio

---

## 3. Configurare Telegram

Devi creare il tuo bot personale. Sono 3 passaggi, richiede 5 minuti.

### Passo 1 — Crea il bot

1. Apri Telegram sul telefono o PC
2. Cerca `@BotFather` (è il bot ufficiale di Telegram per creare altri bot)
3. Premi **START**
4. Scrivi `/newbot`
5. Ti chiede un nome per il bot: scrivi quello che vuoi, es. `Monitor Esami`
6. Ti chiede uno username (deve finire in `bot`): scrivi qualcosa tipo `miomonitorbot`
7. BotFather ti risponde con un messaggio che contiene il **token**: una stringa lunga tipo:
   ```
   1234567890:AAFCiF8mDUXUU5sZHxRo3DbBGUWrlCI3ke8
   ```
   **Copiala e tienila da parte** — ti serve nel passo successivo.

### Passo 2 — Trova il tuo Chat ID

1. Su Telegram cerca `@userinfobot`
2. Premi **START** (oppure scrivi `/start`)
3. Il bot ti risponde con il tuo **Id**: un numero tipo `229685226`
   **Copialo e tienilo da parte.**

### Passo 3 — Avvia il tuo bot

1. Su Telegram cerca il tuo bot (quello che hai creato, es. `@miomonitorbot`)
2. Premi **START**

> ⚠️ Questo passo è obbligatorio. Se non premi START sul tuo bot, lui non può mandarti messaggi e riceverai l'errore "chat not found".

---

## 4. Configurare lo script

Apri il file `controlla_esami.py` con **Blocco Note** (tasto destro sul file → "Apri con" → Blocco Note).

### Sezione 1 — Credenziali di login

Trova questa parte e sostituisci i valori:

```python
CREDENZIALI_LOGIN = {
    "username": "inserisci_il_tuo_username",
    "password": "inserisci_la_tua_password",
    ...
}
```

Il tuo **username** di Pegaso è quello che usi per fare login sul sito, di solito nel formato `nome_matricola`. Puoi trovarlo guardando la barra degli indirizzi dopo il login, oppure nel tuo profilo studente.

### Sezione 2 — Bot Telegram

Trova questa parte e inserisci i valori ottenuti nel passo precedente:

```python
TELEGRAM_BOT_TOKEN = "inserisci_il_token_del_tuo_bot"
TELEGRAM_CHAT_ID   = "inserisci_il_tuo_chat_id"
```

### Sezione 3 — Esami da monitorare

Questa è la parte più importante. Hai due metodi per indicare quale esame monitorare.

---

### Metodo A — Facile (course_code)

Usa questo metodo se non vuoi aprire i DevTools del browser.

Il `course_code` è un codice che identifica la materia. Puoi trovarlo così:

1. Vai su [lms.pegaso.multiversity.click](https://lms.pegaso.multiversity.click)
2. Fai login
3. Vai nella sezione **Esami** → **Esami sostenuti** (o simile)
4. Apri i **DevTools** del browser: premi il tasto **F12**
5. Clicca sul tab **Rete** (o "Network")
6. Clicca sul tab **XHR**
7. Ricarica la pagina con **F5**
8. Nella lista che appare, clicca su **`exams-list-done`**
9. Clicca sul tab **Risposta** (o "Response")
10. Trovi un blocco JSON — cerca il nome del tuo esame e copia il valore di `course_code`

Esempio di quello che vedrai:
```json
{"course_code": "0312506MAT02NM", "title_exam": "Algebra", ...}
```

Poi nel file `.py` scrivi:

```python
ESAMI_DA_MONITORARE = [
    {"nome": "Algebra", "course_code": "0312506MAT02NM"},
]
```

---

### Metodo B — Preciso (exam_id)

Usa questo metodo se hai più esami della stessa materia (es. hai ripetuto un esame) e vuoi essere sicuro che lo script monitori quello giusto.

Segui gli stessi passaggi del Metodo A (punti 1–9), ma invece di `course_code` copia il valore di `exam_id`:

```json
{"exam_id": 4306636, "title_exam": "Algebra", ...}
```

Poi nel file `.py` scrivi:

```python
ESAMI_DA_MONITORARE = [
    {"nome": "Algebra", "exam_id": 4306636},
]
```

---

### Monitorare più esami insieme

Puoi aggiungere quante materie vuoi, una per riga, mescolando i due metodi:

```python
ESAMI_DA_MONITORARE = [
    {"nome": "Algebra",            "course_code": "0312506MAT02NM"},
    {"nome": "Analisi matematica", "course_code": "0312509MAT05NM"},
    {"nome": "Basi di dati",       "exam_id": 4309394},
]
```

---

## 5. Avviare lo script

1. Salva il file `controlla_esami.py` dopo aver fatto tutte le modifiche
2. Fai **doppio click** su `AVVIA_MONITOR.bat`
3. Si apre una finestra nera — **non chiuderla**, è lo script in esecuzione
4. Se tutto è configurato correttamente, dopo pochi secondi ricevi un messaggio su Telegram di conferma

> ⚠️ Se la finestra nera si chiude da sola con un errore, leggi il messaggio di errore — di solito indica cosa manca nella configurazione.

---

## 6. Avvio automatico con Windows

Se vuoi che lo script parta da solo ogni volta che accendi il PC, senza doverci pensare:

1. Clicca sulla **barra di ricerca Windows** in basso
2. Scrivi `shell:startup` e premi **Invio** — si apre una cartella
3. Vai nella cartella dove hai messo i file (es. `C:\Monitor Esami\`)
4. Clicca col **tasto destro** su `AVVIA_MONITOR.bat` → **"Crea collegamento"**
5. Trascina il collegamento nella cartella che si è aperta al punto 2

Da adesso lo script parte automaticamente ad ogni accensione del PC.

**Come verificare che stia girando:** dopo aver acceso il PC, aspetta 1 minuto e guarda nella barra delle applicazioni in basso — dovresti vedere la finestra nera. In alternativa, ricevi un messaggio Telegram di conferma ogni volta che lo script parte.

---

## 7. Cosa ricevi su Telegram

Lo script monitora 3 fasi, in ordine:

| Fase | Quando | Cosa ricevi |
|------|--------|-------------|
| **In attesa** | Esame in attesa che la commissione lo prenda in gestione | Nessuna notifica — aspetti |
| **Commissione accettato** | La commissione ha preso in gestione il tuo esame, ma il professore non ha ancora verbalizzato | Messaggio Telegram: "La commissione ha accettato. Aspetta la verbalizzazione." |
| **⚠️ Da confermare** | Il professore ha verbalizzato — **puoi agire sul sito** | Messaggio Telegram urgente + notifica desktop: "VAI SUL SITO ADESSO" |

---

## 8. Domande frequenti

**Lo script funziona se spengo il PC?**
No. Lo script gira solo quando il PC è acceso e la finestra nera è aperta. Se spegni il PC, al prossimo avvio si riavvia da solo (se hai configurato l'avvio automatico).

**Devo aggiornare il token manualmente?**
No. Il login è completamente automatico. Lo script si logga da solo con le tue credenziali ogni volta che il token scade.

**Ho cambiato la password di Pegaso. Cosa faccio?**
Apri `controlla_esami.py` con Blocco Note, aggiorna il campo `"password"` nella Sezione 1, salva, e riavvia `AVVIA_MONITOR.bat`.

**Lo script manda le mie credenziali a qualcuno?**
No. Le credenziali vengono inviate **solo** al server ufficiale di Pegaso (`signin-api.prod.multiversity.click`) — lo stesso a cui si connette il sito quando fai login normalmente. Nessun altro le riceve.

**Posso monitorare esami di materie già passate?**
No, ha senso solo per esami che hai sostenuto di recente e che sono ancora in uno stato modificabile (commission "In Attesa" o "Accettato" senza verbalizzazione).

**Il bot Telegram mi manda messaggi anche di notte?**
Sì, se la commissione o il professore aggiorna il tuo esame di notte, ricevi la notifica in quel momento. Puoi silenziare il bot Telegram per gli orari notturni dalle impostazioni di Telegram (tieni premuto sul bot → "Silenzia notifiche").
