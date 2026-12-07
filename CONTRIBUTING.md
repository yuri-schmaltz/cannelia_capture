# Contribuir

O foco é um aplicativo de captura independente para o Cinnamon. Preserve os
créditos do upstream e use GPL-2.0-or-later para contribuições incluídas no
programa. A origem dos componentes está em [NOTICE.md](NOTICE.md).

## Ambiente de desenvolvimento

Use o Python do sistema (ele enxerga `gi`, GTK e XApp):

```bash
sudo apt update
sudo apt install git python3 python3-gi python3-gi-cairo python3-cairo \
  gir1.2-gtk-3.0 gir1.2-xapp-1.0 python3-xapp gettext libglib2.0-bin \
  desktop-file-utils
```

Para rodar a suíte sem uma sessão do Cinnamon, instale também `xvfb`, `xauth`,
`dbus-x11`, `cinnamon-desktop-data`, `librsvg2-common`, `shared-mime-info` e
`at-spi2-core`. O pacote de dados fornece os schemas reais de atalhos usados
pelos testes; ele não inicia nem substitui o desktop.

## Executar

```bash
./run-screenshot.py --interactive
./run-screenshot.py --check
./run-screenshot.py --area --file /tmp/captura.png
```

Preferências e cache de desenvolvimento ficam em `.local-screenshot/`,
separados da instalação do usuário. `--help` e `--version` funcionam sem
carregar GTK nem criar estado do usuário.

## Testes

| Suíte | Comando | O que cobre |
| --- | --- | --- |
| Regressão | `dbus-run-session -- xvfb-run -a /usr/bin/python3 tests/test-screenshot-local.py` | Interface, recorte, preferências, backends, salvamento, notificações, instalador e atalhos |
| Contrato | `dbus-run-session -- xvfb-run -a /usr/bin/python3 tests/test-new-service.py` | Cliente contra um serviço D-Bus real com o XML do upstream |
| Pacote | `dbus-run-session -- xvfb-run -a /usr/bin/python3 tests/test-deb.py` | Versão, arquitetura, lintian, reprodutibilidade e execução do pacote extraído |

Os testes usam imagens sintéticas e um diretório de runtime temporário; não
capturam seu desktop. Isso valida a GUI e as simulações de serviço, mas **não**
comprova captura real em um compositor — para isso, siga
[docs/VALIDATION.md](docs/VALIDATION.md).

Padrões usados nos testes:

- `GSETTINGS_BACKEND=memory` isola as preferências;
- `CINNAMON_SCREENSHOT_RUNTIME_BASE` aponta o diretório de runtime para um
  temporário;
- `unittest.mock.patch` substitui chamadas D-Bus quando o teste não precisa do
  serviço real;
- o teste de contrato sobe um serviço de verdade a partir de
  `upstream/org.cinnamon.Screenshot.xml`, então divergência de assinatura no
  cliente faz o teste falhar.

## Verificações estáticas

Rodam no CI e devem passar antes do commit:

```bash
/usr/bin/python3 tools/lint.py
/usr/bin/python3 tools/check-translations.py --pot src/cannelia_capture/po/cannelia-capture.pot
/usr/bin/python3 tools/check-version.py
/usr/bin/python3 tools/check-docs.py
```

- `tools/lint.py` — pyflakes sobre `src/`, `tests/`, `tools/` e os scripts da
  raiz (ignora apenas o `_` do gettext, instalado em builtins);
- `tools/check-translations.py` — confere se toda string traduzível do código e
  do `.ui` existe em cada catálogo e gera o `.pot`; o CI falha se o `.pot`
  gerado diferir do versionado;
- `tools/check-version.py` — confere a versão em `branding.py`, `CHANGELOG.md`,
  `README.md`, `NOTICE.md` e `po/pt_BR.po`;
- `tools/check-docs.py` — confere links internos dos `.md` e se as opções
  documentadas em `docs/CLI.md` existem no parser.

## Validação de mudanças

- Execute os testes e `git diff --check`.
- Para UI, confira visualmente a tela inicial, prévia, zoom, preferências e Sobre.
- Para salvamento, mantenha o arquivo anterior intacto quando houver erro.
- Para concorrência, teste processos distintos e cancelamento do seletor.
- Verifique os textos em pt-BR e inglês; ao adicionar uma string, atualize
  `po/pt_BR.po` e regenere o `.pot`.
- Para comportamento em sessão real, siga `docs/VALIDATION.md`.

Para instalar sem alterar seus atalhos nem suas preferências, use um prefixo
isolado:

```bash
./install-screenshot.py --prefix /tmp/cannelia-test --no-shortcuts
/tmp/cannelia-test/bin/cinnamon-screenshot-local --check
./install-screenshot.py --prefix /tmp/cannelia-test --uninstall
```

Não inclua caches, preferências pessoais, capturas do desktop, PATs ou outros
segredos nos commits. Screenshots de documentação devem usar conteúdo sintético
ou material que possa ser redistribuído; `tools/render-doc-images.py` regera as
imagens de `docs/images/`.

