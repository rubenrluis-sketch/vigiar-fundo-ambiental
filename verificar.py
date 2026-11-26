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

if os.path.exists(FICHEIRO_ESTADO):
    print("PARADO: O ficheiro ja_avisado.txt existe.")
    exit(0)

def enviar_alerta(mensagem, link):
    print(f"A ENVIAR ALERTA para {TOPICO_NTFY}: {mensagem}")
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
    resp = urllib.request.urlopen(req)
    print(f"RESPOSTA NTFY: {resp.status}")
    with open(FICHEIRO_ESTADO, "w") as f:
        f.write(mensagem)

for url in URLS:
    try:
        print(f"A verificar: {url}")
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        html = urllib.request.urlopen(req, timeout=15).read().decode("utf-8", errors="ignore").lower()
        print(f"Tamanho da pagina lida: {len(html)} caracteres")

        # Teste temporario com 2026
        if "2026" in html:
            print("Encontrou '2026' na pagina!")
            for palavra in PALAVRAS_CHAVE:
                if palavra in html:
                    print(f"Encontrou palavra-chave: {palavra}")
                    enviar_alerta(f"Teste: '{palavra}' e '2026' no Fundo Ambiental!", url)
                    break
            else:
                print("Nenhuma palavra-chave encontrada nesta pagina.")
    except Exception as e:
        print(f"ERRO ao ler {url}: {e}")
