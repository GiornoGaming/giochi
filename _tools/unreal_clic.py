# Clic su un elemento dell'interfaccia di Unreal cercato per testo, senza prendere lo schermo.
# Uso via MCP execute_python:
#   TESTO = "Selezione"; FINESTRA = "MHC_Guardiano"; exec(open(r"D:/ai/GIOCHI/_tools/unreal_clic.py").read()); await clicca()
# Usa i toolset WidgetFinder e WidgetExecutor dell'MCP di Unreal 5.9 (StartService va chiamato una volta per sessione).

async def clicca(testo=None, finestra=None, indice=0, tipo=None):
    testo = testo or globals().get("TESTO")
    finestra = finestra or globals().get("FINESTRA")
    parti = [f"text({testo})"]
    if finestra:
        parti.append(f"windowtitle({finestra})")
    if tipo:
        parti.append(f"isa({tipo})")
    q = await call_tool('WidgetFinder.WidgetFinderSubsystem.Query',
                        request={'query': 'and(' + ', '.join(parti) + ')', 'limit': 20})
    visibili = [r for r in q['results'] if r['bVisible']]
    if len(visibili) <= indice:
        return {'esito': 'non trovato', 'trovati': q['totalMatchCount']}
    r = await call_tool('WidgetExecutor.WidgetExecutorSubsystem.Click', request={'ref': visibili[indice]['ref']})
    return {'esito': r['result'], 'errore': r['errorMessage'], 'visibili': len(visibili)}