Explique no pull request o problema concreto, a alteração, as verificações
realizadas e os limites relevantes. O aplicativo ainda precisa de testes
funcionais em Cinnamon recente e Wayland; não declare esse suporte como validado
apenas porque um teste de contrato ou uma simulação passou.

## Tarefas comuns

### Adicionar uma string traduzível

1. Use `_('Texto')` no código, ou `translatable="yes"` no `.ui`.
2. Adicione a entrada em `src/cannelia_capture/po/pt_BR.po`.
3. Regere o template: `tools/check-translations.py --pot ...`.
4. Rode `tools/lint.py` e `tools/check-translations.py`.

### Adicionar um idioma

Coloque `src/cannelia_capture/po/<idioma>.po` — o instalador por usuário e o
empacotador compilam todos os `*.po`, e a checagem de tradução passa a validar
o novo catálogo. Nenhuma alteração de código é necessária.

### Adicionar um backend

1. Herde de `backends.base.Backend` e implemente os métodos do contrato
   (`screenshot`, `screenshot_area`, `screenshot_window`,
   `screenshot_window_by_id`, `select_area`, `select_window`, `capture_file`,
   `handles_clipboard`, `supports_screen`).
2. Registre `last_error` e `last_cancelled` em cada chamada — o roteador usa
   esses campos para reportar a causa real.
3. Inclua o backend em `screenshot_backend.Backend._active()`.
4. Adicione um teste em `tests/test-screenshot-local.py`.

### Depurar

```bash
# diagnóstico completo, sem capturar
./run-screenshot.py --check

# tempo até salvar
./run-screenshot.py --file /tmp/captura.png --profile --no-notification

# tráfego D-Bus da sessão
dbus-monitor --session "destination='org.cinnamon.Screenshot'"

# preferências isoladas
GSETTINGS_BACKEND=memory ./run-screenshot.py --interactive
```

## Estrutura

| Caminho | Função |
| --- | --- |
| `src/cannelia_capture/` | Python, UI GTK, ícones, traduções e backends |
| `data/org.cinnamon.gschema.xml` | Somente as configurações do aplicativo |
| `run-screenshot.py` | Preparação/cache e execução local |
| `install-screenshot.py` | Instalação por usuário, atalhos, remoção |
| `packaging/` | Metadados Debian, ícone e página de manual |
| `tools/build-deb.py` | Construção reproduzível do pacote |
| `tools/lint.py` | Lint estático (pyflakes) do código rastreado |
| `tools/check-translations.py` | Deriva entre `_()`/`.ui` e os catálogos; gera o `.pot` |
| `tools/check-version.py` | Consistência da versão entre os arquivos |
| `tools/check-docs.py` | Links internos e opções documentadas |
| `tests/test-deb.py` | Integração e reprodutibilidade do pacote |
| `tests/test-screenshot-local.py` | Testes de regressão com imagens sintéticas |
| `tests/test-new-service.py` | Cliente contra um serviço D-Bus real com o contrato do upstream |
| `tools/benchmark-screenshot.py` | Medições usando o serviço real |
| `tools/render-doc-images.py` | Regera as imagens de `docs/images/` com conteúdo sintético |
| `docs/ARCHITECTURE.md` | Módulos, fluxos e contratos |
| `docs/CONFIGURATION.md` | Preferências, chaves e caminhos |
| `docs/CLI.md` | Referência da linha de comando |
| `docs/VALIDATION.md` | Checklist de validação funcional em sessão real |
| `docs/VALIDATION-RESULTS.md` | Resultados medidos e limites conhecidos |
| `upstream/org.cinnamon.Screenshot.xml` | Snapshot do contrato D-Bus de referência |
| `upstream/cinnamon-copyright` | Aviso de copyright do upstream, citado em NOTICE.md |

## Convenções

- Cabeçalho SPDX `GPL-2.0-or-later` nos arquivos novos, citando o upstream.
- Comentários apenas onde ajudam a entender uma decisão.
- Textos de interface em inglês no código, traduzidos por gettext.
- Mudanças de comportamento ganham entrada no `CHANGELOG.md`.

## Empacotamento e release

A versão do produto é definida em `src/cannelia_capture/branding.py`; o
empacotador e o diálogo Sobre usam esse valor. Ao preparar uma versão, atualize
também o changelog, o catálogo pt-BR e as referências de instalação.

```bash
/usr/bin/python3 tools/build-deb.py
/usr/bin/python3 tests/test-deb.py
```

O teste do pacote verifica versão, arquitetura, Lintian, builds reproduzíveis,
recursos compilados e execução extraída sem modificar `/usr`.

Para publicar:

1. Atualize a versão e rode `tools/check-version.py`.
2. Envie o commit e aguarde o CI.
3. Crie a tag `v<versão>` e envie a tag.
4. O workflow `.github/workflows/release.yml` repete lint, checagens, testes e
   build, confere que a tag corresponde à versão, gera `SHA256SUMS` e publica o
   `.deb` na release do GitHub.

Não sobrescreva os arquivos de uma release publicada com um build diferente;
correções posteriores devem receber uma nova versão.

O arquivo LICENSE permite ao GitHub identificar a licença; NOTICE.md registra
explicitamente a opção GPL v2 **ou posterior** e os direitos dos autores
originais.
