from playwright.sync_api import sync_playwright
from src.config import config
from urllib.parse import quote
from datetime import datetime, timedelta
import threading
from src.gerar_html import gerar_html


def _primeiro_texto(elemento, seletores):
    """Retorna o primeiro texto válido encontrado na lista de seletores."""
    for seletor in seletores:
        alvo = elemento.query_selector(seletor)
        if alvo:
            valor = (alvo.inner_text() or "").strip()
            if valor:
                return valor
    return None


def aplicar_filtros(vaga, filtros):
    """
    Aplica todos os filtros configurados.
    Retorna (passou, motivos).
    """
    motivos = []

    if not filtros:
        return True, ["Sem filtros configurados"]

    titulo = (vaga.get("titulo") or "").lower()
    texto_card = (vaga.get("texto_card") or "").lower()
    texto_base = f"{titulo} {texto_card}".strip()
    empresa = (vaga.get("empresa") or "").lower()
    localizacao = (vaga.get("localizacao") or "").lower()
    modelo = vaga.get("modelo_trabalho")
    tipo = vaga.get("tipo_contratacao")
    data_publicacao = vaga.get("data_publicacao")

    if filtros.get("localizacao"):
        passou = any(loc.lower() in localizacao for loc in filtros["localizacao"])
        if not passou:
            motivos.append(
                f"REPROVADA localizacao: valor='{vaga.get('localizacao')}' esperados={filtros['localizacao']}"
            )
            return False, motivos
        motivos.append(
            f"OK localizacao: valor='{vaga.get('localizacao')}' esperados={filtros['localizacao']}"
        )

    if filtros.get("modelo_trabalho"):
        if modelo not in filtros["modelo_trabalho"]:
            motivos.append(
                f"REPROVADA modelo_trabalho: valor='{modelo}' esperados={filtros['modelo_trabalho']}"
            )
            return False, motivos
        motivos.append(
            f"OK modelo_trabalho: valor='{modelo}' esperados={filtros['modelo_trabalho']}"
        )

    if filtros.get("tipo_contratacao"):
        if tipo not in filtros["tipo_contratacao"]:
            motivos.append(
                f"REPROVADA tipo_contratacao: valor='{tipo}' esperados={filtros['tipo_contratacao']}"
            )
            return False, motivos
        motivos.append(
            f"OK tipo_contratacao: valor='{tipo}' esperados={filtros['tipo_contratacao']}"
        )

    if filtros.get("dias_publicacao"):
        try:
            data_vaga = datetime.strptime(data_publicacao, "%d/%m/%Y")
            limite = datetime.now() - timedelta(days=filtros["dias_publicacao"])
            if data_vaga < limite:
                motivos.append(
                    f"REPROVADA dias_publicacao: data='{data_publicacao}' limite='{limite.strftime('%d/%m/%Y')}'"
                )
                return False, motivos
            motivos.append(
                f"OK dias_publicacao: data='{data_publicacao}' limite='{limite.strftime('%d/%m/%Y')}'"
            )
        except Exception as e:
            motivos.append(
                f"IGNORADA dias_publicacao: data inválida '{data_publicacao}' erro='{e}'"
            )

    if filtros.get("empresa"):
        if not any(emp.lower() in empresa for emp in filtros["empresa"]):
            motivos.append(
                f"REPROVADA empresa: valor='{vaga.get('empresa')}' esperados={filtros['empresa']}"
            )
            return False, motivos
        motivos.append(
            f"OK empresa: valor='{vaga.get('empresa')}' esperados={filtros['empresa']}"
        )

    if filtros.get("descricao"):
        if not any(palavra.lower() in texto_base for palavra in filtros["descricao"]):
            motivos.append(
                f"REPROVADA descricao: texto_base não contém {filtros['descricao']}"
            )
            return False, motivos
        motivos.append(f"OK descricao: encontrou termo em {filtros['descricao']}")

    if filtros.get("blacklist_descricao"):
        if any(palavra.lower() in texto_base for palavra in filtros["blacklist_descricao"]):
            motivos.append(
                f"REPROVADA blacklist_descricao: encontrou termo proibido em {filtros['blacklist_descricao']}"
            )
            return False, motivos
        motivos.append("OK blacklist_descricao: nenhum termo proibido encontrado")

    return True, motivos


