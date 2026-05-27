"""
╔══════════════════════════════════════════════════════════════════╗
║         MONITOR ESAMI — Università Pegaso / Multiversity         ║
║         Avvisa su Telegram quando un esame cambia stato          ║
╚══════════════════════════════════════════════════════════════════╝

Leggi il file GUIDA.md prima di configurare questo script.

REQUISITI: pip install requests windows-toasts
"""

# ============================================================
#
#   SEZIONE 1 — LE TUE CREDENZIALI DI LOGIN
#   Inserisci username e password del sito Pegaso
#
# ============================================================

CREDENZIALI_LOGIN = {
    "username": "inserisci_il_tuo_username",   # es. "pippo_313152279"
    "password": "inserisci_la_tua_password",   # es. "abc12345"
    "grant_type": "password",
    "client_id": 4,
    "client_secret": "inserisci_il_tuo_client_secret", # es. "djhiieigf4777436ciei!nfueuvniorph8mvcyu%"
    "scope": "*"
}


# ============================================================
#
#   SEZIONE 2 — IL TUO BOT TELEGRAM
#   Leggi la sezione "Configurare Telegram" nella GUIDA.md
#
# ============================================================

TELEGRAM_BOT_TOKEN = "inserisci_il_token_del_tuo_bot"   # es. "12345btv4185mdtbn..."
TELEGRAM_CHAT_ID   = "inserisci_il_tuo_chat_id"         # es. "147554862"


# ============================================================
#
#   SEZIONE 3 — GLI ESAMI DA MONITORARE
#
#   Hai due metodi. Puoi usarne uno solo o entrambi insieme.
#
#   METODO A — Facile: inserisci solo il course_code della materia.
#     Lo script trova da solo l'esame giusto (quello con commission
#     "In Attesa" o lo stato più recente).
#     Dove trovi il course_code: leggi la GUIDA.md, sezione Metodo A.
#
#   METODO B — Preciso: inserisci l'exam_id numerico dell'esame.
#     Identifica esattamente quell'esame, senza possibilità di errore.
#     Dove trovi l'exam_id: leggi la GUIDA.md, sezione Metodo B.
#
#   ESEMPI:
#
#     Solo Metodo A (facile):
#       ESAMI_DA_MONITORARE = [
#           {"nome": "Algebra", "course_code": "0312506MAT02NM"},
#           {"nome": "Analisi", "course_code": "0312509MAT05NM"},
#       ]
#
#     Solo Metodo B (preciso):
#       ESAMI_DA_MONITORARE = [
#           {"nome": "Algebra", "exam_id": 4306636},
#       ]
#
#     Metodo A per uno, Metodo B per un altro:
#       ESAMI_DA_MONITORARE = [
#           {"nome": "Algebra",  "course_code": "0312506MAT02NM"},
#           {"nome": "Analisi",  "exam_id": 4301125},
#       ]
#
# ============================================================

ESAMI_DA_MONITORARE = [
    {"nome": "Algebra", "course_code": "0312506MAT02NM"},
    # Aggiungi altre materie qui sotto, una per riga, seguendo gli esempi sopra
]


# ============================================================
#
#   SEZIONE 4 — INTERVALLO DI CONTROLLO
#   Ogni quanti minuti lo script controlla. Default: 60 (ogni ora).
#
# ============================================================

INTERVALLO_MINUTI = 60


# ====================================================================
# DA QUI IN POI NON MODIFICARE NULLA
# ====================================================================

import requests
import time
from datetime import datetime

LOGIN_URL = "https://signin-api.prod.multiversity.click/oauth/token"
ESAMI_URL = "https://lms-api.prod.pegaso.multiversity.click/student/exam-online/exams-list-done"

bearer_token     = None
stati_precedenti = {}   # { identificatore_esame: stato } — tiene traccia dello stato di ogni esame


def log(messaggio):
    ora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{ora}] {messaggio}", flush=True)


# ------------------------------------------------------------------
# VALIDAZIONE CONFIGURAZIONE
# ------------------------------------------------------------------

