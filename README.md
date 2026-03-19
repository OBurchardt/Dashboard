**Status:** 🚧 *Em desenvolvimento*

### Visão Geral
Este projeto consiste na elaboração de um dashboard, desenvolvida inteiramente em Python, focada no monitoramento e na projeção dos principais indicadores macroeconômicos acompanhados pelo mercado financeiro (como índices de inflação, taxas de juros, crescimento do PIB e métricas de emprego). 

## O dashboard está estruturado em duas vertentes principais de análise:

* **1. Historicals (Análise de Conjuntura):** Um painel dedicado à visualização do histórico das séries temporais. Este módulo consome dados de forma automatizada via APIs públicas de bancos centrais e instituições estatísticas (ex: FRED, BCB SGS), garantindo informações sempre atualizadas. 

* **2. Forecasting Engine (Projeções Quantitativas):**
  O diferencial analítico do projeto. Esta aba permite que o usuário selecione uma série macroeconômica específica e execute uma bateria de projeções automatizadas. testa diferentes abordagens de previsão de séries temporais (como ARIMA, SARIMA, Holt-Winters e Prophet), avalia a performance preditiva de cada uma e seleciona dinamicamente o modelo de melhor ajuste (*best fit* baseado em critérios de informação e erro) para gerar a projeção futura.