def processar_palavra_chave(palavra, filtros, vagas_filtradas, lock, print_lock, debug):
    """Processa uma palavra-chave em uma thread separada"""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        vagas_locais = []

        with print_lock:
            print(f"\n=== [Thread] Buscando: {palavra} ===")

        try:
            url_busca = f"https://portal.gupy.io/job-search/term={quote(palavra)}"
            page.goto(url_busca)
            page.wait_for_load_state("networkidle")

            page.wait_for_selector(
                "h1.MuiTypography-root.MuiTypography-heading-large",
                timeout=10000,
            )

            if page.query_selector('h3:has-text("Nenhum resultado foi encontrado")'):
                with print_lock:
                    print(f"[Thread] Nenhuma vaga encontrada para '{palavra}'")
                browser.close()
                return

            pagina = 1
            while True:
                if page.is_closed():
                    with print_lock:
                        print(f"[Thread] {palavra} - Página foi fechada, encerrando paginação.")
                    break

                with print_lock:
                    print(f"[Thread] {palavra} - Pagina {pagina}...")

                vagas_li = page.query_selector_all('main#main-content li:has(a[href*="/job/"])')
                if not vagas_li:
                    vagas_li = page.query_selector_all("main#main-content ul > li")

                filtradas_pagina = 0

                for idx, li in enumerate(vagas_li, start=1):
                    try:
                        vaga = {}

                        link = li.query_selector('a[href*="/job/"]') or li.query_selector("a[href]")
                        vaga["link"] = link.get_attribute("href") if link else None

                        vaga["titulo"] = _primeiro_texto(
                            li,
                            [
                                'h3[data-testid="job-title"]',
                                'h2[data-testid="job-title"]',
                                "h3",
                                "h2",
                                'a[href*="/job/"]',
                            ],
                        )

                        vaga["empresa"] = _primeiro_texto(
                            li,
                            ['p[data-testid="job-company"]', "p"],
                        )

                        vaga["localizacao"] = _primeiro_texto(
                            li,
                            [
                                'span[data-testid="job-location"]',
                                'span:has-text("Remoto")',
                                'span:has-text("Híbrido")',
                                'span:has-text("Presencial")',
                            ],
                        )

                        detalhes = [
                            (d.inner_text() or "").strip()
                            for d in li.query_selector_all("span")
                            if (d.inner_text() or "").strip()
                        ]

                        vaga["modelo_trabalho"] = next(
                            (d for d in detalhes if d.lower() in ["remoto", "híbrido", "presencial"]),
                            None,
                        )

                        vaga["tipo_contratacao"] = next(
                            (
                                d
                                for d in detalhes
                                if d.lower()
                                in [
                                    "clt",
                                    "pj",
                                    "temporário",
                                    "temporario",
                                    "aprendiz",
                                    "estágio",
                                    "estagio",
                                    "banco de talentos",
                                ]
                            ),
                            None,
                        )

                        data = _primeiro_texto(
                            li,
                            ['p:has-text("Publicada")', 'span:has-text("Publicada")'],
                        )
                        vaga["data_publicacao"] = data.replace("Publicada em: ", "") if data else None

                        pcd = li.query_selector('span:has-text("PcD")')
                        vaga["pcd"] = bool(pcd)

                        vaga["texto_card"] = (li.inner_text() or "").strip()
                        vaga["palavra_chave"] = palavra
                        vaga["pagina"] = pagina

                        if debug:
                            with print_lock:
                                print(
                                    f"[DEBUG][{palavra}][Pag {pagina}][Card {idx}] EXTRAIDA -> "
                                    f"titulo='{vaga.get('titulo')}', empresa='{vaga.get('empresa')}', "
                                    f"localizacao='{vaga.get('localizacao')}', modelo='{vaga.get('modelo_trabalho')}', "
                                    f"tipo='{vaga.get('tipo_contratacao')}', data='{vaga.get('data_publicacao')}', "
                                    f"link='{vaga.get('link')}'"
                                )
                                print(
                                    f"[DEBUG][{palavra}][Pag {pagina}][Card {idx}] TEXTO_CARD(300) -> "
                                    f"{vaga.get('texto_card', '')[:300]!r}"
                                )
                                html_card = li.evaluate("el => el.outerHTML")
                                print(
                                    f"[DEBUG][{palavra}][Pag {pagina}][Card {idx}] OUTER_HTML(500) -> "
                                    f"{(html_card or '')[:500]!r}"
                                )

                        passou, motivos = aplicar_filtros(vaga, filtros)
                        if debug:
                            with print_lock:
                                status = "APROVADA" if passou else "REPROVADA"
                                print(
                                    f"[DEBUG][{palavra}][Pag {pagina}][Card {idx}] FILTRO -> {status} "
                                    f"| titulo='{vaga.get('titulo')}'"
                                )
                                for motivo in motivos:
                                    print(f"[DEBUG][{palavra}][Pag {pagina}][Card {idx}]   - {motivo}")

                        if passou:
                            vagas_locais.append(vaga)
                            filtradas_pagina += 1

                    except Exception as e:
                        with print_lock:
                            print(f"[Thread] Erro ao extrair vaga ({palavra}): {e}")

                with print_lock:
                    print(
                        f"[Thread] {palavra} - Cards: {len(vagas_li)} | "
                        f"Filtradas pág: {filtradas_pagina} | Total: {len(vagas_locais)}"
                    )

                botao_proximo = page.query_selector('button[aria-label="Próxima página"]:not([disabled])')
                if botao_proximo:
                    try:
                        botao_proximo.click(timeout=5000)
                        page.wait_for_load_state("networkidle")
                        page.wait_for_timeout(1000)
                        pagina += 1
                    except Exception as e:
                        with print_lock:
                            print(
                                f"[Thread] {palavra} - Falha ao ir para próxima página, "
                                f"encerrando paginação. Erro: {e}"
                            )
                        break
                else:
                    break

        except Exception as e:
            with print_lock:
                print(f"[Thread] ERRO ao processar '{palavra}': {e}")

        finally:
            browser.close()
            with lock:
                vagas_filtradas.extend(vagas_locais)
            with print_lock:
                print(f"[Thread] {palavra} - Finalizado! Total: {len(vagas_locais)} vagas")


