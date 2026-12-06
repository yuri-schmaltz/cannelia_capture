# Resultados de validação funcional

Registro das validações feitas em sessão real e das limitações encontradas.
O procedimento e o checklist completo estão em [VALIDATION.md](VALIDATION.md).

## 2026-12-06 — Wayland (weston 13 aninhado)

Ambiente: Linux Mint 22.3, sessão Wayland criada com `weston 13.0.0`
(backend X11 aninhado dentro de Xvfb, sem alterar o desktop do usuário).
`XDG_SESSION_TYPE=wayland`, `GDK_BACKEND=wayland`, sem serviço de captura do
Cinnamon na sessão.

| Item | Resultado |
| --- | --- |
| Inicialização e `--check` | Aprovado: `session_type: wayland`, `display: GdkWaylandDisplay`, `backend: X11Backend` |
| GUI interativa | Aprovado: janela `GdkWaylandWindow` renderizada (612×321, conteúdo real) |
| Tela inteira / `--monitor` | Reprovado, como esperado: `A alternativa X11 não conseguiu ler a tela. Verifique se a sessão é X11.`, código 1 |
| `--area` | Reprovado, como esperado: `Selecionar uma região requer o serviço de captura do Cinnamon.`, código 1 |
| `--window` | Reprovado, como esperado: `Capturar uma janela requer o serviço de captura do Cinnamon.`, código 1 |
| `--select-window` | Recusado na validação de argumentos, código 2 |
| Arquivos residuais | Nenhum arquivo de captura temporário |

Conclusão: **o app não captura em Wayland**, mas abre, desenha a interface e
falha de forma controlada, com mensagem que explica a causa. Não há suporte a
portal de captura; o fallback X11 não tem janela raiz para ler.

Defeito encontrado e corrigido nesta validação: `--check` anunciava
`capabilities.screen: true` mesmo sem display X11. Agora a capacidade é
consultada do backend ativo e, quando indisponível, `warnings` explica que a
captura de tela não está disponível.

## 2026-12-06 — Cinnamon recente (`org.cinnamon.Screenshot`)

Ambiente disponível: Cinnamon **6.6.9** (Linux Mint 22.3), que exporta apenas
`org.gnome.Shell.Screenshot` (backend legado). Não há Cinnamon ≥ 6.8 nos
repositórios habilitados, não há runtime de containers e não foi possível
instalar pacotes do sistema nesta sessão.

Verificações realizadas:

- O serviço `org.cinnamon.Screenshot` **surge no Cinnamon 6.8.0** (ausente no
  6.6.9; presente em 6.8.0, 6.8.2, 6.8.4 e nos ramos `master.mint22`/`master.mint27`).
- O contrato em `upstream/org.cinnamon.Screenshot.xml` foi comparado com a
  interface exportada pelo Cinnamon 6.8.4: **idêntico** nos sete métodos
  (`Screenshot`, `ScreenshotWindow`, `ScreenshotWindowById`, `ScreenshotArea`,
  `SelectArea`, `SelectWindow`, `PickColor`), com mesmos tipos, nomes e direções.
- `tests/test-new-service.py` exercita o cliente contra um **serviço D-Bus real**
  que implementa exatamente esse XML: detecção do serviço, captura de tela,
  área, janela ativa, janela por id, seleção interativa de área e de janela,
  escrita direta de PNG, delegação da área de transferência ao compositor,
  propagação de erro e remoção do arquivo reservado em falha. 11 testes, todos
  aprovados. Como o GLib valida os parâmetros contra o XML, qualquer divergência
  de assinatura no cliente faz o teste falhar.

Limite real: isso valida o **lado cliente** contra o contrato publicado. **Não**
valida o comportamento do compositor — seleção de janela por clique, sombras,
posse da área de transferência, flash e temporizador em uma sessão Cinnamon ≥ 6.8
continuam pendentes e exigem o checklist de [VALIDATION.md](VALIDATION.md) em
uma máquina com essa versão.

## Reprodução da sessão Wayland

Sem instalar nada no sistema (pacote extraído em diretório temporário):

```bash
mkdir -p /tmp/wl/root /tmp/wl/run && chmod 700 /tmp/wl/run
cd /tmp/wl && apt-get download weston libweston-13-0
for f in *.deb; do dpkg -x "$f" /tmp/wl/root; done

export WLIB=/tmp/wl/root/usr/lib/x86_64-linux-gnu
export XDG_RUNTIME_DIR=/tmp/wl/run
export LD_LIBRARY_PATH="$WLIB:$WLIB/weston"
export WESTON_DATA_DIR=/tmp/wl/root/usr/share/weston
map=""; for f in "$WLIB"/libweston-13/*.so "$WLIB"/weston/*.so; do map="${map}${f##*/}=$f;"; done
export WESTON_MODULE_MAP="$map"

cat > /tmp/wl/weston.ini <<EOF
[core]
shell=desktop-shell.so
require-input=false
idle-time=0
[shell]
client=/tmp/wl/root/usr/libexec/weston-desktop-shell
locking=false
[input-method]
path=/tmp/wl/root/usr/libexec/weston-keyboard
EOF

xvfb-run -a -s "-screen 0 1280x800x24" \
  /tmp/wl/root/usr/bin/weston --backend=x11 --socket=wayland-val --config=/tmp/wl/weston.ini &
```

Depois, em outro terminal:

```bash
export XDG_RUNTIME_DIR=/tmp/wl/run WAYLAND_DISPLAY=wayland-val
export XDG_SESSION_TYPE=wayland GDK_BACKEND=wayland
unset DISPLAY
dbus-run-session -- /usr/bin/python3 run-screenshot.py --check
```
