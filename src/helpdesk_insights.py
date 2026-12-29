"""Analisa chamados de suporte exportados em CSV e gera um relatório.

Uso:
    python src/helpdesk_insights.py data/chamados-exemplo.csv
    python src/helpdesk_insights.py data/chamados-exemplo.csv --json

Colunas esperadas no CSV:
    id, categoria, prioridade, status, aberto_em, resolvido_em
Datas no formato ISO (ex.: 2026-12-01T09:30). resolvido_em pode ficar vazio
para chamados ainda abertos.
"""

import argparse
import csv
import json
import sys
from collections import Counter
from datetime import datetime

# SLA de resolução em horas, por prioridade.
SLA_HORAS = {"critica": 4, "alta": 8, "media": 24, "baixa": 72}


def parse_data(texto):
    texto = (texto or "").strip()
    if not texto:
        return None
    return datetime.fromisoformat(texto)


def carregar_chamados(caminho):
    with open(caminho, newline="", encoding="utf-8") as arquivo:
        return list(csv.DictReader(arquivo))


def analisar(chamados):
    por_categoria = Counter()
    por_prioridade = Counter()
    por_status = Counter()
    tempos_resolucao = []
    fora_do_sla = []

    for chamado in chamados:
        por_categoria[chamado["categoria"].strip().lower()] += 1
        prioridade = chamado["prioridade"].strip().lower()
        por_prioridade[prioridade] += 1
        por_status[chamado["status"].strip().lower()] += 1

        aberto = parse_data(chamado.get("aberto_em"))
        resolvido = parse_data(chamado.get("resolvido_em"))
        if aberto and resolvido:
            horas = (resolvido - aberto).total_seconds() / 3600
            tempos_resolucao.append(horas)
            limite = SLA_HORAS.get(prioridade)
            if limite is not None and horas > limite:
                fora_do_sla.append(
                    {"id": chamado["id"], "prioridade": prioridade,
                     "horas": round(horas, 1), "sla_horas": limite}
                )

    media = (sum(tempos_resolucao) / len(tempos_resolucao)
             if tempos_resolucao else 0.0)
    return {
        "total": len(chamados),
        "por_categoria": dict(por_categoria.most_common()),
        "por_prioridade": dict(por_prioridade.most_common()),
        "por_status": dict(por_status.most_common()),
        "resolvidos": len(tempos_resolucao),
        "tempo_medio_resolucao_horas": round(media, 1),
        "fora_do_sla": fora_do_sla,
    }


def relatorio_markdown(resumo):
    linhas = [
        "# Relatório de chamados",
        "",
        f"- Total: **{resumo['total']}**",
        f"- Resolvidos: **{resumo['resolvidos']}**",
        f"- Tempo médio de resolução: "
        f"**{resumo['tempo_medio_resolucao_horas']}h**",
        f"- Fora do SLA: **{len(resumo['fora_do_sla'])}**",
        "",
        "## Por categoria",
    ]
    linhas += [f"- {nome}: {qtd}"
               for nome, qtd in resumo["por_categoria"].items()]
    linhas += ["", "## Por prioridade"]
    linhas += [f"- {nome}: {qtd}"
               for nome, qtd in resumo["por_prioridade"].items()]
    if resumo["fora_do_sla"]:
        linhas += ["", "## Chamados fora do SLA"]
        linhas += [
            f"- #{item['id']} ({item['prioridade']}): {item['horas']}h "
            f"(SLA de {item['sla_horas']}h)"
            for item in resumo["fora_do_sla"]
        ]
    return "\n".join(linhas)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", help="arquivo CSV de chamados")
    parser.add_argument("--json", action="store_true",
                        help="imprime o resumo em JSON em vez de Markdown")
    args = parser.parse_args(argv)

    resumo = analisar(carregar_chamados(args.csv))
    print(json.dumps(resumo, ensure_ascii=False, indent=2)
          if args.json else relatorio_markdown(resumo))
    return 0


if __name__ == "__main__":
    sys.exit(main())
