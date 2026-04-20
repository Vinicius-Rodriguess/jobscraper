# jobScraper 🔍

Um web scraper inteligente para automação de busca de vagas em múltiplos sites de recrutamento. Coleta, filtra e organiza oportunidades de emprego com base em seus critérios personalizados.

## 🎯 Objetivo

Automatizar a busca de oportunidades de emprego em sites de recrutamento, aplicando filtros inteligentes para encontrar vagas que atendam exatamente aos seus requisitos, economizando tempo e aumentando a eficiência.

## ✨ Funcionalidades

- ✅ **Multi-site**: Suporte para scraping em vários portais de recrutamento
- ✅ **Filtros Inteligentes**: Filtre por localização, modelo de trabalho, tipo de contratação, data de publicação, empresa e descritivos
- ✅ **Blacklist**: Exclua vagas com palavras-chave indesejadas
- ✅ **Multi-threading**: Busca paralela em múltiplas palavras-chave simultaneamente
- ✅ **Geração HTML**: Relatório visual das vagas encontradas
- ✅ **Debug Detalhado**: Logs completos para rastreamento e troubleshooting
- ✅ **Configuração Flexível**: Customize tudo via arquivo config.py

## 🚀 Sites Suportados

- [x] Gupy
- [ ] LinkedIn (em desenvolvimento)
- [ ] Catho (em desenvolvimento)
- [ ] Indeed (em desenvolvimento)
- [ ] Mais a vir...

## 📋 Requisitos

- Python 3.8+
- Playwright (para automação de navegador)

## 🔧 Instalação

1. Clone o repositório:
```bash
git clone <seu-repo>
cd jobScraper
```

2. Instale as dependências:
```bash
pip install -r requirements.txt
```

3. Configure os drivers do Playwright:
```bash
playwright install
```

## ⚙️ Configuração

Edite o arquivo `src/config.py` para personalizar seu scraper:

```python
config = {
    "palavras_chave": ["fullstack", "backend", "python", "react"],
    "max_threads": 10,
    "filters": {
        "localizacao": ["SP", "RJ", "Remoto"],
        "modelo_trabalho": ["Remoto", "Híbrido"],
        "dias_publicacao": 30,
        "empresa": ["Google", "Meta"],
        "descricao": ["Python", "React"],
        "blacklist_descricao": ["Java", "C++"]
    },
    "debug_logs": True
}
```

### Opções de Filtro

| Filtro | Tipo | Descrição |
|--------|------|-----------|
| `palavras_chave` | Lista | Termos para buscar vagas |
| `localizacao` | Lista | Localizações desejadas (ex: SP, Remoto) |
| `modelo_trabalho` | Lista | Remoto, Híbrido, Presencial |
| `tipo_contratacao` | Lista | CLT, PJ, Temporário, Estágio, etc |
| `dias_publicacao` | Número | Vagas publicadas há X dias no máximo |
| `empresa` | Lista | Empresas específicas |
| `descricao` | Lista | Palavras-chave que DEVEM conter |
| `blacklist_descricao` | Lista | Palavras-chave que NÃO devem conter |
| `max_threads` | Número | Máximo de threads simultâneas |
| `debug_logs` | Booleano | Ativar logs detalhados |

## 🚀 Uso

Execute o scraper:

```bash
python -m src.scrapper
```

O programa irá:
1. Buscar vagas com as palavras-chave configuradas
2. Aplicar todos os filtros
3. Gerar um arquivo `vagas.html` com os resultados
4. Abrir o relatório no navegador automaticamente

## 📊 Saída

O scraper gera:
- **vagas.html**: Relatório visual com todas as vagas encontradas
- **Logs no console**: Detalhamento de cada etapa (se debug_logs ativado)

## 🔍 Estrutura do Projeto

```
jobScraper/
├── src/
│   ├── __init__.py
│   ├── config.py          # Configurações do scraper
│   ├── scrapper.py        # Lógica principal de scraping
│   └── gerar_html.py      # Geração do relatório HTML
├── requirements.txt        # Dependências Python
├── vagas.html             # Relatório gerado
└── README.md
```

## 📝 Exemplo de Saída

```
Palavras-chave: ['fullstack', 'backend', 'python', 'react']
Filtros: {'localizacao': ['SP', 'Remoto'], ...}
Threads máximas: 10

=== [Thread] Buscando: fullstack ===
[Thread] fullstack - Pagina 1...
[Thread] fullstack - Cards: 12 | Filtradas pág: 8 | Total: 8

=== CONCLUIDO ===
Total de vagas filtradas: 45
Arquivo: vagas.html
```

## 🛠️ Desenvolvimento

### Adicionar Novo Site

Para adicionar suporte a um novo site de recrutamento:

1. Crie um novo módulo em `src/scrapers/novo_site.py`
2. Implemente a função de scraping seguindo o padrão existente
3. Integre no `src/scrapper.py`

## ⚠️ Aviso Legal

Este projeto é apenas para fins educacionais. Respeite o `robots.txt` e os termos de serviço dos sites que você fizer scraping. Use com responsabilidade.

## 📄 Licença

MIT

## 🤝 Contribuições

Contribuições são bem-vindas! Abra uma issue ou envie um pull request.

---

**Desenvolvido para automatizar a busca de oportunidades** 💼
