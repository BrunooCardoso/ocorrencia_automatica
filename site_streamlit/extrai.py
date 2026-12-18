import pdfplumber
import random
from docx import Document
import re
from io import BytesIO


# Função que extrai linhas da tabela da folha de ponto com pontos faltantes ou extras
def tabela_pdf(arquivo):
    with pdfplumber.open(arquivo) as pdf:
        primeira_pagina = pdf.pages[0]
        tabela = primeira_pagina.extract_table()

    #print(tabela[1]) segunda linha da tabela
    tabela.pop(0)

    tabela = [
        row for row in tabela
        if row[0] and not (row[6] or "").startswith(("Folga", "Feriado", "Ponto Fac"))
    ]
    return tabela   


# Função que identifica os casos de pontos faltantes ou extras possíveis e preenche o modelo de ocorrência com base neles
def preenche_ocorrencia(tabela):
    dic_pontos = {}

    cont_7 = 0
    cont_13 = 0

    # coleta datas com pontos faltantes ou extras:
    for linha in tabela: 
    
        try:
            a = linha[1].split()
            if len(a) == 2:                  # caso dois pontos batidos

                _, min_1 = a[0].split(':')
                _, min_2 = a[1].split(':')

                if a[0].startswith('07') and a[1].startswith('07'):     # caso dois de entrada (precisa anotar o q será desconsiderado)
        
                    # <PONTO DESCONSIDERADO>

                    if max((int(min_1), int(min_2)), key=lambda x: abs(x - 30)) == min_1: # TRATAR CASO PONTO DESCONSD. | COMO INSERIR NA TABELA?
                        ponto_desconsiderado = a[0]
                    else:
                        ponto_desconsiderado = a[1]

                    # <PONTO DESCONSIDERADO>    

                    minut = min((int(min_1), int(min_2)), key=lambda x: abs(x - 30))

                    if minut < 10:
                        minut_s = str(minut + random.randint(1,5))
                        if int(minut_s) < 10:  
                            dic_pontos[linha[0]] = '07:0' + str(minut) + ' 13:0' + minut_s
                        else:
                            dic_pontos[linha[0]] = '07:0' + str(minut) + ' 13:' + minut_s
                    else:
                        minut_s = str(minut + random.randint(1,5))
                        if int(minut_s) < 10:  
                            dic_pontos[linha[0]] = '07:' + str(minut) + ' 13:0' + minut_s
                        else:
                            dic_pontos[linha[0]] = '07:' + str(minut) + ' 13:' + minut_s

                elif a[0].startswith('13') and a[1].startswith('13'):     # caso dois de saída (precisa anotar o q será desconsiderado)

                    # <PONTO DESCONSIDERADO>
                    
                    if max((int(min_1), int(min_2)), key=lambda x: abs(x - 30)) == min_1:   # TRATAR CASO PONTO DESCONSD. | COMO INSERIR NA TABELA?
                        ponto_desconsiderado = a[0]
                    else:
                        ponto_desconsiderado = a[1]

                    # <PONTO DESCONSIDERADO>        

                    minut = min((int(min_1), int(min_2)), key=lambda x: abs(x - 30))

                    if minut < 10:
                        minut_ent = str(minut - random.randint(1,4))
                        if int(minut_ent) < 10:  
                            dic_pontos[linha[0]] = '07:0' + minut_ent + ' 13:0' + str(minut)
                        else:
                            dic_pontos[linha[0]] = '07:' + minut_ent + ' 13:0' + str(minut)
                    else:
                        minut_ent = str(minut - random.randint(1,5))
                        if int(minut_ent) < 10:  
                            dic_pontos[linha[0]] = '07:0' + minut_ent + ' 13:' + str(minut)
                        else:
                            dic_pontos[linha[0]] = '07:' + minut_ent + ' 13:' + str(minut)
                        
                    

            elif len(a) == 0:                # caso nenhum ponto batido
                
                minut = 30 + random.randint(-5,2)
                dic_pontos[linha[0]] = '07:' + str(minut) + ' 13:' + str(minut + random.randint(1,5))
                #print("nenhum ponto batido")
            
            elif len(a) == 1:                # caso um ponto batido
                
                h,m = a[0].split(':')
                #print("Só bateu um ponto cara?")
                    
                if h == '07':
                    minut = int(m) + random.randint(1,5)
                    if minut < 10:
                        dic_pontos[linha[0]] = '07:' + m + ' 13:0' + str(minut)
                    else:
                        dic_pontos[linha[0]] = '07:' + m + ' 13:' + str(minut)
                elif h == '13':
                    minut = int(m) - random.randint(1,5)
                    if minut < 10:
                        dic_pontos[linha[0]] = '07:0' + str(minut) + ' 13:' + m
                    else:
                        dic_pontos[linha[0]] = '07:' + str(minut) + ' 13:' + m
                else:
                    print("atrasado ou adiantado em mais de meia hora") # tratar esse caso

            elif len(a) > 2:                # caso mais de dois pontos batidos
                min_entrada = []
                min_saida = []

                i=0
                # neste caso 'a' tem 3 ou mais valores | Como tratar?  
                for hora in a:   # Conta quantos extras de entrada e saída tem
                    h,m = hora.split(':')
                    if h == '07':
                        cont_7 += 1
                        min_entrada.append(m)
                            
                    elif h == '13':
                        cont_13 += 1
                        min_saida.append(m)
                        

                if cont_7 > 1:             # Caso ponto de entrada extra
                    if cont_13 == 1:       # Caso ponto de entrada extra e um de saída
                        minut = min(min_entrada, key=lambda x: abs(int(x) - 30))
                        if int(minut) < 10:
                            
                            if int(min_saida[0]) < 10:
                                dic_pontos[linha[0]] = '07:0' + str(minut) + ' 13:0' + min_saida[0]
                            else:
                                dic_pontos[linha[0]] = '07:0' + str(minut) + ' 13:' + min_saida[0]
                        elif int(m) < 10:
                            dic_pontos[linha[0]] = '07:' + str(minut) + ' 13:0' + min_saida[0]
                        else:
                            dic_pontos[linha[0]] = '07:' + str(minut) + ' 13:' + min_saida[0]
                            

                    elif cont_13 > 1:       # Caso ponto de entrada e saída extra   
                        minut_ent = min(min_entrada, key=lambda x: abs(int(x) - 30))
                        minut_said = min(min_saida, key=lambda x: abs(int(x) - int(minut_ent)))
                        if int(minut_ent) < 10:
                            
                            if int(minut_said) < 10:
                                dic_pontos[linha[0]] = '07:0' + str(minut_ent) + ' 13:0' + str(minut_said)
                            else:
                                dic_pontos[linha[0]] = '07:0' + str(minut_ent) + ' 13:' + str(minut_said)
                        elif int(minut_said) < 10:
                            dic_pontos[linha[0]] = '07:' + str(minut_ent) + ' 13:0' + str(minut_said)
                        else:
                            dic_pontos[linha[0]] = '07:' + str(minut_ent) + ' 13:' + str(minut_said)
                    
                    elif cont_13 == 0:         # Caso pontos de entrada extra e nenhum de saída
                        minut = min(min_entrada, key=lambda x: abs(int(x) - 30))
                        minut_said = int(minut) + random.randint(1,5)
                        
                        if int(minut) < 10:
                            
                            if int(minut_said) < 10:
                                dic_pontos[linha[0]] = '07:0' + str(minut) + ' 13:0' + str(minut_said)
                            else:
                                dic_pontos[linha[0]] = '07:0' + str(minut) + ' 13:' + str(minut_said)
                        elif int(minut_said) < 10:
                            dic_pontos[linha[0]] = '07:' + str(minut) + ' 13:0' + str(minut_said)
                        else:
                            dic_pontos[linha[0]] = '07:' + str(minut) + ' 13:' + str(minut_said)    


                
                if cont_13 > 1:              # Caso ponto de saida extra
                    if cont_7 == 1:          # Caso ponto de saida extra e um de entrada
                        minut = min(min_saida, key=lambda x: abs(int(x) - 30))
                        if int(minut) < 10:
                            
                            if int(min_entrada[0]) < 10:
                                dic_pontos[linha[0]] = '07:0' + min_entrada[0] + ' 13:0' + str(minut)
                            else:
                                dic_pontos[linha[0]] = '07:' + min_entrada[0] + ' 13:0' + str(minut)
                        elif int(min_entrada[0]) < 10:
                            dic_pontos[linha[0]] = '07:0' + min_entrada[0] + ' 13:' + str(minut)
                        else:
                            dic_pontos[linha[0]] = '07:' + min_entrada[0] + ' 13:' + str(minut)

                    elif cont_7 == 0:         # Caso pontos de saída extra e nenhum de entrada
                        minut = min(min_saida, key=lambda x: abs(int(x) - 30))
                        minut_ent = int(minut) + random.randint(1,5)
                        
                        if int(minut) < 10:
                            
                            if int(minut_ent) < 10:
                                dic_pontos[linha[0]] = '07:0' + str(minut_ent) + ' 13:0' + str(minut)
                            else:
                                dic_pontos[linha[0]] = '07:' + str(minut_ent) + ' 13:0' + str(minut)
                        elif int(minut_ent) < 10:
                            dic_pontos[linha[0]] = '07:0' + str(minut_ent) + ' 13:' + str(minut)
                        else:
                            dic_pontos[linha[0]] = '07:' + str(minut_ent) + ' 13:' + str(minut)

            cont_7 = 0
            cont_13 = 0
                
            
        except ValueError:
            print("Value error")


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


    if len(dic_pontos) > MAX_LINHAS:
        raise ValueError(f"O modelo comporta {MAX_LINHAS} linhas; há {len(dic_pontos)} datas.")

    doc = Document(MODELO)
    tabela = doc.tables[0]

    i = 1
    for chave, valor in dic_pontos.items():
        linha = tabela.rows[3 + i]
        c_data, c_hi, c_hf = linha.cells[0], linha.cells[1], linha.cells[4]

        horario = valor
        set_text(c_data, extrai_data(chave))
        entrada, saida = valor.split()
        set_text(c_hi,entrada)
        set_text(c_hf,saida)

        i += 1
        if i == MAX_LINHAS + 1:
            break

    # Cria o buffer binário e salva o documento nele
    buffer = BytesIO()
    doc.save(buffer)

    # ESSENCIAL: volta o ponteiro para o início do arquivo
    buffer.seek(0)

    return buffer # retorna o file-like object tipo BytesIO