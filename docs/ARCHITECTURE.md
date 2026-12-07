# Arquitetura

Como o Cannelia Capture funciona por dentro: módulos, fluxos, contratos e as
decisões que explicam o comportamento observável.

## Visão geral em camadas

```
  atalhos / menu / terminal
            │
            ▼
   run-screenshot.py          prepara schemas, traduções e caminhos
            │
            ▼
   application.py             interpreta a linha de comando e orquestra
     │        │        │
     ▼        ▼        ▼
  prefs.py  main_window.py  util.py        (preferências, UI, utilidades)
     │                        │
     └───────────┬────────────┘
                 ▼
        screenshot_backend.py             escolhe o backend ativo
          │            │            │
          ▼            ▼            ▼
    backends/      backends/      backends/
    cinnamon.py    legacy.py      x11.py     (contratos D-Bus e fallback)
```

O núcleo não conhece GTK além do necessário: os backends entregam resultados
por callback (`on_done`), o que permite trocar a origem da imagem sem mudar a
interface.

## Mapa de módulos

| Arquivo | Responsabilidade |
| --- | --- |
| `cli.py` | Parser de argumentos; não carrega GTK, o que mantém `--help` e `--version` instantâneos |
| `application.py` | Orquestração: modo de captura, atraso, bloqueio, destino, notificação e `--check` |
| `screenshot_backend.py` | Roteador: escolhe o backend ativo e lembra qual atendeu cada chamada |
| `backends/cinnamon.py` | Contrato novo `org.cinnamon.Screenshot` (Cinnamon ≥ 6.8) |
| `backends/legacy.py` | Contrato antigo `org.gnome.Shell.Screenshot` (Cinnamon 6.6) |
| `backends/x11.py` | Fallback sem serviço: lê a janela raiz do X11 |
| `backends/base.py` | Contrato mínimo dos backends (retorna `None` e registra erro) |
| `prefs.py` | GSettings, pasta padrão de capturas e migração |
| `util.py` | Salvar, área de transferência, monitores, nomes de arquivo, notificações, ícone |
| `main_window.py` | Janela GTK: modos, prévia, recorte, zoom, desfazer, salvar, Preferências, Sobre |
| `selection.py` | Geometria do recorte em pixels da imagem, independente de zoom |
| `localization.py` | gettext do app com o catálogo do Cinnamon como reserva |
| `runtime.py` | Diretório de runtime, bloqueio entre processos e permissões de arquivo |
| `capture_result.py` | `SavedCapture`: caminho já gravado pelo compositor e pixbuf opcional |
| `branding.py` | Nome, versão e URL do produto |

## Fluxo de uma captura

1. `run-screenshot.py` prepara o ambiente (schemas compilados, catálogos, caminhos)
   e chama `application.main()`.
2. `main()` valida argumentos e decide a ação: área de transferência, arquivo
   explícito, interface, salvamento automático ou editor.
3. `ScreenshotApplication.capture()` adquire o `CaptureLock` — se outro processo
   já estiver capturando, a chamada é recusada com mensagem.
4. O modo é resolvido: `select_window`, `window`, `area`, `monitor` ou `screen`.
   Modos interativos (`area` sem retângulo, `select_window`) pedem primeiro a
   seleção ao compositor e só então capturam.
5. O roteador envia a chamada ao backend ativo; o resultado chega por callback.
6. Se o destino é um PNG novo e há serviço do Cinnamon, o **compositor grava o
   arquivo direto** (`capture_file`); caso contrário, o pixbuf é decodificado e
   `util.save_pixbuf` grava de forma atômica.
7. Cópia para a área de transferência: pelo compositor quando ele a suporta,
   pelo GTK nos demais casos.
8. Notificação com a ação **Abrir pasta**, substituindo a anterior.

## Backends e seleção

O roteador (`screenshot_backend.Backend`) escolhe nesta ordem:

1. `CinnamonBackend` — se `org.cinnamon.Screenshot` tem dono;
2. `LegacyBackend` — se `org.gnome.Shell.Screenshot` tem dono **e** a sessão é
   Cinnamon (`XDG_CURRENT_DESKTOP` contém `x-cinnamon`);
3. `X11Backend` — nos demais casos.

| Capacidade | Cinnamon (novo) | Legado (6.6) | X11 |
| --- | --- | --- | --- |
| Tela inteira | sim | sim | sim |
| Retângulo/monitor | sim | sim | sim |
| Janela ativa | sim | sim | não |
| Janela por clique | sim | não | não |
| Seletor de região | sim | não | não |
| Sombra da janela | sim | não | não |
| Ponteiro em região | sim | não | não |
| Cópia pelo compositor | sim | não (GTK) | não (GTK) |
| Flash | pelo serviço | preferência enviada | não |

`Backend.error()`, `cancelled()` e `handles_clipboard()` leem o backend que
**atendeu a última chamada**, não o ativo no momento do callback — assim um
serviço que troca de dono no meio de uma captura não apaga a mensagem real.

## Contratos D-Bus

`org.cinnamon.Screenshot` (Cinnamon ≥ 6.8), objeto `/org/cinnamon/Screenshot`:

| Método | Assinatura de entrada | Saída |
| --- | --- | --- |
| `Screenshot` | `(bsb)` — cursor, arquivo, copiar | `(bs)` — sucesso, arquivo usado |
| `ScreenshotWindow` | `(bbsb)` — sombra, cursor, arquivo, copiar | `(bs)` |
| `ScreenshotWindowById` | `(tbbsb)` — id, sombra, cursor, arquivo, copiar | `(bs)` |
| `ScreenshotArea` | `(iiiibsb)` — x, y, largura, altura, cursor, arquivo, copiar | `(bs)` |
| `SelectArea` | — | `(iiii)` |
| `SelectWindow` | — | `(t)` |
| `PickColor` | — | `(a{sv})` |

