def testar_prototipagem():
    try:
        with open('Tasks/tarefa_iniciar_prototipagem.md', 'r') as f:
            conteudo = f.read()
        print(f'Conteúdo do arquivo de tarefa: {conteudo}')
    except FileNotFoundError:
        print('Arquivo de tarefa não encontrado.')

if __name__ == '__main__':
    testar_prototipagem()