def valida_configurazione():
    """
    Controlla che l'utente abbia compilato la configurazione.
    Restituisce True se tutto è ok, False se manca qualcosa.
    """
    errori = []

    if "inserisci" in CREDENZIALI_LOGIN["username"]:
        errori.append("CREDENZIALI_LOGIN — username non impostato")
    if "inserisci" in CREDENZIALI_LOGIN["password"]:
        errori.append("CREDENZIALI_LOGIN — password non impostata")
    if "inserisci" in TELEGRAM_BOT_TOKEN:
        errori.append("TELEGRAM_BOT_TOKEN non impostato")
    if "inserisci" in TELEGRAM_CHAT_ID:
        errori.append("TELEGRAM_CHAT_ID non impostato")
    if not ESAMI_DA_MONITORARE:
        errori.append("ESAMI_DA_MONITORARE è vuoto — aggiungi almeno un esame")

    for i, esame in enumerate(ESAMI_DA_MONITORARE):
        nome = esame.get("nome", f"Esame #{i+1}")
        ha_course_code = "course_code" in esame and esame["course_code"]
        ha_exam_id     = "exam_id" in esame and esame["exam_id"]
        if not ha_course_code and not ha_exam_id:
            errori.append(f"'{nome}' — devi specificare course_code (Metodo A) oppure exam_id (Metodo B)")

    if errori:
        log("❌ CONFIGURAZIONE INCOMPLETA — correggi questi errori nel file .py:")
        for e in errori:
            log(f"   • {e}")
        log("   Leggi GUIDA.md per istruzioni dettagliate.")
        return False

    return True


# ------------------------------------------------------------------
# NOTIFICHE
# ------------------------------------------------------------------

def invia_telegram(messaggio):
    try:
        url     = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
        payload = {"chat_id": TELEGRAM_CHAT_ID, "text": messaggio, "parse_mode": "HTML"}
        r       = requests.post(url, json=payload, timeout=10)
        if r.status_code == 200:
            log("✅ Telegram: messaggio inviato")
        else:
            log(f"❌ Telegram errore {r.status_code}: {r.text}")
    except Exception as e:
        log(f"❌ Telegram eccezione: {e}")


def notifica_windows(titolo, testo):
    try:
        from windows_toasts import Toast, WindowsToaster
        toaster = WindowsToaster("Monitor Esami Pegaso")
        toast   = Toast()
        toast.text_fields = [titolo, testo]
        toaster.show_toast(toast)
    except Exception:
        try:
            import subprocess
            # Rimuovo caratteri problematici per PowerShell
            titolo_ps = titolo.replace('"', "'")
            testo_ps  = testo.replace('"', "'")
            ps = f'''
            Add-Type -AssemblyName System.Windows.Forms
            $n = New-Object System.Windows.Forms.NotifyIcon
            $n.Icon = [System.Drawing.SystemIcons]::Information
            $n.BalloonTipTitle = "{titolo_ps}"
            $n.BalloonTipText = "{testo_ps}"
            $n.Visible = $true
            $n.ShowBalloonTip(10000)
            Start-Sleep -Seconds 3
            $n.Dispose()
            '''
            subprocess.Popen(["powershell", "-WindowStyle", "Hidden", "-Command", ps],
                             creationflags=0x08000000)
        except Exception as e2:
            log(f"⚠️ Notifica Windows non disponibile: {e2}")


def avvisa(titolo, testo_breve, testo_telegram):
    notifica_windows(titolo, testo_breve)
    invia_telegram(testo_telegram)


# ------------------------------------------------------------------
# LOGIN AUTOMATICO
# ------------------------------------------------------------------

def fai_login():
    global bearer_token
    log("🔐 Login in corso...")
    try:
        headers = {
            "Accept":       "application/json, text/plain, */*",
            "Content-Type": "application/json",
            "Origin":       "https://lms.pegaso.multiversity.click",
            "Referer":      "https://lms.pegaso.multiversity.click/",
            "User-Agent":   "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:151.0) Gecko/20100101 Firefox/151.0",
        }
        r = requests.post(LOGIN_URL, json=CREDENZIALI_LOGIN, headers=headers, timeout=15)
        if r.status_code == 200:
            token = r.json().get("access_token")
            if token:
                bearer_token = token
                log("✅ Login riuscito")
                return token
            else:
                log(f"❌ Login: nessun access_token nella risposta")
                return None
        elif r.status_code == 401:
            log("❌ Login fallito — username o password errati. Controlla le credenziali nel file .py")
            avvisa(
                "❌ Credenziali errate",
                "Username o password errati. Controlla il file .py",
                "❌ <b>Errore login</b>\n\nUsername o password errati.\nApri il file <code>controlla_esami.py</code> e controlla le credenziali nella Sezione 1."
            )
            return None
        else:
            log(f"❌ Login fallito — status {r.status_code}: {r.text}")
            return None
    except Exception as e:
        log(f"❌ Login eccezione: {e}")
        return None


# ------------------------------------------------------------------
# LOGICA STATI
# ------------------------------------------------------------------

def calcola_stato(commission, result):
    """
    Traduce commission + result nei 3 stati interni dello script.

    Stati possibili:
      "in_attesa"       → commission "In Attesa" — nessuna azione, aspettare
      "da_verbalizzare" → commission "Accettato", result "DAVERBALIZZARE-..." — aspettare il professore
      "da_confermare"   → commission "Accettato", result "CARICATO-..."       — AGIRE SUL SITO
    """
    if commission == "In Attesa":
        return "in_attesa"
    if commission == "Accettato":
        if result and result.startswith("CARICATO-"):
            return "da_confermare"
        else:
            return "da_verbalizzare"
    # Stato non previsto — trattiamo come intermedio per non perdere il monitoraggio
    return "da_verbalizzare"


