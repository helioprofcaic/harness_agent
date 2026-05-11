import os

nome = input("Digite seu nome: ")
print(f"Olá, {nome}! Bem-vindo ao teste da UI.")

arquivos = os.listdir("./")
print("\nArquivos na pasta atual:\n")
for arquivo in arquivos:
    print(arquivo)