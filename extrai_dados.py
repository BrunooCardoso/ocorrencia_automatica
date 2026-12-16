import pdfplumber
import random
from docx import Document

with pdfplumber.open("relatorio.pdf") as pdf:
  primeira_pagina = pdf.pages[0]
  tabela = primeira_pagina.extract_table()

#print(tabela[1]) segunda linha da tabela

tabela.pop(0)
#print(tabela[5][0]) 

tabela = [
    row for row in tabela 
    if row[0] and not (row[6].startswith("Folga") or row[6].startswith("Feriado") or row[6].startswith("Ponto Fac"))
]     

entradas = []
saidas = []
data_faltas = []

# coleta datas com pontos faltantes ou extras:
for linha in tabela: 
  
    try:
        pontos = linha[1].split()
        if len(pontos) == 2:       # caso dois pontos batidos
            hora_entrada, hora_saida = linha[1].split()
            #entradas.append(hora_entrada)
            #saidas.append(hora_saida)

        elif len(pontos) == 0:     # caso nenhum ponto batido
            data_faltas.append(linha[0])
            
        elif len(pontos) == 1:     # caso um ponto batido
            data_faltas.append(linha[0])
            
        else:                      # caso mais de 2 pontos batidos
            data_faltas.append(linha[0])


            
    except ValueError:
       falta = linha[1]
       data_faltas.append(linha[0])
       #print(f"{linha[0]} - Ponto faltante identificado na")
       #print("Ponto batido no dia: ",falta)

#print("Entradas: ", entradas)
#print("Saídas: ", saidas)

print("Datas das faltas:",data_faltas) # datas com pontos faltantes ou extras:

n = 0
index_faltas = []
hora_falta = [ ]

# datas com pontos faltantes ou extras:
for linha in tabela:
    linha.append(n)
    #print(linha)
    
    for i in range(len(data_faltas)):
        if data_faltas[i] == linha[0]:
            hora_falta.append(linha[1])
            index_faltas.append(n)
    n += 1
    #print(linha)

dicionario = dict(zip(index_faltas,hora_falta))
#print(dicionario)

faltas_entrada = []
faltas_saida = []

dic_pontos = {}

# alimentar um dicionario com os indices do dia da falta e os horários sugeridos para
# substituição na folha de ocorrêmcia:

i=1
for ind, h in dicionario.items():
    hora,min = h.split(':')
    
    if hora == '07':
        dic_pontos[i] = '13:' + str(int(min) + random.randint(1,5))
    elif hora == '13':
        dic_pontos[i] = '07:' + str(int(min) - random.randint(1,5))
    elif hora == '':
        dic_pontos[i] = '07:' + str(int(min) - random.randint(1,5))

    i+=1



import re
from docx import Document

ANO = 2026                      # o relatório traz só dia/mês; o ano vem do período
MODELO = "modelo_ocorrencia.docx"
SAIDA = "ocorrencia_preenchida.docx"
MAX_LINHAS = 14                 # linhas disponíveis no modelo (D1..D14)


def set_text(cell, texto):
    """Troca o texto da célula mantendo a formatação do primeiro run."""
    par = cell.paragraphs[0]
    if par.runs:
        par.runs[0].text = texto
        for r in par.runs[1:]:
            r.text = ""
    else:
        par.add_run(texto)


def extrai_data(txt):
    """'Seg - 19/10' -> '19/10/2026'."""
    m = re.search(r"(\d{2})/(\d{2})", txt)
    if not m:
        raise ValueError(f"Data inválida: {txt!r}")
    return f"{m.group(1)}/{m.group(2)}/{ANO}"


def eh_saida(horario):
    """Horário faltante é de saída se estiver mais perto de 13:30 do que de 07:30."""
    h, m = map(int, horario.split(":"))
    minutos = h * 60 + m
    return abs(minutos - (13 * 60 + 30)) < abs(minutos - (7 * 60 + 30))


if len(data_faltas) > MAX_LINHAS:
    raise ValueError(f"O modelo comporta {MAX_LINHAS} linhas; há {len(data_faltas)} datas.")

doc = Document(MODELO)
tabela = doc.tables[0]

# as linhas de dados começam na linha 4 da tabela (D1 / HI1 / HF1)
for i in range(1, MAX_LINHAS + 1):
    linha = tabela.rows[3 + i]
    c_data, c_hi, c_hf = linha.cells[0], linha.cells[1], linha.cells[4]

    if i <= len(data_faltas):
        horario = dic_pontos[i]
        set_text(c_data, extrai_data(data_faltas[i - 1]))
        if eh_saida(horario):
            set_text(c_hi, "")          # entrada foi batida: não preencher
            set_text(c_hf, horario)
        else:
            set_text(c_hi, horario)
            set_text(c_hf, "")          # saída foi batida: não preencher
    else:
        # limpa os marcadores (D5, HI5, HF5...) das linhas não usadas
        set_text(c_data, "")
        set_text(c_hi, "")
        set_text(c_hf, "")

doc.save(SAIDA)



""" 
['Sex - 06/11', '07:25 13:35', '06:00', '06:10', '06:00', '', 'Extras 00:10;']
['Sáb - 07/11', '', '', '', '', '', 'Folga;']
['Dom - 08/11', '', '', '', '', '', 'Folga;']
['Seg - 09/11', '07:28 13:37', '06:00', '06:09', '06:00', '', 'Extras 00:09;']
['Ter - 10/11', '07:31', '', '', '06:00', '', 'Atraso 00:01;']
['', None, None, None, None, None, None] """


""" O que é preciso para preencher a ocorrência?
Data da falta
hora (final ou inicial) """