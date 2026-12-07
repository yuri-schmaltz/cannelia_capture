# Configuração

Onde ficam as preferências, o que cada chave faz e como alterá-las sem a
interface.

## Onde as preferências ficam

| Conteúdo | Instalação por usuário | Pacote Debian |
| --- | --- | --- |
| Preferências | `~/.config/cinnamon-screenshot-local` | idem (compartilhadas) |
| Cache | `~/.cache/cinnamon-screenshot-local` | idem |
| Aplicativo | `~/.local/share/cinnamon-screenshot-local` | `/usr/share/cannelia-capture` |
| Lançador | `~/.local/bin/cinnamon-screenshot-local` | `/usr/bin/cannelia-capture` |
| Entrada de menu | `~/.local/share/applications/cinnamon-screenshot-local.desktop` | `/usr/share/applications/cannelia-capture.desktop` |
| Ícone | `~/.local/share/icons/hicolor/scalable/apps/cannelia-capture.svg` | `/usr/share/icons/hicolor/scalable/apps/cannelia-capture.svg` |
| Bloqueios e notificação | `$XDG_RUNTIME_DIR/cinnamon-screenshot-<uid>` | idem |

As duas formas de instalação **compartilham as preferências**, então trocar de
uma para outra não perde nada. No modo de desenvolvimento (clone), tudo vai para
`.local-screenshot/` no próprio repositório.

O arquivo editável é
`~/.config/cinnamon-screenshot-local/glib-2.0/settings/keyfile`.

## Chaves do schema `org.cinnamon.screenshot`

| Chave | Tipo | Padrão | Efeito |
| --- | --- | --- | --- |
| `save-directory` | `s` (URI) | subpasta de capturas em Imagens | Pasta de destino |
| `default-file-type` | enum `png`/`jpg`/`bmp`/`tiff` | `png` | Formato do nome sugerido e do salvamento automático |
| `launch-file-manager-after-save` | `b` | `false` | Abre o gerenciador de arquivos após salvar |
| `delay` | `i` (0–3600) | `0` | Segundos de espera antes de capturar |
| `include-pointer` | `b` | `false` | Inclui o ponteiro do mouse |
| `include-shadow` | `b` | `true` | Inclui a sombra da janela (só com o serviço novo) |
| `autosave-to-file` | `b` | `true` | Salva sem abrir o editor |
| `autosave-to-clipboard` | `b` | `true` | Copia para a área de transferência ao salvar |
| `use-flash` | `b` | `true` | Flash sobre a área capturada |

As preferências são lidas **a cada captura**, inclusive pelas capturas por
atalho: alterar um valor vale para a próxima captura, sem reiniciar o app.

## Como alterar

**Pela interface:** menu ⋮ → Preferências.

**Pela linha de comando:**

```bash
# ver um valor
gsettings get org.cinnamon.screenshot delay

# alterar
gsettings set org.cinnamon.screenshot delay 3
gsettings set org.cinnamon.screenshot default-file-type 'jpg'
gsettings set org.cinnamon.screenshot autosave-to-clipboard false

# voltar ao padrão
gsettings reset org.cinnamon.screenshot delay
```

**Pela interface do sistema:** `dconf-editor` em
`/org/cinnamon/screenshot/`.

**Pelo arquivo:** edite o `keyfile` citado acima com o app fechado.

## Pasta padrão de capturas

A pasta padrão é uma **subpasta dentro de Imagens**, com o nome no idioma da
sessão (`LANGUAGE`, `LC_MESSAGES` ou `LANG`):

| Idioma | Nome |
| --- | --- |
| Português | `Capturas` |
| Espanhol, galego | `Capturas` |
| Inglês | `Screenshots` |
| Francês, catalão | `Captures` |
| Alemão | `Bildschirmfotos` |
| Italiano | `Schermate` |
| Russo | `Снимки экрана` |
| Japonês | `スクリーンショット` |
| Chinês simplificado / tradicional | `屏幕截图` / `螢幕截圖` |
| Outros | `Screenshots` (reserva) |

Regras:

- a pasta é **criada automaticamente** quando falta;
- instalações que ainda apontavam para a própria pasta Imagens são migradas para
  a subpasta;
- uma pasta escolhida por você **nunca é substituída**;
- se a pasta configurada ficar indisponível, o app **gera erro** e não salva em outro
  lugar silenciosamente.

## Idioma da interface

O idioma segue `LANGUAGE`, `LC_MESSAGES` ou `LANG`. Para testar outro idioma sem
alterar o sistema:

```bash
LANGUAGE=en_US ~/.local/bin/cinnamon-screenshot-local --interactive
LANGUAGE=pt_BR ~/.local/bin/cinnamon-screenshot-local --interactive
```

O app tem catálogo próprio apenas para **pt-BR**; para os demais idiomas ele usa
o catálogo `cinnamon` do sistema e, para o que não houver tradução, o texto em
inglês.

## Atalhos

Os atalhos **não** são preferências do app: ficam no Cinnamon, em
**Configurações do Sistema → Teclado → Atalhos personalizados**
(`org.cinnamon.desktop.keybindings`). O instalador por usuário cria três entradas
(Super+Shift+A/S/D) e, se outra função já usar uma dessas combinações, substitui
a combinação conflitante guardando o valor anterior para restaurar na remoção.
O pacote Debian não altera atalhos: associe manualmente.

## Backup e restauração

```bash
cp -a ~/.config/cinnamon-screenshot-local ~/.config/cinnamon-screenshot-local.backup
```

Apagar o arquivo `keyfile` faz o próximo início recriar os padrões. Essa ação
perde as opções personalizadas, mas não apaga capturas.
