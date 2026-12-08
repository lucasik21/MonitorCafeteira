import json
from datetime import datetime
from playwright.sync_api import sync_playwright

ARQUIVO_JSON = "dados_precos.json"

def carregar_dados():
    try:
        with open(ARQUIVO_JSON, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []

def coletar():
    print("Iniciando busca de preços na Amazon...")
    dados = carregar_dados()
    hoje = datetime.now().strftime("%Y-%m-%d")
    url = "https://a.co/d/08MUsjUM"

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            args=["--disable-blink-features=AutomationControlled"]
        )
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
            locale="pt-BR",
            timezone_id="America/Sao_Paulo",
            viewport={"width": 1366, "height": 768}
        )
        page = context.new_page()
        page.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        try:
            print("Acessando Amazon...")
            page.goto(url, wait_until="domcontentloaded", timeout=45000)
            page.wait_for_timeout(4000)
            
            print("Página carregada:", page.title())
            print("URL final:", page.url)

            seletores = [
                "#corePriceDisplay_desktop_feature_div .a-price-whole",
                "#corePrice_feature_div .a-price-whole",
                ".a-price .a-price-whole"
            ]
            
            preco = None
            for sel in seletores:
                inteiro = page.locator(sel).first
                if inteiro.is_visible():
                    pai = inteiro.locator("..")
                    centavos = pai.locator(".a-price-fraction").first
                    v_int = inteiro.inner_text().replace(".", "").replace(",", "").replace("\n", "").strip()
                    v_cent = centavos.inner_text().strip() if centavos.is_visible() else "00"
                    preco = float(f"{v_int}.{v_cent}")
                    break

            if preco:
                dados.append({"data": hoje, "plataforma": "Amazon", "preco": preco, "url": url})
                print(f"Sucesso! Amazon: R$ {preco:.2f}")
            else:
                print("Aviso: Não achei o preço na Amazon.")
                
        except Exception as e:
            print(f"Erro na Amazon: {e}")
            
        browser.close()

    with open(ARQUIVO_JSON, "w", encoding="utf-8") as f:
        json.dump(dados, f, indent=2, ensure_ascii=False)
    print("Arquivo dados_precos.json atualizado!")

if __name__ == "__main__":
    coletar()