"""Screenshot per il README: avvia PostaReader su un archivio e salva mail.png (prima mail) e calendario.png.

Uso:  python tests/strumenti/screenshot_readme.py ARCHIVIO CARTELLA_PNG
      (ARCHIVIO di solito creato con crea_archivio_demo.py; QT_QPA_PLATFORM=offscreen per farlo senza finestra)
Toglie il numero di versione dal titolo, così le immagini non invecchiano a ogni rilascio.
"""
import os
import sys
if len(sys.argv) != 3:
    sys.exit(__doc__)
src_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "PostaReader.py")
archivio, out_dir = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
os.makedirs(out_dir, exist_ok=True)
src = open(src_path, encoding="utf-8").read()
src = src.replace('f"{VERSIONE_APP} · posta archiviata', 'f"posta archiviata')
sys.argv = [src_path, archivio]
src = src.replace("    sys.exit(app.exec())", f"""    finestra.resize(1400, 860)
    import os
    OUT = {out_dir!r}
    def _tab():
        return finestra.tabs.widget(finestra.tabs.count() - 1)
    def _pulisci():
        w = QApplication.focusWidget()
        if w is not None:
            w.clearFocus()
    def _passo1():
        t = _tab()
        t.tabella_mail.selectRow(0)
        QTimer.singleShot(3500, _passo2)
    def _passo2():
        _pulisci(); finestra.grab().save(os.path.join(OUT, "mail.png"))
        t = _tab()
        for r in range(t.lista_sezioni.count()):
            if t.lista_sezioni.item(r).text().startswith("Calendario"):
                t.lista_sezioni.setCurrentRow(r)
        QTimer.singleShot(1500, _passo3)
    def _passo3():
        t = _tab()
        t.tabella_elementi.selectRow(t.tabella_elementi.rowCount() - 1)
        QTimer.singleShot(3500, _passo4)
    def _passo4():
        _pulisci(); finestra.grab().save(os.path.join(OUT, "calendario.png"))
        app.quit()
    QTimer.singleShot(9000, _passo1)
    app.exec()""")
exec(compile(src, src_path, "exec"), {"__name__": "__main__", "__file__": src_path})
