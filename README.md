# Helpdesk Insights (Python)

[![CI](https://github.com/juanloiola/helpdesk-insights-python/actions/workflows/ci.yml/badge.svg)](https://github.com/juanloiola/helpdesk-insights-python/actions/workflows/ci.yml)

Projeto de estudo que analisa chamados de suporte exportados em CSV e gera um
relatório com volume por categoria/prioridade/status, tempo médio de resolução
e chamados fora do SLA.

A ideia nasceu da minha rotina de suporte N2: em vez de montar essas contas na
mão numa planilha, o script lê a exportação e devolve o resumo pronto.

## Como executar

Requer Python 3.10+ (só biblioteca padrão, sem instalar nada).

```bash
python src/helpdesk_insights.py data/chamados-exemplo.csv
python src/helpdesk_insights.py data/chamados-exemplo.csv --json
python -m unittest discover tests
```

## Formato do CSV

```csv
id,categoria,prioridade,status,aberto_em,resolvido_em
1,rede,alta,resolvido,2026-12-01T09:00,2026-12-01T12:30
```

Prioridades reconhecidas e SLA de resolução: `critica` 4h, `alta` 8h,
`media` 24h, `baixa` 72h. Chamados sem `resolvido_em` contam no volume, mas
não no tempo médio nem no SLA.

## O que pratiquei

- Leitura de CSV e datas com a biblioteca padrão (`csv`, `datetime`)
- Agrupamento com `collections.Counter`
- CLI com `argparse` e saída em Markdown ou JSON
- Testes automatizados com `unittest`

## Próximos passos

- [ ] Exportar o relatório para arquivo `.md`
- [ ] Filtrar por período (`--de` / `--ate`)
- [ ] Ler também exportações em `.xlsx`
