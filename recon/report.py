"""
report.py - Geracao de relatorio em Markdown.

Recebe os resultados da varredura e do banner grabbing e monta um
documento Markdown organizado, pronto para ser salvo ou compartilhado.
"""

from datetime import datetime


def gerar_relatorio(host, resultados):
    """
    Monta o texto completo do relatorio em Markdown.

    'resultados' e um dicionario no formato {porta: banner}, onde
    banner pode ser uma string vazia se nada foi capturado.
    """
    agora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    linhas = [
        f"# Relatorio de Reconhecimento - {host}",
        "",
        f"**Gerado em:** {agora}",
        f"**Portas abertas encontradas:** {len(resultados)}",
        "",
        "## Portas e Servicos",
        "",
        "| Porta | Servico identificado |",
        "|-------|------------------------|",
    ]

    # Ordena pela porta, para o relatorio sair sempre na mesma ordem.
    for porta in sorted(resultados.keys()):
        banner = resultados[porta]

        if banner:
            # Markdown usa "|" para separar colunas da tabela, entao
            # troco qualquer "|" que aparecer dentro do banner por
            # um caractere parecido, para nao quebrar a tabela.
            # Tambem pego so a primeira linha, para banners com
            # varias linhas (como respostas HTTP) nao baguncarem a
            # tabela.
            primeira_linha = banner.splitlines()[0].replace("|", "¦")
            servico = primeira_linha
        else:
            servico = "_(nao identificado)_"

        linhas.append(f"| {porta}/tcp | {servico} |")

    linhas.append("")
    linhas.append("---")
    linhas.append("")
    linhas.append(
        "_Relatorio gerado automaticamente pelo recon-toolkit. "
        "Servicos que usam protocolos binarios (como Telnet ou MySQL) "
        "podem aparecer com caracteres ilegiveis, pois a ferramenta "
        "captura a resposta crua do servico._"
    )

    return "\n".join(linhas)


def salvar_relatorio(texto, caminho):
    """Salva o texto do relatorio num arquivo."""
    with open(caminho, "w", encoding="utf-8") as arquivo:
        arquivo.write(texto)


if __name__ == "__main__":
    # Teste rapido com dados de exemplo, sem precisar escanear nada
    # de verdade.
    exemplo = {
        21: "220 (vsFTPd 2.3.4)",
        22: "SSH-2.0-OpenSSH_4.7p1 Debian-8ubuntu1",
        23: "",
    }
    texto = gerar_relatorio("172.18.0.2", exemplo)
    print(texto)
