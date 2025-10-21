# WhatsApp Auto Sender

Bot automatizado para envio de mensagens personalizadas no WhatsApp Web.

## Como funciona

Processa arquivos JSON/CSV do Google Maps, filtra automaticamente contatos com e sem website, e envia mensagens personalizadas via WhatsApp Web.

## Instalação

```bash
git clone https://github.com/brunocardsx/whatsapp-auto-sender.git
cd whatsapp-auto-sender
pip install -r requirements.txt
```

## Uso

Interface gráfica:
```bash
python gui.py
```

Linha de comando:
```bash
python whatsapp_bot.py arquivo.json --nicho "arquitetos" --limite 50
```

## Formato do arquivo

JSON do Google Maps:

```json
[
  {
    "title": "Nome da Empresa",
    "phone": "+55 11 99999-9999",
    "website": "https://exemplo.com",
    "categoryName": "Arquiteto"
  }
]
```

## Recursos

- Detecção automática de nicho
- Filtragem de contatos com/sem website
- Mensagens personalizadas para cada tipo
- Histórico de envios (evita duplicatas)
- Limite diário e pausas de segurança
- Interface gráfica com dashboard

## Requisitos

- Python 3.8+
- Google Chrome
- WhatsApp no celular

## Aviso

Use com responsabilidade. Recomendado apenas para prospecção ética e personalizada.

## Licença

MIT
