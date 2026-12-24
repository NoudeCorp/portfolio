# Igor Barboza Gomes

**Automação de processos · Desenvolvimento assistido por IA** · Santos/SP

Transformo rotinas de trabalho em ferramentas que fazem o serviço sozinhas. Eu entendo o processo, defino as regras, testo com casos reais e corrijo até funcionar. O código é desenvolvido com apoio de IA (Claude).

## Projetos

| Projeto | O que faz | Situação |
|---|---|---|
| [Painel da Recepção](painel-da-recepcao/) | Automatiza a rotina da recepção de um hotel | [8 vídeos de demonstração](painel-da-recepcao/) |
| [Preencher NF](preencher-nf/) | Lê relatórios em PDF e preenche a planilha de notas fiscais no Excel | [Código e exemplos fictícios](preencher-nf/) |
| [Carteira de investimentos](carteira/) | Painel que busca cotações e se atualiza sozinho todo dia útil | [Demonstração com dados fictícios](carteira/) |
| [Bateria Sem Fio](https://github.com/NoudeCorp/bateria-sem-fio) | Mostra a bateria de periféricos sem fio na barra de tarefas do Windows | [Código no GitHub](https://github.com/NoudeCorp/bateria-sem-fio) |

### Painel da Recepção

Extensão para Google Chrome que integra os sistemas usados na recepção de um hotel e executa tarefas repetitivas, conferindo os dados antes de gravar ou imprimir.

- **Resultado:** tarefas que levavam de 30 a 35 minutos à mão são feitas em 2 a 4 minutos, segundo a minha estimativa de uso.
- **Reservas:** lê as reservas da central e as grava no sistema de gestão, uma a uma ou em lote.
- **Pedidos e cotações:** interpreta pedidos por e-mail e PDF e monta confirmações no padrão do hotel.
- **Turno:** gera o relatório de limpeza, imprime reservas em lote e resume o turno.
- **Segurança:** confere o número da reserva e pede confirmação quando há dúvida.
- **Tecnologias:** JavaScript, Chrome Extensions (Manifest V3), automação web e leitura de PDF.

![Demonstração: da conversa com o cliente à reserva confirmada](painel-da-recepcao/videos/03-cotacao-reserva-confirmacao.gif)

**[Ver os 8 vídeos e os detalhes do projeto](painel-da-recepcao/)**

Todos os dados dos vídeos são fictícios. O código não é público, porque a extensão trabalha com sistemas de terceiros.

### Preencher NF

Programa em Python que lê relatórios em PDF e preenche a planilha de controle de notas fiscais.

- **Teste em lote:** 200 PDFs fictícios e 2.200 células conferidas, sem nenhuma errada.
- **Conferência:** compara os totais, mostra tudo antes de gravar e faz cópia de segurança.
- **Tecnologias:** Python, leitura de PDF e Excel.

![Planilha preenchida pelo programa](preencher-nf/imagens/depois.png)

**[Ver o código, o antes e depois e os testes](preencher-nf/)**

### Carteira de investimentos

Painel pessoal que mostra quanto foi investido, quanto vale hoje e o resultado por dia e por mês.

- **Automação diária:** uma rotina com IA busca as cotações, confere em duas fontes, atualiza o painel e envia um resumo.
- **Balanços:** resultado por ativo, mês a mês e dia a dia, além de uma análise semanal.
- **Tecnologias:** HTML, CSS, JavaScript, banco de dados em tempo real e rotinas agendadas.

**[Ver como funciona e testar a demonstração](carteira/)**, com dados fictícios.

### Bateria Sem Fio

Aplicativo leve para Windows que mostra a bateria de mouses, teclados, fones e controles sem fio.

- **Leitura:** usa 8 métodos diferentes, entre receptor USB, Bluetooth e XInput.
- **Diagnóstico guiado:** ajuda a descobrir como ler aparelhos que o app ainda não conhece.
- **Estimativa:** calcula a bateria de aparelhos cujo receptor não informa a carga.
- **Tecnologias:** Go e API do Windows, em um único executável, sem instalação.

**[Ver o código e os detalhes](https://github.com/NoudeCorp/bateria-sem-fio)**

## Como trabalho

1. Observo a tarefa feita à mão e anoto cada passo e cada exceção.
2. Transformo isso em regras claras.
3. Desenvolvo com apoio de IA e testo com casos reais.
4. Analiso os erros e ajusto até a ferramenta ser confiável no dia a dia.
