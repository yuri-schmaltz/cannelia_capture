# Linha de comando

Referência completa do comando. Nos exemplos, `cannelia-capture` é o lançador do
pacote Debian; na instalação por usuário use
`~/.local/bin/cinnamon-screenshot-local`, e no clone use `./run-screenshot.py`.

## Opções

| Opção | Argumento | Efeito |
| --- | --- | --- |
| `-i`, `--interactive` | — | Abre a interface gráfica |
| `-a`, `--area` | — | Seleciona uma região retangular |
| `-w`, `--window` | — | Captura a janela ativa |
| `--select-window` | — | Escolhe uma janela com o mouse (requer o serviço novo) |
| `-m`, `--monitor` | `INDEX` | Captura um monitor (índice começa em 0) |
| `-c`, `--clipboard` | — | Envia a captura para a área de transferência |
| `-f`, `--file` | `PATH` | Salva exatamente em `PATH` |
| `-d`, `--delay` | `SECONDS` | Espera antes de capturar (0–3600) |
| `-p`, `--include-pointer` | — | Inclui o ponteiro do mouse |
| `-s`, `--include-shadow` | — | Inclui a sombra da janela |
| `--no-notification` | — | Não exibe notificações |
| `--profile` | — | Imprime o tempo até salvar como JSON no stderr |
| `--check` | — | Diagnóstico sem capturar |
| `--version` | — | Nome e versão do produto |
| `-h`, `--help` | — | Lista de opções |

Sem nenhuma opção, o app segue as preferências: salva automaticamente na pasta
padrão e copia para a área de transferência, se assim estiver configurado.

## Regras de validação

Estas combinações são recusadas com **código 2** e uma mensagem de uso:

- `--delay` fora de 0–3600;
- `--window`, `--select-window`, `--area` e `--monitor` usados juntos;
- `--include-shadow` sem `--window` ou `--select-window`;
- `--interactive` combinado com `--delay`, `--include-pointer` ou
  `--include-shadow` (use as Preferências);
- `--select-window` quando o serviço novo do Cinnamon não está disponível.

## Códigos de saída

| Código | Significado |
| --- | --- |
| `0` | Sucesso (inclui `--help`, `--version` e `--check`) |
| `1` | Falha de captura, de salvamento ou de cópia; cancelamento quando `--file` foi informado; fechar o editor sem salvar quando `--file` foi informado |
| `2` | Argumentos inválidos |

## Exemplos

```bash
# Interface
cannelia-capture --interactive

# Capturas com as preferências atuais
cannelia-capture
cannelia-capture --area
cannelia-capture --window
cannelia-capture --monitor 0

# Destino explícito e atraso
cannelia-capture --delay 3 --file "$HOME/Imagens/captura.png"

# Copiar sem salvar; com --file faz as duas coisas
cannelia-capture --clipboard
cannelia-capture --clipboard --file /tmp/captura.png

# Medir o tempo até salvar, sem notificação
cannelia-capture --file /tmp/captura.png --profile --no-notification
```

Sem extensão reconhecida no caminho, o arquivo é gravado como PNG. Um índice de
monitor indisponível recai na tela inteira. `--file` nunca sobrescreve um
arquivo existente quando a escrita é feita pelo compositor.

## `--check`

Imprime um JSON com o estado do ambiente e sai sem capturar:

```json
{
  "backend": "LegacyBackend",
  "service_available": true,
  "title": "Cannelia Capture",
  "module": "/usr/share/cannelia-capture/src/cannelia_capture/application.py",
  "session_type": "x11",
  "display": "GdkX11Display",
  "desktop": "X-Cinnamon",
  "monitors": 1,
  "capabilities": {
    "screen": true, "monitor": false, "window": true,
    "select_window": false, "area": true, "clipboard": false
  },
  "save_directory": {"path": "/home/usuario/Imagens/Capturas", "available": true},
  "warnings": []
}
```

| Campo | Significado |
| --- | --- |
| `backend` | Backend ativo (`CinnamonBackend`, `LegacyBackend` ou `X11Backend`) |
| `service_available` | Há serviço de captura do compositor |
| `session_type` | `x11`, `wayland` ou `unknown` |
| `display` | Tipo do display GTK (`GdkX11Display`, `GdkWaylandDisplay`) |
| `desktop` | `XDG_CURRENT_DESKTOP` |
| `monitors` | Número de monitores |
| `capabilities` | O que o backend ativo consegue fazer |
| `save_directory` | Pasta de destino e se está disponível |
| `warnings` | Modos pedidos sem suporte, pasta indisponível, captura de tela indisponível |

Use `--check` em scripts de diagnóstico: ele não cria capturas e não altera o
sistema além de garantir a pasta padrão.

## `--profile`

Imprime no stderr um JSON com o tempo entre a entrada no lançador e o arquivo
salvo:

```json
{"event": "saved", "elapsed_ms": 412.7, "path": "/tmp/captura.png"}
```

## Dicas para scripts

- Combine `--no-notification` para não depender de um daemon de notificações.
- Use `--file` quando precisar do caminho exato e do código de saída para
  distinguir falha de cancelamento.
- Para capturas por atalho, configure as preferências em vez de passar flags:
  elas valem para o próximo acionamento.