# ------------------------------------------------------------------
# TROVA ESAME NELLA LISTA
# ------------------------------------------------------------------

def trova_esame(esami, configurazione):
    """
    Cerca l'esame giusto nella lista restituita dall'API.

    Se la configurazione ha exam_id   → cerca per ID esatto (Metodo B).
    Se la configurazione ha course_code → cerca per course_code (Metodo A):
        - Prima cerca quello con commission "In Attesa"
        - Se non lo trova, prende il più recente (per data) tra quelli promossi
    """
    nome = configurazione.get("nome", "?")

    # --- METODO B: exam_id ---
    if "exam_id" in configurazione:
        exam_id = configurazione["exam_id"]
        trovato = next((e for e in esami if e.get("exam_id") == exam_id), None)
        if trovato is None:
            log(f"⚠️ [{nome}] exam_id={exam_id} non trovato nella lista esami.")
        return trovato

    # --- METODO A: course_code ---
    course_code = configurazione["course_code"]
    candidati   = [e for e in esami if e.get("course_code") == course_code]

    if not candidati:
        log(f"⚠️ [{nome}] Nessun esame trovato con course_code={course_code}.")
        return None

    # Priorità 1: quello con commission "In Attesa"
    in_attesa = [e for e in candidati if e.get("commission") == "In Attesa"]
    if in_attesa:
        return in_attesa[0]

    # Priorità 2: il più recente per data (potrebbe essere "da_verbalizzare" o "da_confermare")
    candidati_ordinati = sorted(candidati, key=lambda e: e.get("date_exam", ""), reverse=True)
    return candidati_ordinati[0]


# ------------------------------------------------------------------
# CONTROLLO SINGOLO ESAME
# ------------------------------------------------------------------

def controlla_singolo_esame(esame_api, config):
    """
    Controlla lo stato di un esame e avvisa se è cambiato.
    """
    global stati_precedenti

    nome        = config.get("nome", "?")
    commission  = esame_api.get("commission", "")
    result      = esame_api.get("result") or ""
    voto        = esame_api.get("vote", "?")

    # Identificatore univoco per tenere traccia dello stato di questo esame
    chiave = str(esame_api.get("exam_id", nome))

    stato_attuale   = calcola_stato(commission, result)
    stato_prec      = stati_precedenti.get(chiave)

    log(f"📋 [{nome}] commission: '{commission}' | result: '{result}' | voto: {voto} | stato: {stato_attuale}")

    # Nessun cambiamento
    if stato_attuale == stato_prec:
        if stato_attuale == "in_attesa":
            log(f"⏳ [{nome}] Ancora in attesa. Nessuna azione.")
        elif stato_attuale == "da_verbalizzare":
            log(f"⏳ [{nome}] Commissione ha accettato, in attesa di verbalizzazione.")
        elif stato_attuale == "da_confermare":
            log(f"ℹ️  [{nome}] Ancora da confermare — avviso già mandato, nessun reminder.")
        return

    # Cambiamento rilevato — aggiorna lo stato e avvisa
    stati_precedenti[chiave] = stato_attuale

    if stato_attuale == "da_verbalizzare":
        log(f"📬 [{nome}] CAMBIO: commissione ha accettato. In attesa di verbalizzazione.")
        avvisa(
            f"📬 {nome} — Commissione ha accettato",
            f"Voto {voto} accettato. Aspetta la verbalizzazione del professore.",
            f"📬 <b>{nome} — Commissione ha accettato</b>\n\n"
            f"La commissione ha accettato il tuo esame con voto <b>{voto}</b>.\n\n"
            f"⏳ Ora devi aspettare che il professore <b>verbalizzi</b> il voto.\n"
            f"Quando lo fa, ricevi un altro messaggio qui con le istruzioni per confermare o rifiutare.\n\n"
            f"Non devi fare niente adesso."
        )

    elif stato_attuale == "da_confermare":
        log(f"🚨 [{nome}] CAMBIO: esame pronto per essere confermato o rifiutato!")
        avvisa(
            f"🚨 {nome} — VAI SUL SITO ADESSO!",
            f"Voto {voto} — Devi confermare o rifiutare adesso!",
            f"🚨 <b>{nome} — DEVI AGIRE ADESSO!</b>\n\n"
            f"Il professore ha verbalizzato il voto. Puoi finalmente <b>confermare o rifiutare</b>.\n\n"
            f"📊 Voto: <b>{voto}</b>\n\n"
            f"⚠️ Non aspettare troppo: di solito c'è una scadenza per accettare.\n\n"
            f"➡️ Vai sul sito adesso:\n🔗 https://lms.pegaso.multiversity.click/"
        )

    elif stato_attuale == "in_attesa":
        log(f"ℹ️  [{nome}] Tornato in stato 'In Attesa'. Continuo a monitorare.")


