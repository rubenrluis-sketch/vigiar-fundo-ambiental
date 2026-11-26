import urllib.request
import os

TOPICO_NTFY = "aviso_carro_eletrico_84920"

URLS = [
    "https://www.fundoambiental.pt/",
    "https://www.fundoambiental.pt/apoios-2026.aspx",
    "https://www.fundoambiental.pt/apoios-2027.aspx"
]

PALAVRAS_CHAVE = [
    "emissões nulas",
    "emissoes nulas",
    "mobilidade verde",
    "veículos elétricos",
    "veiculos eletricos",
    "apoios-2027"
]

FICHEIRO_ESTADO = "ja_avisado.txt"

# Se já enviou alerta antes, não volta a repetir
if os.path.exists(FICHEIRO_ESTADO):
    print("Alerta já enviado anteriormente.")
    exit(0)

def enviar_alerta(mensagem, link):
    req = urllib.request.Request(
        f"https://ntfy.sh/{TOPICO_NTFY}",
        data=mensagem.encode("utf-8"),
        headers={
            "Title": "Fundo Ambiental: Novo Aviso!",
            "Priority": "urgent",
            "Click": link,
            "Tags": "car,rotating_light"
        }
    )
    urllib.request.urlopen(req)
    with open(FICHEIRO_ESTADO, "w") as f:
        f.write(mensagem)

for url in URLS:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        html = urllib.request.urlopen(req, timeout=15).read().decode("utf-8", errors="ignore").lower()

        if "apoios-2027" in url and "404" not in html and "página não encontrada" not in html:
            enviar_alerta("A página Apoios 2027 já está ativa no Fundo Ambiental!", url)
            break

        if "2026" in html:
            for palavra in PALAVRAS_CHAVE:
                if palavra in html:
                    enviar_alerta(f"Detetada referência a '{palavra}' e '2027' no Fundo Ambiental!", url)
                    break
    except Exception:
        pass
