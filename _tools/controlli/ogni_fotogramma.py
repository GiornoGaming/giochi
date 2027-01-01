"""
Controllo "ogni-fotogramma": niente lavoro pesante dentro Tick, nel C++ di un gioco.

    python _tools/controlli/ogni_fotogramma.py <cartella del gioco o dei sorgenti>
    python _tools/controlli/ogni_fotogramma.py --prova

Parte da ogni Tick e segue le funzioni dello stesso progetto che ricevono il tempo del fotogramma (Dt):
sono quelle che girano sempre. Guarda solo le righe che non stanno dietro un "if": cio' che succede a un
tasto premuto o una volta sola va bene. Vale anche per le righe prima di un "SetActorTickEnabled(false)"
sempre eseguito, che sono le ultime, e per le funzioni Auto..., cioe' le prove automatiche.
Blocca (uscita 1): caricare asset, creare oggetti o attori, leggere e scrivere file.
Avvisa: cercare attori in tutto il livello. Con pochi attori costa poco; con centinaia si tiene una lista.
Se una riga va bene cosi', si scrive sulla stessa riga: // ogni fotogramma: <motivo>
Non vede i Blueprint e non misura i tempi: il costo vero si legge con "stat unit" (scheda 12).
"""
import os
import re
import sys
import tempfile

PESANTI = {
    "carica un asset": r"\b(?:Static)?LoadObject\s*<|\bLoadSynchronous\s*\(|\bStaticLoad\w+\s*\(",
    "crea un oggetto o un attore": r"\bNewObject\s*<|\bSpawnActor\w*\s*<|\bCreate(?:AndSet)?(?:Dynamic)?MaterialInstance\w*\s*\(|\bUMaterialInstanceDynamic::Create\s*\(",
    "legge o scrive un file": r"\bFFileHelper::|\bTryUpdateDefaultConfigFile\s*\(|\bSaveGameToSlot\s*\(",
}
RICERCHE = r"\bTActorIterator\s*<|\bGetAllActors\w*\s*\("
GIUSTIFICATA = re.compile(r"//\s*ogni fotogramma:\s*\S")
ULTIMO_GIRO = re.compile(r"\bSetActorTickEnabled\s*\(\s*false\s*\)")
FUNZIONE = re.compile(r"^[\w:<>*&\s]*?\b(\w+)::(\w+)\s*\([^;{]*\)\s*(?:const\s*)?(?:\{|$)")


def senza_testi(riga):
    """La riga senza stringhe ne' commenti: dentro ci possono essere graffe e nomi di funzioni."""
    return re.sub(r"//.*", "", re.sub(r'"(?:\\.|[^"\\])*"', '""', riga))


def funzioni(percorso):
    """{(classe, nome): [(numero, riga)]} con i corpi delle funzioni di un file .cpp."""
    trovate, nome, corpo, livello, aperta = {}, None, [], 0, False
    with open(percorso, encoding="utf-8-sig", errors="replace") as f:
        for numero, riga in enumerate(f, 1):
            pulita = senza_testi(riga)
            if nome is None:
                m = FUNZIONE.match(pulita) if pulita[:1].strip() else None
                if not m:
                    continue
                nome, corpo, livello, aperta = m.groups(), [], 0, False
            corpo.append((numero, riga.rstrip("\n")))
            livello += pulita.count("{") - pulita.count("}")
            aperta = aperta or "{" in pulita
            if aperta and livello <= 0:
                trovate.setdefault(nome, []).extend(corpo)
                nome = None
    return trovate


def sempre_eseguite(corpo):
    """Le righe che girano a ogni chiamata: fuori dai blocchi e dalle righe rette da if, else, switch o case."""
    blocchi, in_attesa = [], False
    for numero, riga in corpo:
        pulita = senza_testi(riga).strip()
        condizione = bool(re.match(r"(?:\}\s*)?(?:if|else|switch|case|default)\b", pulita))
        if not (any(blocchi) or condizione or in_attesa) or (re.match(r"if\b", pulita) and not any(blocchi) and not in_attesa):
            # di una riga "if (...) azione;" gira sempre solo la condizione
            yield numero, riga, condizione
        for segno in pulita:
            if segno == "{":
                blocchi.append(condizione or in_attesa)
                condizione = in_attesa = False
            elif segno == "}" and blocchi:
                blocchi.pop()
        # "if (...)" a capo: regge la riga dopo
        in_attesa = condizione and not pulita.endswith((";", "}", "{"))


def solo_condizione(riga):
    """La parte fra le parentesi di un if: l'unica che gira sempre."""
    inizio = riga.find("(")
    livello = 0
    for i, segno in enumerate(riga[inizio:], inizio):
        livello += (segno == "(") - (segno == ")")
        if livello == 0:
            return riga[inizio:i + 1]
    return riga[inizio:]


