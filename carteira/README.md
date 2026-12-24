# Carteira de investimentos com atualização automática

**Painel pessoal que se atualiza sozinho todo dia útil** e responde a quatro perguntas: quanto coloquei, quanto tenho, quanto ganhei ou perdi e para onde os preços estão andando.

> Tudo o que aparece aqui é **demonstração**: ativos, preços, compras e valores são inventados. A versão que uso é privada.

![Painel com o valor total, o ganho e a divisão da carteira](imagens/painel.png)

## O que ele faz

- **Resumo do dia:** valor atual, total aportado, ganho ou perda e divisão entre os ativos.
- **Registro de compras:** um formulário simples guarda data, ativo, quantidade e preço, e o painel recalcula tudo na hora.
- **Balanço mês a mês:** quanto entrou em cada mês e quanto a carteira valia no fim dele.
- **Histórico diário:** cotação e valor da carteira nos últimos 30 dias registrados.
- **Tendência em linguagem simples:** compara o preço com as médias de 20 e 50 dias.
- **Renda fixa:** estima o rendimento desde cada aplicação, antes do imposto.
- **Plano de aporte:** divide o valor do mês pela regra definida e mostra quantas cotas dá para comprar.
- **Tela de senha**, com a senha guardada de forma protegida (PBKDF2).

| Balanço mensal | Plano de aporte |
|---|---|
| ![Tabela mês a mês](imagens/mes-a-mes.png) | ![Plano de aporte](imagens/plano.png) |

![Histórico diário](imagens/dia-a-dia.png)

## Como funciona

1. **Coleta:** nos dias úteis, depois do fechamento da bolsa, uma rotina com IA (Claude) busca as cotações em fontes públicas.
2. **Conferência:** cada preço é comparado com uma segunda fonte. Se a diferença passa de 2%, vale o da bolsa, e a divergência é informada.
3. **Gravação:** os preços do dia entram no histórico, e o painel se atualiza.
4. **Aviso:** a rotina envia um resumo curto com o resultado do dia. No começo do mês, inclui o balanço do mês anterior.
5. **Análise semanal:** toda segunda-feira, resume a variação da semana, as médias e as regiões de suporte e resistência.

**Cuidados:** a rotina só consulta e registra. Ela nunca compra, vende nem envia ordens, avisa quando não consegue atualizar e para sozinha depois de três falhas seguidas.

## Testar a demonstração

Baixe o arquivo [`demo.html`](demo.html) (botão **Download raw file**) e abra no navegador. Dá para registrar compras e simular aportes. O que você registrar some ao recarregar. Para testar o bloqueio, a senha é `demo2026`.

## Tecnologias

HTML, CSS e JavaScript · banco de dados em tempo real · Web Crypto (PBKDF2) · rotinas agendadas com IA

## Sobre

Projeto pessoal de Igor Barboza Gomes, com desenvolvimento assistido por IA (Claude). É uma ferramenta de acompanhamento, não uma recomendação de investimento.
