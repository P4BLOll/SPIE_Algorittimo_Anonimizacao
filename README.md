# SPIE - Anonimização e Augmentation de Dados de Saúde

PABLO DE SOUSA, REBECA MATEWANGA E MARIANA OCIREU

Este projeto faz parte do ecossistema SPIE, focado na área de **Engenharia de Dados e Privacidade (LGPD)**. O algoritmo processa dados sensíveis de saúde — especificamente métricas de acompanhamento de ciclos menstruais — garantindo a privacidade dos indivíduos e gerando dados sintéticos para viabilizar análises estatísticas e treinamento de modelos de Machine Learning.

---

## Sobre os Dados Utilizados

O algoritmo consome uma base primária (`ciclo_menstrual_dados_simulados.xlsx`) que simula o rastreamento do ciclo reprodutivo e menstrual. 
Por se tratarem de **Dados Sensíveis de Saúde**, exigem tratamento rigoroso. Os dados originais continham:
* **Datas exatas:** Início e fim da menstruação, previsão de ovulação e janelas férteis.
* **Métricas corporais:** Duração da menstruação e duração total do ciclo (em dias).
* **Dados qualitativos:** Sintomas diários e uma coluna de texto livre para "Observações".

---

## Técnicas de Anonimização Aplicadas

Para garantir a impossibilidade de reidentificação de um indivíduo único, o algoritmo aplica duas técnicas centrais de privacidade:

* **Date Shifting (Perturbação Temporal):** O calendário real é um forte identificador indireto. O script sorteia um valor randômico entre `-30 e +30 dias` e desloca **todas** as datas da base original simultaneamente. Isso quebra a ligação com a data real em que o evento ocorreu, mas **preserva perfeitamente o intervalo matemático** (a duração exata de cada ciclo) para fins analíticos.
* **Supressão de Texto Livre:** A coluna de "Observações" é completamente removida (Drop). Textos abertos apresentam altíssimo risco de vazamento de identidade por contexto (ex: *"Estressada com a prova da FATEC hoje"*, *"Viagem para a praia no final de semana"*).

---

## Geração de Dados Sintéticos (Data Augmentation)

Para resolver o problema de amostragens pequenas sem comprometer a privacidade, o algoritmo gera uma base massiva de ciclos "fakes" clinicamente realistas.

* **Distribuição Estatística:** O algoritmo extrai a *Média* e o *Desvio Padrão* da duração dos ciclos e menstruações reais. Em seguida, utiliza a curva de **Distribuição Normal (Gaussiana)** para gerar novas durações sintéticas que imitam perfeitamente o padrão biológico da base original.
* **Amostragem de Sintomas:** Um pool de todos os sintomas reais únicos é criado. O algoritmo seleciona de 1 a 4 sintomas de forma aleatória para cada ciclo sintético gerado.
* **Rastreabilidade:** Adiciona a flag `Sintetico_Gerado` ou `Real_Anonimizado` na coluna `TIPO_DADO` para permitir auditoria e segmentação durante o treinamento de modelos preditivos.

---

## Dicionário de Dados (Base Final Exportada)

A planilha resultante (`analise_ciclos_anonimizada_sintetica_2.xlsx`) conta com formatação visual automatizada (auto-fit, cabeçalhos fixos e bordas) e a seguinte estrutura:

| Coluna | Tipo de Dado | Descrição e Tratamento Aplicado |
| :--- | :--- | :--- |
| **Ciclo Nº** | `String/Int` | Sequência numérica ou identificador sintético (`SINT-X`). |
| **Início / Fim da Menstruação** | `Datetime` | Datas originais deslocadas (Date Shifting) ou geradas artificialmente. |
| **Duração da Menstruação (dias)** | `Float / Int` | Intervalo íntegro mantido da base real ou gerado via curva Normal. |
| **Duração do Ciclo (dias)** | `Float / Int` | Intervalo íntegro mantido da base real ou gerado via curva Normal. |
| **Ovulação / Janela Fértil** | `Datetime` | Datas originais deslocadas ou calculadas via regras padronizadas (14 dias antes do ciclo). |
| **Sintomas Predominantes** | `String` | Sintomas reais ou selecionados aleatoriamente do pool estatístico. |
| **TIPO_DADO** | `String` | Rótulo de classificação: `Real_Anonimizado` ou `Sintetico_Gerado`. |

---

## Como Executar o Projeto

### Pré-requisitos
* Python 3.8+
* Ambiente virtual ativo

### Passo a Passo

1. Instale as bibliotecas necessárias:
```bash
pip install pandas numpy openpyxl
