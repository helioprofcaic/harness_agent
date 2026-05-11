import json

class ResearchExpert:
    """Semiagente especialista em bibliografia, links de vídeos e referências acadêmicas."""
    
    def __init__(self):
        self.sources = {
            "IA": ["YouTube: Curso de IA do MIT", "Livro: Artificial Intelligence: A Modern Approach"],
            "Python": ["Documentação Oficial Python", "Real Python Tutorials"]
        }

    def find_references(self, topic):
        """Busca bibliografia e vídeos baseados no tema."""
        # Aqui no futuro entrará o Playwright para pesquisa real em tempo real
        topic_key = topic.upper()
        
        # Busca básica por palavras-chave
        for key, refs in self.sources.items():
            if key in topic_key:
                return {
                    "tema": key,
                    "bibliografia": refs,
                    "links_sugeridos": [f"https://www.youtube.com/results?search_query={topic}"]
                }
        
        return {
            "tema": topic,
            "bibliografia": ["Fonte genérica: Google Scholar"],
            "links_sugeridos": [f"https://www.youtube.com/results?search_query={topic}"]
        }
