"""
import pdfplumber

with pdfplumber.open("relatorio.pdf") as pdf:
    first_page = pdf.pages[0]
    texto = first_page.extract_text()
    #print(texto)

ind_func = texto.find("Funcionário")

for i in range(ind_func, len(texto)):
    if texto[ind_func].isnumeric():
        




for palavra in palavras:
    print(palavra["text"]) 

    """
 
import random

list = ['Ter - 06/10','']
data_faltas = []
dic_pontos = {}

try:
    a = list[1].split()
    if len(a) == 2:                  # caso dois pontos batidos
        data_faltas.append(list[0])
        print("tá tudo ok")
        
    elif len(a) == 0:                # caso nenhum ponto batido
        data_faltas.append(list[0])
        minut = 30 + random.randint(-5,2)
        dic_pontos[list[0]] = '07:' + str(minut) + ' 13:' + str(minut + random.randint(1,5))
        print("nenhum ponto batido")

    elif len(a) == 1:                # caso um ponto batido
        data_faltas.append(list[0])
        h,m = a[0].split(':')
        print("Só bateu um ponto cara?")
        
        if h == '07':
            minut = int(m) + random.randint(1,5)
            if minut < 10:
                dic_pontos[list[0]] = '07:' + str(m) + ' 13:0' + str(minut)
            else:
                dic_pontos[list[0]] = '07:' + str(m) + ' 13:' + str(minut)
        elif h == '13':
            minut = int(m) - random.randint(1,5)
            if minut < 10:
                dic_pontos[list[0]] = '07:0' + str(minut) + ' 13:' + str(m)
            else:
                dic_pontos[list[0]] = '07:' + str(minut) + ' 13:' + str(m)
        else:
            print("atrasado ou adiantado em mais de meia hora") # tratar esse caso

    print("no value error")
except ValueError:
    print("value error")
    falta = list

print(dic_pontos)