PALAVRAS_CHAVE = config.get("palavras_chave", [])
FILTROS = config.get("filters", {})
MAX_THREADS = config.get("max_threads", 3)
DEBUG = config.get("debug_logs", True)

print(f"Palavras-chave: {PALAVRAS_CHAVE}")
print(f"Filtros: {FILTROS}")
print(f"Threads máximas: {MAX_THREADS}")
print(f"Debug logs: {DEBUG}\n")

vagas_filtradas = []
lock = threading.Lock()
print_lock = threading.Lock()
semaforo = threading.Semaphore(MAX_THREADS)


def worker(palavra):
    with semaforo:
        processar_palavra_chave(
            palavra, FILTROS, vagas_filtradas, lock, print_lock, DEBUG
        )


threads = []
for palavra in PALAVRAS_CHAVE:
    thread = threading.Thread(target=worker, args=(palavra,))
    thread.start()
    threads.append(thread)

for thread in threads:
    thread.join()

print("\n=== CONCLUIDO ===")
print(f"Total de vagas filtradas: {len(vagas_filtradas)}")
print("Arquivo: vagas.html")

print("\n=== Abrindo no navegador ===")
print("\n=== Gerando HTML ===")
html = gerar_html(vagas_filtradas)

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    page = browser.new_page()
    page.set_content(html)
    page.wait_for_timeout(9999999)
