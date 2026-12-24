# Preencher NF: de relatórios em PDF para a planilha

**Programa em Python que lê relatórios de fechamento de conta em PDF e preenche a planilha de controle de notas fiscais**, conferindo os valores antes de gravar.

> Todos os PDFs, números e valores desta página são **fictícios**.

## Antes e depois

Cinco PDFs lidos em uma única execução. Em verde, o que o programa preencheu ou recalculou.

**Antes**
![Planilha com as linhas vazias](imagens/antes.png)

**Depois**
![Planilha preenchida](imagens/depois.png)

<details><summary>Ver um dos PDFs de origem</summary>

![Relatório fictício em PDF](imagens/relatorio.png)
</details>

## O problema

Cada conta de hóspede fechada gera um relatório em PDF. Alguém precisava copiar os valores, um a um, para a coluna certa da planilha: diária, ISS, estacionamento, day use, taxa de turismo e outras.

## O que ele faz

- Lê todos os PDFs de uma pasta, em **português ou inglês**.
- Encontra a linha certa pelo número do fechamento.
- Soma os itens e coloca cada valor na coluna correspondente.
- Mantém as fórmulas da planilha.
- Separa os tributos federais retidos em um relatório próprio.

## Como evita erros

- Compara a soma dos itens com o total impresso no PDF e avisa se houver diferença.
- Mostra o valor atual e o novo antes de pedir confirmação.
- Não sobrescreve linhas preenchidas nem lança o mesmo fechamento duas vezes.
- Faz uma cópia de segurança da planilha antes de gravar.
- Se um PDF estiver corrompido ou for de outro tipo, avisa e continua com os demais.

## Testes

| Teste | Resultado |
|---|---|
| 200 PDFs fictícios, 2.200 células comparadas com o valor esperado | **Nenhuma célula errada** |
| PDF repetido, corrompido, de outro tipo ou fora da planilha | Avisou e continuou |
| Segunda execução seguida | Nada foi gravado de novo |
| 10 relatórios reais (não publicados) | 8 certos na primeira tentativa; 10 depois da correção dos 2 em inglês |

O teste em lote está em [`testes/teste_em_lote.py`](testes/teste_em_lote.py) e pode ser repetido. Dos 10 relatórios reais, 3 foram repetidos na versão final.

**Limites conhecidos:** funciona com este modelo de relatório e exige PDF com texto, não imagem escaneada. Em contas com imposto retido, os valores saem certos, mas pode aparecer um aviso de conferência a mais.

## Testar

```
pip install openpyxl pdfplumber
python preencher_nf.py --simular
python preencher_nf.py
```

A primeira execução só mostra o que seria gravado. A segunda pergunta antes de gravar.

## Como foi feito

Defini as regras, as exceções e as conferências, e testei com o uso real. O código foi escrito com apoio de IA (Claude).

**Tecnologias:** Python, pdfplumber (leitura de PDF) e openpyxl (Excel).
