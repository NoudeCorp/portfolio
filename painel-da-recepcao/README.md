# Painel da Recepção

**Extensão para Google Chrome que automatiza a rotina da recepção de um hotel**: lê as reservas que chegam dos canais de venda, grava tudo no sistema do hotel no padrão da casa, cota e confirma reservas a partir da conversa com o cliente, libera os quartos limpos e imprime as reservas, sempre conferindo o que fez.

Criada e usada no dia a dia da recepção de um hotel no litoral de São Paulo.

> Os vídeos abaixo mostram **a extensão real funcionando** sobre **telas recriadas com dados fictícios** (hotel, hóspedes, empresas, valores e dados bancários inventados). Detalhes em [Como a demonstração funciona](#como-a-demonstração-funciona).

---

## Demonstrações

### 1. Reservas novas → sistema do hotel
Lê as reservas confirmadas do channel manager, abre cada uma, monta a observação no padrão do hotel (tipo, ocupação, diária e forma de pagamento), acha a reserva no sistema pelo número do canal, ajusta o faturamento quando precisa (Faturado, titular, PDV de diárias), grava, emite a confirmação e **reabre para conferir**. Quando há dúvida (dois cadastros parecidos para o titular), **para e pergunta** em vez de chutar.

![Reservas novas](videos/02-reservas-novas.gif)

### 2. Da conversa à reserva confirmada
Lê o pedido do cliente no chat (período, pessoas, cama), consulta o preço no motor de reservas do hotel e monta o tarifário. Com o "pode reservar", procura reserva repetida, escolhe um apartamento livre no Mapa de Reservas (arrastando o período, como a recepção faz), preenche a Nova Reserva, **confere item por item** e para antes de finalizar. O número volta para o painel e a confirmação sai pronta, com o sinal de 50% (já com ISS) e os dados do PIX.

![Cotação, reserva e confirmação](videos/03-cotacao-reserva-confirmacao.gif)

### 3. Pedido por e-mail de agência → reserva pronta
Entende o e-mail da agência marítima (tarifa de acordo, navio, datas, tripulantes, forma de pagamento e CNPJ), confere a disponibilidade no mapa, distribui um quarto por tripulante, seleciona os apartamentos, preenche diárias, hóspedes, observação e faturamento (titular pelo CNPJ do e-mail) e monta o e-mail de confirmação para a agência.

![Pedido por e-mail](videos/05-pedido-por-email.gif)

### 4. Governança: quartos limpos liberados sozinhos
Lê o grupo da equipe de limpeza no chat e entende os avisos do jeito que a equipe escreve ("42 ok", "51 53 ok", listas com o "ok" no fim, recados sem "ok"). No Mapa de UHs, libera só os quartos que estão em limpeza, conferindo o número de cada um, e mostra no painel o que já estava livre e o que ainda falta.

![Governança](videos/04-governanca-quartos-limpos.gif)

### 5. Manhã: entradas do dia, observações padronizadas e camas
Lê a tela de Check-in e monta a mensagem das entradas para a governança (quarto e número de pessoas). Abre as reservas de hoje, propõe a observação no padrão da casa (o antes e o depois, lado a lado) e grava **uma por vez**, conferindo antes e depois. Por fim, compara o tipo vendido com o tipo do apartamento e os pedidos escritos para indicar **juntar ou separar camas** e berço, atualizando a mensagem.

![Manhã: entradas, observações e camas](videos/06-manha-entradas-e-camas.gif)

### 6. Relatório geral dos apartamentos de proprietários
Procura no chat a conversa de cada proprietário, lê as autorizações ("check-in 18/12 e check-out 22/12", escritas de vários jeitos), resolve os casos difíceis (dois proprietários do mesmo apartamento, troca de hóspedes no dia, observação fixa como contrato mensal ou reforma) e monta o relatório para a governança. Quando um recado pode mudar algo ("vou alterar a data"), **avisa para conferir** em vez de ignorar.

![Relatório geral dos apartamentos](videos/07-relatorio-apartamentos.gif)

### 7. Impressão em lote em três portais
Imprime as reservas marcadas, cada uma pelo portal certo (channel manager, extranet da OTA ou Partner Central), conferindo o número antes de mandar para a impressora. Funciona com impressão direta (`--kiosk-printing`) ou parando na janela do Chrome.

![Impressão em lote](videos/01-impressao-em-lote.gif)

### 8. Resumo do turno
Cada tarefa concluída entra sozinha na aba Turno, com a hora: reservas gravadas, cotações, confirmações, quartos liberados e sinais recebidos. No fim do turno, o painel monta o texto por assunto, acrescenta os **sinais ainda pendentes** com valor e prazo, e é só copiar e mandar para quem está chegando. Os registros ficam guardados por 7 dias.

![Resumo do turno](videos/08-resumo-do-turno.gif)

Os vídeos completos (MP4) estão na pasta [`videos/`](videos/).

---

## O que a extensão faz

- **Reservas dos canais** (OTAs, GDS, site): leitura da lista e dos detalhes, observação padronizada, conferência no sistema do hotel, gravação uma a uma ou em lote, ajuste de faturamento.
- **Cotações e reservas particulares**: leitura da conversa, consulta de preço no motor de reservas, tarifário e confirmação no padrão do hotel, pacotes e eventos (Réveillon, Carnaval, Triathlon), alíquota de ISS conforme a data de entrada, controle de sinais pendentes.
- **Pedidos de agências e empresas**: e-mails em formatos variados e PDFs de portais B2B, tabela de tarifas de acordo editável, distribuição dos quartos, estadias longas (mais de 30 noites), e-mail de confirmação.
- **Governança**: mensagem das entradas do dia com camas (juntar/separar) e berço; padronização das observações das reservas de hoje; liberação de quartos limpos a partir do grupo da equipe; relatório geral dos apartamentos de proprietários a partir das conversas.
- **Impressão em lote** em três portais diferentes.
- **Apoio ao turno**: resumo do que foi feito com os sinais pendentes, pronto para o próximo turno, central de avisos do sistema e diagnóstico de erros.
- **Acesso protegido**: usuários com senha (PBKDF2, sal por usuário, bloqueio por tentativas, validade de acesso).

## Princípios de segurança

- **Confere antes e depois**: número da reserva antes de gravar ou imprimir; reabre e lê de volta depois de gravar.
- **Para quando há dúvida** e mostra o que pretende fazer, para a pessoa decidir.
- **Nunca finaliza nem envia sozinha**: reservas novas param antes do Finalizar; mensagens e e-mails são copiados e enviados pela recepção.
- Respeita o sistema do hotel, que só aceita uma sessão por vez.

## Desafios resolvidos

- Telas que carregam em partes e janelas de aviso inesperadas: esperas pelo elemento certo, não por tempo fixo.
- Dados em formatos muito diferentes: e-mails, tabelas de tripulação, PDFs com fontes codificadas, reservas de vários quartos, reservas alteradas.
- Cadastros com nomes e CNPJs parecidos: busca pelo CNPJ, desempate pelo nome e pergunta quando não dá para ter certeza.
- Portais que imprimem por visualizadores internos ou pela impressão nativa do navegador.
- Regras que mudam: tabelas de tarifas e pacotes editáveis; ISS de 2% até 2026 e de 5% para entradas a partir de 2027.

---

## Como a demonstração funciona

- A extensão roda em um navegador automatizado (Playwright), e os endereços dos sistemas apontam para um servidor local. Ela age como no hotel, mas só vê páginas com dados inventados.
- Na cópia usada nos vídeos, foram trocados apenas os textos e as tabelas com dados do hotel e o código de acesso. A lógica é a mesma do uso real.
- As telas recriadas seguem a estrutura das reais (campos, botões e ordem dos passos), sem logotipos.
- Cada vídeo é gerado por um roteiro automático, com legendas, e pode ser regravado a qualquer momento.

O código não é público, porque a extensão trabalha com sistemas de terceiros. Posso mostrá-la funcionando em uma entrevista.

## Tecnologias

JavaScript · Chrome Extensions (Manifest V3, side panel, scripting) · automação de páginas · leitura de PDF · Web Crypto (PBKDF2) · Playwright · Node.js · Python (Pillow) · ffmpeg

## Sobre

Projeto pessoal, criado a partir da rotina real da recepção: levantei os processos, defini as regras e testei cada função no dia a dia. Desenvolvimento assistido por IA.