O snapshot usado pelos testes está em `upstream/org.cinnamon.Screenshot.xml` e
foi conferido contra o Cinnamon 6.8.4: idêntico.

`org.gnome.Shell.Screenshot` (Cinnamon 6.6) usa `(bbs)`, `(bbbs)` e `(iiiibs)`,
sem cópia para a área de transferência — por isso o cliente copia pelo GTK.

Outros serviços: `org.freedesktop.Notifications` (notificações com substituição)
e `org.freedesktop.FileManager1` (`ShowItems`, com reserva para
`Gio.AppInfo.launch_default_for_uri`).

## Laço principal e assíncrono

O app usa `Gtk.main()` com `GLib.idle_add` e `GLib.timeout_add_seconds`. Nenhuma
chamada D-Bus bloqueia a interface: `Gio.DBusProxy.call()` entrega o resultado em
callback. O atraso da captura é um `timeout_add_seconds`, cancelado em `quit()`.

## Concorrência e estado em disco

- **Bloqueio de captura:** `flock` em `capture.lock` no diretório de runtime;
  soltar o arquivo ou encerrar o processo libera o bloqueio.
- **Diretório de runtime:** `$XDG_RUNTIME_DIR/cinnamon-screenshot-<uid>` (ou
  `/tmp` como reserva), modo 0700, validado quanto a dono, permissões e symlink.
- **Notificações:** `notification.json` guarda id, dono e token; o `token` impede
  que uma ação de popup antigo abra a pasta errada. A troca é serializada com
  `flock` em `notification.lock`.

## Salvamento

- **Direto:** quando o destino é `.png`, não existe e há serviço do Cinnamon, o
  compositor grava o arquivo e o cliente evita decodificar e regravá-lo.
- **Atômico:** `save_pixbuf` grava num temporário no mesmo diretório e faz
  `os.replace`; um erro de codificação não destrói o arquivo anterior.
- **Permissões:** as capturas seguem o umask do usuário (antes eram 0600).
- **Nomes únicos:** `Captura de tela AAAA-MM-DD HH-MM-SS.ffffff-<8 hex>.<ext>`.

## Preferências

`prefs.py` lê o schema `org.cinnamon.screenshot` a cada captura. A pasta padrão é
uma subpasta de **Imagens** com o nome no idioma da sessão, criada quando falta;
instalações que apontavam para a própria pasta Imagens são migradas, e uma pasta
escolhida pelo usuário nunca é substituída. Detalhes em
[CONFIGURATION.md](CONFIGURATION.md).

## Interface

`main-window.ui` é carregado por `Gtk.Builder`; `localization.load_builder`
traduz os nós `translatable="yes"` antes de construir a janela. A prévia é um
`GtkDrawingArea` desenhado com cairo; o recorte vive em coordenadas de pixel da
imagem (`selection.Selection`), com oito alças, movimentação, zoom de ajuste a
400% e histórico de desfazer que compartilha os pixels do pixbuf pai.

## Internacionalização

Domínio `cinnamon-screenshot-local`, com o catálogo `cinnamon` do sistema como
reserva e o texto original em inglês como último recurso. Os catálogos `.po`
vivem em `src/cannelia_capture/po/`; o template `.pot` é gerado por
`tools/check-translations.py`, que também falha se alguma string traduzível
faltar em um catálogo.

## Ícone

`packaging/cannelia-capture.svg` é a fonte. O instalador por usuário e o
empacotador copiam o SVG para dentro do app e para o tema de ícones; em tempo de
execução `util.app_icon_name()` procura `cannelia-capture` e só usa
`applets-screenshooter` se o ícone próprio não for encontrado.

## Instalação e empacotamento

- **Por usuário:** `install-screenshot.py` copia o app para
  `~/.local/share/cinnamon-screenshot-local`, cria o lançador e a entrada de
  menu, instala o ícone e gerencia os atalhos do Cinnamon (com backup e
  restauração, substituindo combinações conflitantes).
- **Pacote Debian:** `tools/build-deb.py` monta o pacote `all` de forma
  reproduzível (`SOURCE_DATE_EPOCH`), com schema compilado, catálogos `.mo`,
  ícone, página de manual e `md5sums`.

## Testes

| Suíte | O que cobre |
| --- | --- |
| `tests/test-screenshot-local.py` | Interface, recorte, preferências, backends, salvamento, notificações, instalador e atalhos, com imagens sintéticas |
| `tests/test-new-service.py` | Cliente contra um serviço D-Bus real exportado a partir do XML do upstream |
| `tests/test-deb.py` | Versão, arquitetura, lintian, reprodutibilidade e execução do pacote extraído |

Nenhuma suíte comprova captura real em um compositor: isso é o que
[VALIDATION.md](VALIDATION.md) e [VALIDATION-RESULTS.md](VALIDATION-RESULTS.md)
cobrem.

## Decisões e trade-offs

- **GTK3 e XApp:** mantidos porque Cinnamon e XApp são GTK3; migrar para GTK4
  exigiria reconstruir as Preferências e perderia o visual do Mint.
- **Sem portal de captura:** o app fala direto com o serviço do Cinnamon; em
  Wayland ele abre e falha de forma explícita, sem tentar um portal genérico.
- **Escrita direta pelo compositor:** evita decodificar e regravá-la, mas só
  vale para PNG novo; nos demais casos há uma gravação atômica pelo cliente.
- **Python:** o custo é a inicialização (≈0,5 s com GTK carregado); o ganho é
  manter o app alinhado ao ecossistema do Cinnamon.
