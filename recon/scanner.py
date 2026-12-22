"""
scanner.py - Varredura de portas TCP.

Modulo responsavel por descobrir quais portas de um host estao
abertas, tentando estabelecer uma conexao TCP com cada uma.
"""

import socket
from concurrent.futures import ThreadPoolExecutor, as_completed


def porta_esta_aberta(host, porta, timeout=0.5):
    """
    Tenta conectar numa porta especifica do host.

    Retorna True se a conexao for aceita (porta aberta), ou False
    caso contrario (porta fechada, filtrada, ou o host nao respondeu
    a tempo).
    """
    # Cria um socket TCP (SOCK_STREAM) usando IPv4 (AF_INET).
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        # Define um tempo limite de espera pela conexao. Sem isso, o
        # programa poderia travar esperando uma porta que nunca
        # responde.
        s.settimeout(timeout)
        try:
            # connect_ex tenta conectar e devolve 0 se der certo,
            # ou um codigo de erro caso contrario. E diferente do
            # connect() comum, que lanca uma excecao em caso de erro.
            resultado = s.connect_ex((host, porta))
            return resultado == 0
        except socket.error:
            return False


def escanear_portas(host, portas, max_threads=100):
    """
    Varre uma lista de portas de um host, em paralelo, e devolve
    somente as que estao abertas.

    Usar varias "threads" (tarefas rodando ao mesmo tempo) acelera
    muito o processo: testar 1000 portas uma de cada vez seria lento,
    mas testar 100 por vez reduz o tempo total bastante.
    """
    portas_abertas = []

    # ThreadPoolExecutor gerencia um grupo de threads para mim. Cada
    # uma roda porta_esta_aberta() para uma porta diferente, ao mesmo
    # tempo.
    with ThreadPoolExecutor(max_workers=max_threads) as executor:
        # Prepara todas as tarefas: uma chamada de porta_esta_aberta
        # por porta, guardando qual porta cada tarefa representa.
        tarefas = {
            executor.submit(porta_esta_aberta, host, porta): porta
            for porta in portas
        }

        # as_completed devolve cada tarefa assim que ela termina,
        # nao necessariamente na ordem em que foram criadas.
        for tarefa in as_completed(tarefas):
            porta = tarefas[tarefa]
            if tarefa.result():
                portas_abertas.append(porta)

    # Ordena o resultado, ja que as threads podem terminar fora de
    # ordem.
    return sorted(portas_abertas)


if __name__ == "__main__":
    # Bloco de teste rapido: roda so quando o arquivo e executado
    # diretamente (nao quando e importado por outro modulo).
    import sys

    if len(sys.argv) < 2:
        print("Uso: python3 scanner.py <host> [porta_inicial] [porta_final]")
        sys.exit(1)

    alvo = sys.argv[1]
    inicio = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    fim = int(sys.argv[3]) if len(sys.argv) > 3 else 1024

    print(f"Escaneando {alvo}, portas {inicio}-{fim}...")
    abertas = escanear_portas(alvo, range(inicio, fim + 1))

    if abertas:
        print("Portas abertas encontradas:")
        for p in abertas:
            print(f"  {p}/tcp")
    else:
        print("Nenhuma porta aberta encontrada nesse intervalo.")
