def gerar_html(vagas):
    """Gera o HTML moderno e retorna como string"""

    html = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Vagas Gupy</title>

<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap" rel="stylesheet">

<style>

* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: 'Inter', sans-serif;
    background: #f4f6f8;
    padding: 40px 20px;
    color: #111;
}

/* Header */

.header {
    max-width: 1400px;
    margin: 0 auto 35px;
}

.header h1 {
    font-size: 26px;
    font-weight: 600;
    margin-bottom: 6px;
}

.header span {
    color: #666;
    font-size: 14px;
}

/* Grid */

.vagas {
    max-width: 1400px;
    margin: 0 auto;
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(360px, 1fr));
    gap: 24px;
}

/* Card */

.vaga {
    background: white;
    border-radius: 12px;
    padding: 22px;
    box-shadow: 0 2px 10px rgba(0,0,0,0.06);
    transition: all 0.2s ease;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}

.vaga:hover {
    transform: translateY(-3px);
    box-shadow: 0 8px 22px rgba(0,0,0,0.12);
}

/* Title */

.vaga-titulo {
    font-size: 18px;
    font-weight: 600;
    margin-bottom: 8px;
    line-height: 1.4;
}

.vaga-empresa {
    font-size: 14px;
    color: #666;
    margin-bottom: 16px;
}

/* Info */

.info {
    display: flex;
    flex-direction: column;
    gap: 6px;
    margin-bottom: 16px;
}

.info span {
    font-size: 14px;
    color: #444;
}

/* Tags */

.tags {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-bottom: 18px;
}

.tag {
    background: #eef3ff;
    color: #3b5cff;
    padding: 4px 10px;
    border-radius: 6px;
    font-size: 12px;
    font-weight: 500;
}

/* Button */

.btn {
    text-decoration: none;
    text-align: center;
    background: #3b5cff;
    color: white;
    padding: 10px;
    border-radius: 8px;
    font-size: 14px;
    font-weight: 500;
    transition: 0.2s;
}

.btn:hover {
    background: #2e47d8;
}

</style>
</head>
<body>

<div class="header">
    <h1>Vagas encontradas</h1>
    <span>Total: {total}</span>
</div>

<div class="vagas">
"""

    for vaga in vagas:
        html += f"""
<div class="vaga">

    <div>
        <div class="vaga-titulo">{vaga.get("titulo", "N/A")}</div>
        <div class="vaga-empresa">{vaga.get("empresa", "N/A")}</div>

        <div class="info">
            <span>📍 {vaga.get("localizacao", "Não informado")}</span>
            <span>💻 {vaga.get("modelo_trabalho", "Não informado")}</span>
            <span>📄 {vaga.get("tipo_contratacao", "Não informado")}</span>
            <span>📅 {vaga.get("data_publicacao", "Não informado")}</span>
        </div>

        <div class="tags">
            <div class="tag">{vaga.get("palavra_chave", "N/A")}</div>
        </div>
    </div>

    <a href="{vaga.get("link", "#")}" target="_blank" class="btn">
        Ver vaga
    </a>

</div>
"""

    html += """
</div>
</body>
</html>
"""

    html = html.replace("{total}", str(len(vagas)))

    return html