# ------------------------------------------------------------------
# CONTROLLO TUTTI GLI ESAMI
# ------------------------------------------------------------------

def controlla_tutti_gli_esami():
    global bearer_token

    if bearer_token is None:
        if fai_login() is None:
            return

    headers = {
        "Authorization": f"Bearer {bearer_token}",
        "Accept":        "application/json, text/plain, */*",
        "Origin":        "https://lms.pegaso.multiversity.click",
        "Referer":       "https://lms.pegaso.multiversity.click/",
        "User-Agent":    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:151.0) Gecko/20100101 Firefox/151.0",
        "Sec-Fetch-Dest": "empty",
        "Sec-Fetch-Mode": "cors",
        "Sec-Fetch-Site": "same-site",
    }

    try:
        log("🔍 Controllo esami in corso...")
        r = requests.get(ESAMI_URL, headers=headers, timeout=15)

        # Token scaduto → login automatico e riprova
        if r.status_code == 401:
            log("🔄 Token scaduto — rinnovo automatico...")
            bearer_token = None
            if fai_login() is None:
                avvisa(
                    "❌ Errore login",
                    "Lo script non riesce a loggarsi. Controlla la connessione.",
                    "❌ <b>Errore login automatico</b>\n\nLo script non riesce a loggarsi.\nControlla la connessione internet."
                )
                return
            headers["Authorization"] = f"Bearer {bearer_token}"
            r = requests.get(ESAMI_URL, headers=headers, timeout=15)

        if r.status_code != 200:
            log(f"❌ Risposta inattesa dal server: {r.status_code}")
            return

        esami = r.json().get("data", [])

        for config in ESAMI_DA_MONITORARE:
            esame_api = trova_esame(esami, config)
            if esame_api:
                controlla_singolo_esame(esame_api, config)

    except requests.exceptions.ConnectionError:
        log("❌ Errore di connessione. Controlla internet.")
    except requests.exceptions.Timeout:
        log("❌ Timeout: server troppo lento.")
    except Exception as e:
        log(f"❌ Errore imprevisto: {e}")


# ------------------------------------------------------------------
# MAIN
# ------------------------------------------------------------------

def main():
    log("=" * 60)
    log("🎓 MONITOR ESAMI PEGASO — avviato")
    log(f"⏱️  Controllo ogni {INTERVALLO_MINUTI} minuti")
    log(f"🔎 Esami monitorati: {len(ESAMI_DA_MONITORARE)}")
    for e in ESAMI_DA_MONITORARE:
        metodo = f"exam_id={e['exam_id']}" if "exam_id" in e else f"course_code={e['course_code']}"
        log(f"   • {e.get('nome', '?')} ({metodo})")
    log("🔐 Login automatico attivo — non devi fare niente")
    log("=" * 60)

    if not valida_configurazione():
        log("❌ Script fermato. Correggi la configurazione e riavvia.")
        input("Premi Invio per chiudere...")
        return

    if fai_login() is None:
        log("❌ Login iniziale fallito. Controlla le credenziali e la connessione.")
        input("Premi Invio per chiudere...")
        return

    nomi_esami = ", ".join(e.get("nome", "?") for e in ESAMI_DA_MONITORARE)
    invia_telegram(
        f"✅ <b>Monitor Esami Pegaso avviato!</b>\n\n"
        f"📋 Esami monitorati: <b>{nomi_esami}</b>\n"
        f"⏱️ Controllo ogni <b>{INTERVALLO_MINUTI} minuti</b>\n"
        f"🔐 Login automatico attivo\n\n"
        f"Riceverai un messaggio qui ad ogni cambio di stato importante."
    )
    notifica_windows("🎓 Monitor Esami avviato", f"Monitorando: {nomi_esami}")

    errori_consecutivi = 0

    while True:
        try:
            controlla_tutti_gli_esami()
            errori_consecutivi = 0
        except Exception as e:
            errori_consecutivi += 1
            log(f"❌ Errore nel ciclo principale: {e}")
            if errori_consecutivi >= 5:
                log("⚠️ 5 errori consecutivi. Attendo 10 minuti prima di riprovare.")
                time.sleep(10 * 60)
                errori_consecutivi = 0
                continue

        log(f"⏳ Prossimo controllo tra {INTERVALLO_MINUTI} minuti...")
        log("-" * 60)
        time.sleep(INTERVALLO_MINUTI * 60)


if __name__ == "__main__":
    main()
