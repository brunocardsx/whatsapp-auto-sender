#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json
import time
import re
import os
import sys
from datetime import datetime
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

class WhatsAppBot:
    def __init__(self, nicho="clientes", headless=False):
        self.nicho = nicho
        self.setup_browser(headless)
        self.stats = {"enviados": 0, "erros": 0}
        self.historico_file = f"logs/historico_{nicho}.json"
        self.historico = self._load_json(self.historico_file)
        self.parar_bot = False  # Flag para controlar parada
        
    def setup_browser(self, headless):
        options = webdriver.ChromeOptions()
        session_dir = Path("whatsapp_session").absolute()
        
        # Configurações para evitar erros
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-gpu")
        options.add_argument(f"--user-data-dir={session_dir}")
        options.add_argument("--profile-directory=Default")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_argument(f"--remote-debugging-port={self._random_port()}")
        options.add_experimental_option("excludeSwitches", ["enable-automation", "enable-logging"])
        options.add_experimental_option('useAutomationExtension', False)
        
        self.tem_sessao = (session_dir / "Default" / "Preferences").exists()
        
        if headless and not self.tem_sessao:
            print("⚠️  Primeira execução: janela será aberta para escanear QR Code")
        
        try:
            from selenium.webdriver.chrome.service import Service
            from webdriver_manager.chrome import ChromeDriverManager
            
            print("🔧 Configurando ChromeDriver...")
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=options)
            self.driver.maximize_window()
            self.wait = WebDriverWait(self.driver, 60)  # Aumentado para 60 segundos
            print("✅ Chrome iniciado com sucesso!")
        except Exception as e:
            print(f"❌ Erro ao iniciar Chrome: {e}")
            print("\n💡 Soluções:")
            print("1. Feche todas as janelas do Chrome")
            print("2. Execute: taskkill /F /IM chrome.exe /T")
            print("3. Tente novamente\n")
            raise
    
    def _random_port(self):
        import random
        return random.randint(9000, 9999)
    
    def _load_json(self, filepath):
        if Path(filepath).exists():
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    
    def _save_json(self, data, filepath):
        Path(filepath).parent.mkdir(exist_ok=True)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def _limpar_telefone(self, tel):
        return re.sub(r'[^\d]', '', tel)
    
    def _ja_enviado(self, tel):
        tel_limpo = self._limpar_telefone(tel)
        return tel_limpo in self.historico
    
    def _registrar_envio(self, contato, sucesso):
        tel_limpo = self._limpar_telefone(contato.get('telefone', ''))
        self.historico[tel_limpo] = {
            "nome": contato.get('nome', 'Desconhecido'),
            "telefone": contato.get('telefone', ''),
            "data": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "sucesso": sucesso
        }
        self._save_json(self.historico, self.historico_file)
    
    def login_whatsapp(self):
        print("\n🌐 Abrindo WhatsApp Web...")
        self.driver.get("https://web.whatsapp.com")
        
        if self.tem_sessao:
            print("✅ Sessão detectada! Entrando automaticamente...")
            time.sleep(10)
        else:
            print("\n📱 ESCANEIE O QR CODE NO NAVEGADOR")
            print("⏱️  Você tem até 90 segundos para escanear")
            self._show_qr_compact()
            time.sleep(5)
        
        try:
            # Timeout de 90 segundos para login
            wait_login = WebDriverWait(self.driver, 90)
            wait_login.until(EC.presence_of_element_located((By.XPATH, '//div[@contenteditable="true"][@data-tab="3"]')))
            print("✅ Login realizado com sucesso!\n")
            time.sleep(3)  # Aguarda estabilizar
        except TimeoutException:
            print("⏱️  Timeout de 90 segundos. Por favor, escaneie mais rápido.")
            self.driver.quit()
            sys.exit(1)
    
    def _show_qr_compact(self):
        """Mostra QR Code compacto no terminal"""
        try:
            time.sleep(3)
            qr_canvas = self.driver.find_element(By.XPATH, '//canvas[@aria-label="Scan this QR code to link a device!"]')
            
            import base64
            from io import BytesIO
            from PIL import Image
            
            qr_data_url = self.driver.execute_script("return arguments[0].toDataURL('image/png');", qr_canvas)
            qr_bytes = base64.b64decode(qr_data_url.split(',')[1])
            img = Image.open(BytesIO(qr_bytes)).convert('L')
            
            # Redimensiona para 40x40 (compacto)
            img = img.resize((40, 40), Image.Resampling.LANCZOS)
            pixels = img.load()
            
            print("\n┌" + "─"*40 + "┐")
            for y in range(40):
                line = "│"
                for x in range(40):
                    line += "██" if pixels[x, y] < 128 else "  "
                print(line + "│")
            print("└" + "─"*40 + "┘\n")
        except:
            print("📱 Por favor, escaneie o QR code no navegador aberto")
    
    def criar_mensagem(self, contato, tem_site=False):
        if tem_site:
            return f"""Oi, tudo bem?

Sou Bruno, especialista em sites para {self.nicho}. 

Visitei o site de vocês e percebi algumas oportunidades de melhorar a experiência dos visitantes e atrair mais clientes.

Preparei algumas sugestões rápidas. Quer que eu compartilhe? É sem compromisso!

Abraço,
Bruno Cardoso"""
        else:
            return f"""Oi, tudo bem?

Sou Bruno, crio sites para {self.nicho}.

Estava procurando profissionais na região e encontrei vocês no Google Maps.

Notei que vocês não têm site ainda. Muitos clientes hoje pesquisam online antes de decidir onde ir/comprar, e isso pode estar custando vendas.

Posso te mostrar como um site simples poderia trazer mais clientes? É rápido e sem compromisso.

Abraço,
Bruno Cardoso"""
    
    def enviar_mensagem(self, contato, tem_site=False):
        if self.parar_bot:
            return False
            
        telefone = self._limpar_telefone(contato.get('telefone', ''))
        
        if self._ja_enviado(telefone):
            print(f"⏭️  Pulando: {contato.get('nome', 'Desconhecido')} (já enviado)")
            return False
        
        mensagem = self.criar_mensagem(contato, tem_site)
        url = f"https://web.whatsapp.com/send?phone={telefone}&text={mensagem}"
        
        try:
            print(f"📤 Enviando para: {contato.get('nome', 'Desconhecido')}")
            self.driver.get(url)
            time.sleep(8)
            
            if self.parar_bot:
                print("🛑 Parando...")
                return False
            
            # Clica no botão de enviar
            btn_enviar = self.wait.until(EC.element_to_be_clickable((By.XPATH, '//button[@aria-label="Send"]')))
            btn_enviar.click()
            time.sleep(3)
            
            print(f"✅ Enviado para: {contato.get('nome', 'Desconhecido')}")
            self.stats["enviados"] += 1
            self._registrar_envio(contato, True)
            
            # Delay entre mensagens (20-30 segundos)
            time.sleep(25)
            return True
            
        except Exception as e:
            print(f"❌ Erro ao enviar para {contato.get('nome', 'Desconhecido')}: {str(e)[:50]}")
            self.stats["erros"] += 1
            self._registrar_envio(contato, False)
            time.sleep(5)
            return False
    
    def processar_lista(self, contatos_com_site, contatos_sem_site, limite_diario=80):
        """Processa listas respeitando limite diário"""
        total_processados = 0
        
        for contato in contatos_sem_site:
            if self.parar_bot:
                print("\n🛑 Bot parado pelo usuário")
                break
                
            if total_processados >= limite_diario:
                print(f"\n⚠️  Limite diário atingido ({limite_diario} mensagens)")
                break
            
            if self.enviar_mensagem(contato, tem_site=False):
                total_processados += 1
            
            # Pausa a cada 20 mensagens
            if total_processados > 0 and total_processados % 20 == 0:
                print("\n⏸️  Pausa de 5 minutos (segurança)...")
                time.sleep(300)
        
        for contato in contatos_com_site:
            if self.parar_bot:
                print("\n🛑 Bot parado pelo usuário")
                break
                
            if total_processados >= limite_diario:
                break
            
            if self.enviar_mensagem(contato, tem_site=True):
                total_processados += 1
            
            if total_processados > 0 and total_processados % 20 == 0:
                print("\n⏸️  Pausa de 5 minutos...")
                time.sleep(300)
    
    def exibir_relatorio(self):
        print("\n" + "="*60)
        print(f"📊 RELATÓRIO - {self.nicho.upper()}")
        print("="*60)
        print(f"✅ Enviados: {self.stats['enviados']}")
        print(f"❌ Erros: {self.stats['erros']}")
        print(f"📋 Total histórico: {len(self.historico)} contatos")
        print("="*60 + "\n")
    
    def fechar(self):
        try:
            self.driver.quit()
        except:
            pass

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='🤖 WhatsApp Bot - Sistema Escalável')
    parser.add_argument('arquivo', help='Caminho do arquivo JSON/CSV')
    parser.add_argument('--nicho', default='clientes', help='Nome do nicho (arquitetos, contadores, etc)')
    parser.add_argument('--limite', type=int, default=80, help='Limite diário de mensagens (padrão: 80)')
    parser.add_argument('--headless', action='store_true', help='Modo invisível (experimental)')
    
    args = parser.parse_args()
    
    if not Path(args.arquivo).exists():
        print(f"❌ Arquivo não encontrado: {args.arquivo}")
        sys.exit(1)
    
    print(f"\n🚀 Iniciando bot para: {args.nicho}")
    print(f"📁 Arquivo: {args.arquivo}")
    print(f"📊 Limite diário: {args.limite} mensagens\n")
    
    # Auto-detecta e processa arquivo
    from processador import processar_arquivo
    com_site, sem_site = processar_arquivo(args.arquivo)
    
    print(f"✅ {len(sem_site)} contatos SEM site")
    print(f"✅ {len(com_site)} contatos COM site\n")
    
    bot = WhatsAppBot(nicho=args.nicho, headless=args.headless)
    
    try:
        bot.login_whatsapp()
        bot.processar_lista(com_site, sem_site, limite_diario=args.limite)
        bot.exibir_relatorio()
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrompido pelo usuário")
    except Exception as e:
        print(f"\n❌ Erro: {e}")
    finally:
        bot.fechar()

if __name__ == "__main__":
    main()
