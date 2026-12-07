# Solução de problemas

Guia por sintoma. Em quase todos os casos, comece pelo diagnóstico:

```bash
cannelia-capture --check
```

Ele informa o backend ativo, o tipo de sessão, as capacidades por modo, a pasta
de destino e os avisos — sem capturar nada.

## O app não abre

Execute pelo terminal e veja a mensagem:

```bash
cannelia-capture --check
cannelia-capture --interactive
```

Use `/usr/bin/python3` e instale as dependências do README. Um Python de
ambiente virtual pode não enxergar `gi`, GTK ou XApp. O app requer uma sessão
gráfica; ele não captura uma sessão remota ou headless por conta própria.

## A primeira execução demora

Na primeira execução em um clone (modo de desenvolvimento), o app compila o
schema e os catálogos de tradução em `.local-screenshot/`. Isso leva alguns
segundos e só acontece quando a fonte muda. No pacote Debian esses recursos já
vêm compilados.

## Região, janela ou sombras indisponíveis

`--check` mostra `capabilities` e `warnings`. No Cinnamon 6.6 o esperado é
`LegacyBackend`: capturar a janela ativa funciona, mas escolher a janela por
clique e controlar a sombra exigem o serviço novo (`CinnamonBackend`). Sem
serviço do Cinnamon, o app usa o fallback X11 e explica o motivo quando um modo
não é suportado. Não instale um Cinnamon de desenvolvimento apenas para usar o
app.

## Estou em Wayland e nenhuma captura funciona

O app não tem suporte a Wayland: ele usa o fallback X11, que precisa da janela
raiz do X11. A interface abre e desenha normalmente, mas toda captura falha com
mensagem explícita e código de saída 1. `--check` mostra `session_type: wayland`,
`capabilities.screen: false` e um aviso em `warnings`. Use uma sessão X11 (o
padrão do Linux Mint). Não há portal de captura genérico implementado.

## Os atalhos não respondem

Confira **Configurações do Sistema → Teclado → Atalhos personalizados**. Os
comandos devem apontar para o lançador instalado com `--area` ou `--window`
conforme a ação. O caminho é expandido pelo instalador. Confira conflitos com
outros gerenciadores de atalhos ou apps. Os dois Shifts são equivalentes para o
Cinnamon.

Se instalou com `--no-shortcuts`, configure manualmente ou execute o instalador
novamente sem esse argumento. Quando outra função do sistema usa uma das
combinações do app, o instalador **substitui** a combinação conflitante
(mantendo o atalho alheio, sem aquela combinação) e restaura o valor anterior na
remoção; a saída do instalador lista o que foi substituído.

## A imagem não apareceu na pasta esperada

Confira o destino nas Preferências e se o salvamento automático está ativo. Por
padrão o destino é a subpasta de capturas dentro de **Imagens** — o nome
acompanha o idioma da sessão (**Capturas** em português brasileiro,
`Screenshots` em inglês, e assim por diante) e a pasta é criada quando falta.
Uma pasta removida, um volume desmontado ou falta de permissão gera erro: o app
não salva em outra pasta silenciosamente. No editor, **Salvar** permite escolher
outro destino mesmo quando a pasta padrão ficou indisponível. Veja
[CONFIGURATION.md](CONFIGURATION.md).

## O arquivo foi salvo, mas não foi copiado

No Cinnamon 6.6 a cópia depende do GTK e do gerenciador da área de transferência
da sessão. A mensagem distingue a falha de cópia da gravação. Teste colar em um
editor de imagens e veja se um gerenciador de clipboard está interceptando ou
descartando imagens. O arquivo salvo permanece válido.

## O flash não aparece

Ative **Preferências → Comportamento → Usar flash**. O backend antigo envia essa
preferência ao serviço. O fallback X11 não implementa o flash do compositor;
verifique o backend com `--check`.

## A captura pegou a janela errada

Na interface antiga, a janela capturada é a que estiver ativa **depois** que a
GUI desaparece. Clique na janela desejada antes do fim do atraso. Escolher a
janela por clique (`--select-window`) exige o serviço novo.

## Notificações não aparecem, ou "Abrir pasta" não funciona

As notificações são enviadas por D-Bus ao daemon da sessão, substituindo o popup
anterior do app. Se nada aparece, verifique se há um daemon de notificações
ativo (`org.freedesktop.Notifications`). A ação **Abrir pasta** usa
`org.freedesktop.FileManager1` e, se esse serviço não existir, abre a pasta com o
aplicativo padrão. Ações de popups antigos são ignoradas de propósito.

## O ícone não aparece no menu ou na janela

O ícone próprio é instalado no tema de ícones do usuário
(`~/.local/share/icons/hicolor/scalable/apps/cannelia-capture.svg`) e junto do
app. Se o menu ainda mostra o ícone antigo, atualize o cache:

```bash
gtk-update-icon-cache -q -t ~/.local/share/icons/hicolor
```

Sem o ícone próprio, o app usa `applets-screenshooter` do Cinnamon como reserva.

## Há duas entradas no menu

Acontece quando a instalação por usuário e o pacote Debian estão ativos ao mesmo
tempo. Remova uma delas:

```bash
# remover a instalação por usuário (preserva preferências e restaura atalhos)
/usr/bin/python3 ~/.local/share/cinnamon-screenshot-local/install-screenshot.py --uninstall

# ou remover o pacote
sudo apt remove cannelia-capture
```

Depois, associe os atalhos ao lançador que ficou.

## Vários monitores e índice

`--monitor` usa índice começando em zero. Um índice indisponível recai na tela
inteira. Na interface, o modo **Monitor** só fica disponível com mais de um
monitor, e captura o monitor onde a janela está.

## Uma nova captura informa que já há outra em andamento

Termine ou cancele o seletor anterior com Esc. Capturas com temporizador também
ocupam o bloqueio até terminar. Fechar o processo libera o bloqueio do kernel; a
mera presença do arquivo `capture.lock` não significa que o app continua
ocupado. Não é preciso apagar esse arquivo.

## O recorte não corresponde ao que marquei

O recorte é calculado em pixels da imagem, não da tela: zoom e rolagem não
alteram o resultado. Ajustar as oito alças ou mover a seleção mantém os limites
dentro da imagem. **Desfazer** (ou Ctrl+Z) restaura a imagem anterior.

## Quero restaurar os padrões

Feche o app e faça uma cópia de segurança das preferências antes de alterar:

```bash
cp -a ~/.config/cinnamon-screenshot-local ~/.config/cinnamon-screenshot-local.backup
```

As configurações estão no arquivo
`~/.config/cinnamon-screenshot-local/glib-2.0/settings/keyfile`. Remover esse
arquivo faz o próximo início recriar as preferências padrão. Essa ação perde
suas opções personalizadas e não apaga as imagens.

## Como coletar informações para um relato

```bash
cannelia-capture --version
cannelia-capture --check
# opcional: ver o tráfego D-Bus da sessão
dbus-monitor --session "destination='org.cinnamon.Screenshot'" \
                             "destination='org.gnome.Shell.Screenshot'"
```

## Reportar um problema

Abra uma issue com a versão do Cannelia Capture, Mint/Cinnamon, tipo de sessão
(X11/Wayland), saída de `--check`, passos e erro observado. Remova informações
pessoais de logs e imagens antes de anexá-los. Não publique PATs, credenciais,
capturas privadas ou arquivos de preferências completos.
