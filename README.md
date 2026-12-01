
# Simulador de Busca em Redes P2P

Trabalho desenvolvido para a disciplina de Computação Distribuída da Universidade de Fortaleza (UNIFOR).

## Objetivo

Comparar o desempenho dos algoritmos Flooding e Random Walk em redes P2P não estruturadas, considerando diferentes topologias, quantidades de nós e valores de TTL, sem utilização de cache.

## Algoritmos implementados

- **Flooding:** encaminha mensagens de busca para múltiplos vizinhos, proporcionando maior cobertura da rede.
- **Random Walk:** encaminha mensagens para um vizinho escolhido aleatoriamente a cada salto, reduzindo o custo de comunicação.

## Execução

Instalar as dependências:

```bash
pip install -r requirements.txt
```

Executar o simulador:

```bash
python -m src.main
```

Executar os experimentos:

```bash
python -m experiments.benchmark
```

Executar os testes automatizados:

```bash
python -m pytest -v
```

## Configuração dos experimentos

| Parâmetro | Valores |
|---|---|
| Algoritmos | Flooding e Random Walk |
| Topologias | Anel, estrela, malha completa e aleatória |
| Quantidade de nós | 12, 50 e 100 |
| TTL | 2, 5 e 10 |
| Repetições por cenário | 30 |
| Semente aleatória | 42 |
| Cache | Não utilizado |
| Total de cenários | 72 |
| Total de buscas | 2.160 |

Os algoritmos foram executados utilizando as mesmas redes, origens, recursos procurados e valores de TTL.

Cada recurso foi armazenado em um único nó, e todas as consultas experimentais procuraram recursos existentes em nós diferentes da origem.

## Resultados gerais

| Métrica | Flooding | Random Walk |
|---|---:|---:|
| Total de buscas | 1.080 | 1.080 |
| Buscas bem-sucedidas | 827 | 140 |
| Buscas malsucedidas | 253 | 940 |
| Taxa de sucesso | 76,57% | 12,96% |
| Total de mensagens | 534.164 | 6.107 |
| Média de mensagens | 494,60 | 5,65 |
| Média de nós envolvidos | 36,32 | 4,53 |

## Comparação de mensagens trocadas

![Comparação de mensagens](results/charts/average_messages.png)

O Flooding apresentou uma quantidade significativamente maior de mensagens, principalmente na topologia em malha completa, devido à elevada conectividade entre os nós.

O Random Walk reduziu a quantidade total de mensagens em aproximadamente 98,86%, apresentando um menor custo de comunicação.

## Comparação de nós envolvidos

![Comparação de nós envolvidos](results/charts/average_nodes.png)

O Flooding envolveu uma média de 36,32 nós por busca, enquanto o Random Walk envolveu apenas 4,53 nós.

A maior cobertura do Flooding contribuiu para sua maior capacidade de localização dos recursos.

## Comparação da taxa de sucesso

![Comparação da taxa de sucesso](results/charts/success_rate.png)

O Flooding apresentou uma taxa de sucesso geral de 76,57%, enquanto o Random Walk apresentou 12,96%.

Nas topologias em estrela e malha completa, o Flooding alcançou 100% de sucesso em todos os cenários avaliados.

Na topologia aleatória, o aumento do TTL favoreceu a localização dos recursos. Já na topologia em anel, o crescimento da rede dificultou a localização de recursos distantes.

## Análise das topologias

| Topologia | Resultado observado |
|---|---|
| Anel | O crescimento da rede dificultou a localização dos recursos. |
| Estrela | O Flooding apresentou 100% de sucesso com custo inferior ao da malha completa. |
| Malha completa | O Flooding apresentou 100% de sucesso, porém com elevado custo de comunicação. |
| Aleatória | As conexões adicionais favoreceram o alcance das buscas. |

## Conclusão

Os experimentos demonstraram que o desempenho dos algoritmos de busca em redes P2P depende diretamente da topologia, da quantidade de nós e do TTL.

O Flooding apresentou maior taxa de sucesso e cobertura da rede, porém gerou uma quantidade significativamente maior de mensagens.

O Random Walk apresentou menor custo de comunicação, mas uma menor probabilidade de localizar os recursos.

Portanto, a escolha do algoritmo depende dos requisitos do sistema, considerando o equilíbrio entre a taxa de sucesso e o custo de comunicação.

Os resultados correspondem às condições simuladas, sem considerar latência real, falhas de nós ou perdas de mensagens.

## Arquivos de resultados

- [Resultados individuais das 2.160 buscas](results/raw_results.csv)
- [Resultados consolidados dos 72 cenários](results/summary_results.csv)

## Integrantes

- Marcelo Souto Cruz - 2224167