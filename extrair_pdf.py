import tabula

# Extrai todas as tabelas de todas as páginas
tabelas = tabula.read_pdf("relatorio.pdf", pages="all")

for i, tabela in enumerate(tabelas):
  print(f"--- Tabela {i} ---")
  print(tabela)



# falta instalar java para usar essa biblioteca