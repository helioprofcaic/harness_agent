import matplotlib.pyplot as plt
import sys
import os

def create_simple_flow(steps_str, output_name="diagrama.png"):
    """Recebe passos separados por ';' e gera um fluxograma horizontal."""
    steps = [s.strip() for s in steps_str.split(";")]
    
    fig, ax = plt.subplots(figsize=(len(steps)*3, 2))
    ax.set_xlim(0, len(steps) * 4)
    ax.set_ylim(0, 4)
    ax.axis('off')

    for i, step in enumerate(steps):
        # Desenha a caixa
        rect = plt.Rectangle((i*4 + 0.5, 1.5), 3, 1, fill=True, color='#569cd6', ec='white')
        ax.add_patch(rect)
        # Texto
        ax.text(i*4 + 2, 2, step, ha='center', va='center', color='white', wrap=True, fontsize=10)
        # Seta
        if i < len(steps) - 1:
            ax.annotate("", xy=((i+1)*4 + 0.5, 2), xytext=(i*4 + 3.5, 2),
                        arrowprops=dict(arrowstyle="->", color='gray'))

    output_path = os.path.join("Tasks", output_name)
    plt.savefig(output_path, bbox_inches='tight', transparent=True)
    plt.close()
    return f"Diagrama gerado em: {output_path}"

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python diagram_maker.py 'Passo 1; Passo 2; Passo 3' [nome_arquivo.png]")
        sys.exit(1)
    
    steps = sys.argv[1]
    name = sys.argv[2] if len(sys.argv) > 2 else "fluxo_projeto.png"
    print(create_simple_flow(steps, name))