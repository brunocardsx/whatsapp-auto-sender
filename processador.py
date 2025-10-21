import json
import re
from pathlib import Path

def detectar_nicho(dados):
    """Auto-detecta o nicho baseado nos dados"""
    if not dados:
        return "clientes"
    
    primeiro = dados[0] if isinstance(dados, list) else dados
    categoria = primeiro.get('categoryName', '').lower()
    titulo = primeiro.get('title', '').lower()
    
    nichos = {
        'arquitet': 'arquitetos',
        'contab': 'contadores',
        'advogad': 'advogados',
        'médico': 'médicos',
        'dentista': 'dentistas',
        'salão': 'salões de beleza',
        'restaurante': 'restaurantes',
        'café': 'cafeterias',
        'barbearia': 'barbearias',
        'academia': 'academias',
        'clínica': 'clínicas',
        'pet shop': 'pet shops',
        'hotel': 'hotéis',
        'imobiliária': 'imobiliárias',
        'loja': 'lojas',
        'consultoria': 'consultorias'
    }
    
    texto = f"{categoria} {titulo}"
    for key, nicho in nichos.items():
        if key in texto:
            return nicho
    
    # Se não encontrou nicho específico, tenta extrair da categoria
    if categoria:
        # Remove palavras comuns
        categoria_limpa = categoria.replace('de', '').replace('da', '').replace('do', '').strip()
        if len(categoria_limpa) > 3:
            return categoria_limpa
    
    return "clientes"

def validar_telefone_whatsapp(tel):
    """Valida se é WhatsApp (celular)"""
    numeros = re.sub(r'[^\d]', '', tel)
    
    # Brasil: DDD + 9 + 8 dígitos
    if len(numeros) == 13 and numeros.startswith('55'):
        ddd = numeros[2:4]
        nono_digito = numeros[4]
        return nono_digito == '9'
    
    return False

def processar_json_google_maps(filepath):
    """Processa JSON do Google Maps Extractor"""
    with open(filepath, 'r', encoding='utf-8') as f:
        dados = json.load(f)
    
    com_site = []
    sem_site = []
    
    for item in dados:
        tel = item.get('phone', '')
        
        if not validar_telefone_whatsapp(tel):
            continue
        
        contato = {
            'nome': item.get('title', 'Sem nome'),
            'telefone': tel,
            'website': item.get('website'),
            'avaliacao': item.get('totalScore', 0),
            'reviews': item.get('reviewsCount', 0)
        }
        
        if item.get('website'):
            com_site.append(contato)
        else:
            sem_site.append(contato)
    
    # Prioriza por avaliações
    com_site.sort(key=lambda x: x['reviews'], reverse=True)
    sem_site.sort(key=lambda x: x['reviews'], reverse=True)
    
    return com_site, sem_site

def processar_csv(filepath):
    """Processa CSV (formato legado)"""
    import csv
    
    com_site = []
    sem_site = []
    
    with open(filepath, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        
        for row in reader:
            tel = row.get('Telefone', row.get('telefone', ''))
            
            if not validar_telefone_whatsapp(tel):
                continue
            
            contato = {
                'nome': row.get('Nome', row.get('nome', 'Sem nome')),
                'telefone': tel,
                'website': row.get('Website', row.get('website')),
                'avaliacao': float(row.get('Avaliação', row.get('avaliacao', 0))),
                'reviews': int(row.get('Reviews', row.get('reviews', 0)))
            }
            
            if contato['website']:
                com_site.append(contato)
            else:
                sem_site.append(contato)
    
    return com_site, sem_site

def processar_arquivo(filepath):
    """Detecta tipo e processa automaticamente"""
    path = Path(filepath)
    
    if not path.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {filepath}")
    
    if path.suffix.lower() == '.json':
        return processar_json_google_maps(filepath)
    elif path.suffix.lower() == '.csv':
        return processar_csv(filepath)
    else:
        raise ValueError(f"Formato não suportado: {path.suffix}")

def main():
    """Interface CLI para processamento"""
    import argparse
    
    parser = argparse.ArgumentParser(description='📊 Processador de Dados - Google Maps')
    parser.add_argument('arquivo', help='Arquivo JSON/CSV para processar')
    parser.add_argument('--output', help='Pasta de saída (padrão: dados/)')
    
    args = parser.parse_args()
    
    print(f"\n🔍 Processando: {args.arquivo}")
    
    com_site, sem_site = processar_arquivo(args.arquivo)
    
    # Auto-detecta nicho
    with open(args.arquivo, 'r', encoding='utf-8') as f:
        dados = json.load(f) if args.arquivo.endswith('.json') else []
    
    nicho = detectar_nicho(dados)
    
    print(f"\n✅ Nicho detectado: {nicho}")
    print(f"✅ {len(sem_site)} contatos SEM site")
    print(f"✅ {len(com_site)} contatos COM site")
    
    # Salva CSVs
    output_dir = Path(args.output or 'dados')
    output_dir.mkdir(exist_ok=True)
    
    import csv
    
    for lista, tipo in [(com_site, 'com_site'), (sem_site, 'sem_site')]:
        output_file = output_dir / f"{nicho}_{tipo}.csv"
        
        with open(output_file, 'w', encoding='utf-8', newline='') as f:
            if lista:
                writer = csv.DictWriter(f, fieldnames=lista[0].keys())
                writer.writeheader()
                writer.writerows(lista)
        
        print(f"💾 Salvo: {output_file}")
    
    print("\n✅ Processamento concluído!\n")

if __name__ == "__main__":
    main()

