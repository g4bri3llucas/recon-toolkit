"""
banner.py - Identificacao de servico e versao (banner grabbing).

Tenta descobrir qual programa esta rodando numa porta aberta, lendo
a mensagem de identificacao ("banner") que o servico manda, ou
provocando uma resposta quando ele nao fala primeiro (como o HTTP).
"""

import socket

# Algumas portas exigem que a gente fale primeiro, em vez de so
# escutar. Aqui guardo o que mandar para cada uma dessas portas.
SONDAS_HTTP = {80, 8080, 8000, 443}


def pegar_banner(host, porta, timeout=2):
    """
    Conecta numa porta e tenta capturar o banner do servico.

    Retorna o texto do banner (sem espacos nas pontas), ou uma
    string vazia se nao foi possivel capturar nada.
    """
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(timeout)
            s.connect((host, porta))

            if porta in SONDAS_HTTP:
                # Servicos web normalmente nao falam primeiro. Mando
                # uma requisicao HTTP minima para provocar uma resposta,
                # que costuma incluir o cabecalho "Server:".
                pedido = f"HEAD / HTTP/1.1\r\nHost: {host}\r\nConnection: close\r\n\r\n"
                s.sendall(pedido.encode())

            # Le ate 1024 bytes de resposta. A maioria dos banners e
            # bem curta, entao isso e mais do que suficiente.
            dados = s.recv(1024)
            return dados.decode(errors="replace").strip()

    except (socket.timeout, ConnectionRefusedError, OSError):
        # Timeout: o servico nao mandou nada dentro do tempo limite.
        # ConnectionRefusedError/OSError: a porta fechou ou recusou
        # a conexao entre a varredura e esta etapa.
        return ""


def identificar_servicos(host, portas):
    """
    Recebe uma lista de portas (ja sabidamente abertas) e devolve um
    dicionario {porta: banner} com o que foi encontrado em cada uma.
    """
    resultado = {}
    for porta in portas:
        resultado[porta] = pegar_banner(host, porta)
    return resultado


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 3:
        print("Uso: python3 banner.py <host> <porta1> [porta2] [porta3] ...")
        sys.exit(1)

    alvo = sys.argv[1]
    portas = [int(p) for p in sys.argv[2:]]

    for porta, banner in identificar_servicos(alvo, portas).items():
        if banner:
            # Banners com varias linhas (como o HTTP) ficam feios
            # impressos direto; mostro so a primeira linha aqui.
            primeira_linha = banner.splitlines()[0] if banner else ""
            print(f"{porta}/tcp: {primeira_linha}")
        else:
            print(f"{porta}/tcp: (sem banner)")
