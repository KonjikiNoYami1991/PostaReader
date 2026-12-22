"""Verifica delle firme digitali: .p7m (CAdES) e PDF (PAdES) firmati con un certificato di prova generato al volo.

Controlla che la firma integra risulti integra, che un byte cambiato la renda non integra e che un certificato
autofirmato (non in nessuna Trusted List) non risulti mai valido. Nessun documento o certificato reale.
"""
import io
import os
import datetime
import http.server
import threading
from _comune import carica, Esito, salta

m = carica()
if not m.P7M_LIBRERIE_OK:
    salta(f"librerie del P7MReader mancanti ({m.P7M_LIBRERIE_ERRORE})")
m.IMP.d["revoca"] = False        # certificato di prova: niente OCSP/CRL in rete

from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.serialization import pkcs7

chiave = rsa.generate_private_key(public_exponent=65537, key_size=2048)
nome = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "Firmatario di prova"),
                  x509.NameAttribute(NameOID.COUNTRY_NAME, "IT")])
adesso = datetime.datetime.now(datetime.timezone.utc)
cert = (x509.CertificateBuilder().subject_name(nome).issuer_name(nome).public_key(chiave.public_key())
        .serial_number(x509.random_serial_number()).not_valid_before(adesso - datetime.timedelta(days=1))
        .not_valid_after(adesso + datetime.timedelta(days=30))
        .add_extension(x509.KeyUsage(True, True, False, False, False, False, False, False, False), critical=True)
        .sign(chiave, hashes.SHA256()))

esito = Esito()


def controlla_documento(etichetta, nome_file, dati, integra):
    r = m.verifica_documento(nome_file, dati)
    esito.controlla(f"{etichetta}: nessun errore di lettura ({r.errore or 'ok'})", not r.errore)
    esito.controlla(f"{etichetta}: una firma trovata", len(r.firme) == 1)
    if r.firme:
        f = r.firme[0]
        esito.controlla(f"{etichetta}: integrità {'sì' if integra else 'no'} (risulta {f.integrita})", f.integrita is integra)
        esito.controlla(f"{etichetta}: firmatario letto dal certificato", "Firmatario di prova" in f.firmatario)
    esito.controlla(f"{etichetta}: certificato autofirmato mai «ok» (stato {r.stato})", r.stato != "ok")
    return r


# --- .p7m (CAdES, contenuto incluso) ---
documento = b"Documento di prova per PostaReader.\n" * 20
p7m = (pkcs7.PKCS7SignatureBuilder().set_data(documento).add_signer(cert, chiave, hashes.SHA256())
       .sign(serialization.Encoding.DER, []))
r = controlla_documento("p7m integro", "documento.txt.p7m", p7m, True)
esito.controlla("p7m: formato riconosciuto", "CAdES" in r.formato or "p7m" in r.formato.lower())
alterato = p7m.replace(b"Documento di prova", b"Documento di pr0va", 1)
controlla_documento("p7m alterato", "documento.txt.p7m", alterato, False)

# --- PDF (PAdES) ---
if not m.PDF_OK:
    print("SALTATO: PDF (manca pyhanko)")
else:
    from pyhanko.sign import signers
    from pyhanko.pdf_utils.incremental_writer import IncrementalPdfFileWriter
    from pyhanko.pdf_utils.writer import PdfFileWriter
    from pyhanko.pdf_utils import generic
    from pyhanko_certvalidator.registry import SimpleCertificateStore
    from asn1crypto import keys as a_keys, x509 as a_x509

    w = PdfFileWriter()
    w.insert_page(generic.DictionaryObject({
        generic.NameObject("/Type"): generic.NameObject("/Page"),
        generic.NameObject("/MediaBox"): generic.ArrayObject([generic.NumberObject(x) for x in (0, 0, 595, 842)]),
    }))
    base = io.BytesIO()
    w.write(base)
    base.seek(0)
    firmatario = signers.SimpleSigner(
        signing_cert=a_x509.Certificate.load(cert.public_bytes(serialization.Encoding.DER)),
        signing_key=a_keys.PrivateKeyInfo.load(chiave.private_bytes(
            serialization.Encoding.DER, serialization.PrivateFormat.PKCS8, serialization.NoEncryption())),
        cert_registry=SimpleCertificateStore())
    pdf = signers.sign_pdf(IncrementalPdfFileWriter(base), signers.PdfSignatureMetadata(field_name="Firma1"),
                           signer=firmatario).getvalue()
    r = controlla_documento("PDF integro", "documento.pdf", pdf, True)
    esito.controlla("PDF: formato riconosciuto", "PAdES" in r.formato or "PDF" in r.formato)
    # cambia un byte dentro l'intervallo firmato (la MediaBox, all'inizio del file)
    alterato = pdf.replace(b"595", b"596", 1)
    controlla_documento("PDF alterato", "documento.pdf", alterato, False)

# --- Download di liste e certificati: una risposta senza fine si ferma al limite (server HTTP locale) ---
class Infinito(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        try:
            while True:
                self.wfile.write(b"x" * 65536)
        except OSError:
            pass                    # il programma ha chiuso la connessione: è quello che si vuole

    def log_message(self, *_):
        pass


os.environ["no_proxy"] = "127.0.0.1"
server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Infinito)
server.daemon_threads = True
threading.Thread(target=server.serve_forever, daemon=True).start()
scaricati = m.scarica_url(f"http://127.0.0.1:{server.server_port}/ca.cer", 10, massimo=1_000_000)
esito.controlla(f"download senza fine fermato al limite ({len(scaricati)} byte)", len(scaricati) == 1_000_000)
server.shutdown()

esito.fine()
