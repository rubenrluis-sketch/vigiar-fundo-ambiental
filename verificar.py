import urllib.request
import hashlib
import re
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

MAX_AVISOS_POR_NOVIDADE = 3
FICHEIRO_ESTADO = "ja_avisado.txt"

# Lê o histórico no formato: assinatura_da_pagina|vezes_enviado
historico = {}
if os.path.exists(FICHEIRO_ESTADO):
    with open(FICHEIRO_ESTADO, "r", encoding="utf-8") as f:
        for linha in f:
            partes = linha.strip().split("|")
            if len(partes) == 2:
                historico[partes[0]] = int(partes[1])

def guardar_historico():
    with open(FICHEIRO_ESTADO, "w", encoding="utf-8") as f:
        for assinatura, contagem in sorted(historico.items()):
            f.write(f"{assinatura}|{contagem}\n")

def limpar_texto(html):
    # Remove scripts, estilos e espaços extra para comparar apenas o texto real da página
    sem_scripts = re.sub(r"<(script|style).*?>.*?</\1>", "", html, flags=re.DOTALL)
    texto = re.sub(r"<[^>]+>", " ", sem_scripts)
    return " ".join(texto.split())

def enviar_alerta(assinatura, mensagem, link):
    vezes = historico.get(assinatura, 0)
    if vezes >= MAX_AVISOS_POR_NOVIDADE:
        return

    numero_aviso = vezes + 1
    req = urllib.request.Request(
        f"https://ntfy.sh/{TOPICO_NTFY}",
        data=f"[{numero_aviso}/{MAX_AVISOS_POR_NOVIDADE}] {mensagem}".encode("utf-8"),
        headers={
            "Title": "Fundo Ambiental: Novo Aviso!",
            "Priority": "urgent",
            "Click": link,
            "Tags": "car,rotating_light"
        }
    )
    urllib.request.urlopen(req)
    historico[assinatura] = numero_aviso
    guardar_historico()

for url in URLS:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        html = urllib.request.urlopen(req, timeout=15).read().decode("utf-8", errors="ignore").lower()
        texto_limpo = limpar_texto(html)

        # Cria uma assinatura única do conteúdo atual da página
        assinatura_pagina = hashlib.md5(f"{url}:{texto_limpo}".encode("utf-8")).hexdigest()

        if "apoios-2027" in url and "404" not in texto_limpo and "página não encontrada" not in texto_limpo:
            enviar_alerta(assinatura_pagina, "A página Apoios 2027 já está ativa no Fundo Ambiental!", url)
            continue

        if "2027" in texto_limpo:
            for palavra in PALAVRAS_CHAVE:
                if palavra in texto_limpo:
                    enviar_alerta(
                        assinatura_pagina,
                        f"Novidade no Fundo Ambiental ('{palavra}' e '2027')!",
                        url
                    )
                    break
    except Exception:
        pass