def controlla(radice):
    tutte, dove = {}, {}
    for cartella, sotto, file in os.walk(radice):
        sotto[:] = [s for s in sotto if s not in ("Intermediate", "Binaries", "Saved", "DerivedDataCache", ".git", "Plugins")]
        for nome in sorted(file):
            if nome.endswith(".cpp"):
                percorso = os.path.join(cartella, nome)
                for chiave, corpo in funzioni(percorso).items():
                    tutte[chiave], dove[chiave] = corpo, os.path.relpath(percorso, radice)

    errori, avvisi = [], []
    da_vedere = [chiave for chiave in tutte if chiave[1] in ("Tick", "TickComponent", "NativeTick")]
    viste = set()
    while da_vedere:
        chiave = da_vedere.pop()
        if chiave in viste:
            continue
        viste.add(chiave)
        for _, riga in tutte[chiave]:
            for nome in re.findall(r"(?<![\w.>:])(\w+)\s*\(\s*Dt\b", senza_testi(riga)):
                if (chiave[0], nome) in tutte and not re.match(r"Auto[A-Z]", nome):
                    da_vedere.append((chiave[0], nome))
        righe = list(sempre_eseguite(tutte[chiave]))
        spento = max((n for n, riga, condizione in righe if not condizione and ULTIMO_GIRO.search(senza_testi(riga))), default=0)
        for numero, riga, condizione in righe:
            if numero < spento:
                continue
            if GIUSTIFICATA.search(riga):
                continue
            testo = solo_condizione(senza_testi(riga)) if condizione else senza_testi(riga)
            posto = f"{dove[chiave]}:{numero} ({chiave[0]}::{chiave[1]})"
            errori += [f"{posto} {cosa}" for cosa, schema in PESANTI.items() if re.search(schema, testo)]
            if re.search(RICERCHE, testo):
                avvisi.append(f"{posto} cerca attori in tutto il livello")
    return viste, errori, avvisi


def stampa(radice):
    viste, errori, avvisi = controlla(radice)
    for riga in avvisi:
        print("avviso  ", riga)
    for riga in errori:
        print("BLOCCO  ", riga)
    print(f"ogni-fotogramma: {len(viste)} funzioni seguite, {len(errori)} blocchi, {len(avvisi)} avvisi")
    if not viste:
        print("nessun Tick trovato: cartella giusta?")
        return 2
    return 1 if errori else 0


def prova():
    sorgente = """\
void AProva::Tick(float Dt)
{
	Super::Tick(Dt);
	if (bTasto) LoadObject<UStaticMesh>(nullptr, TEXT("{"));
	if (bTasto)
	{
		NewObject<UPointLightComponent>(this);
	}
	if (bTasto)
		NewObject<UPointLightComponent>(this);
	Muovi(Dt);
	if (bVicino) {} else Cammina(Dt);
	AutoGiro(Dt);
	Apri();
}

void AProva::AutoGiro(float Dt)
{
	LoadObject<USoundBase>(nullptr, *Nome);
}

void AAltro::Tick(float Dt)
{
	if (Tempo < 5.f) return;
	FFileHelper::SaveStringToFile(Misure, *Nome);
	SetActorTickEnabled(false);
}

void AProva::Muovi(float Dt)
{
	for (int32 I = 0; I < 3; ++I)
	{
		GetWorld()->SpawnActor<AActor>();
	}
	LoadObject<USoundBase>(nullptr, *Nome);	// ogni fotogramma: resta in memoria
}

void AProva::Cammina(float Dt)
{
	for (TActorIterator<AActor> It(GetWorld()); It; ++It) Conta++;
	// FFileHelper::SaveStringToFile commentato
}

void AProva::Apri()
{
	LoadObject<USoundBase>(nullptr, *Nome);
}
"""
    with tempfile.TemporaryDirectory() as t:
        with open(os.path.join(t, "Prova.cpp"), "w", encoding="utf-8") as f:
            f.write(sorgente)
        viste, errori, avvisi = controlla(t)
    attesi = [
        ({nome for _, nome in viste} == {"Tick", "Muovi", "Cammina"}, f"funzioni seguite: {viste}"),
        (len(errori) == 1 and "AProva::Muovi" in errori[0], f"errori: {errori}"),
        (len(avvisi) == 1 and "AProva::Cammina" in avvisi[0], f"avvisi: {avvisi}"),
    ]
    sbagliati = [messaggio for giusto, messaggio in attesi if not giusto]
    print("\n".join(sbagliati) or "ogni-fotogramma: prova superata")
    return 1 if sbagliati else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(prova() if sys.argv[1] == "--prova" else stampa(sys.argv[1]))
