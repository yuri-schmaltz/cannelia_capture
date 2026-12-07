# Histórico de versões

## Não lançado

- Removidos os setters de preferências sem uso (`set_delay`,
  `set_include_pointer`, `set_default_file_type`): as Preferências gravam
  diretamente pelo GSettings.
- Documentação ampliada: novos `docs/ARCHITECTURE.md`, `docs/CONFIGURATION.md`
  e `docs/CLI.md`, README com índice e seções de funcionamento, privacidade e
  documentação, guia de solução de problemas e CONTRIBUTING expandidos, e página
  de manual atualizada.
- Nova verificação `tools/check-docs.py` (links internos, opções documentadas e
  tabela de estrutura), integrada ao CI.

## 1.1.0 — 2026-12-06

- A pasta padrão de capturas passou a ser uma subpasta criada dentro de
  **Imagens**, com o nome no idioma da sessão (**Capturas** em português
  brasileiro, `Screenshots` em inglês, e equivalentes para outros idiomas).
  A pasta é criada automaticamente e instalações que apontavam para a própria
  pasta Imagens são migradas; quem escolheu outra pasta mantém a escolha.
- Ícone do aplicativo refeito: "C" da marca com ponto de lente, em dois tons
  (canela `#dc682e` sobre grafite `#1c1c20`), com traços normalizados para
  manter leitura de 128 px até 16 px.
- O ícone próprio passou a ser usado na janela, no diálogo Sobre, nas
  notificações e na entrada de menu da instalação por usuário, que agora o
  copia para o tema de ícones local; `applets-screenshooter` continua como
  reserva quando o ícone próprio não está disponível.
- O instalador por usuário passa a **substituir** combinações conflitantes de
  outros atalhos do sistema em vez de recusar a instalação: o atalho alheio
  continua existindo, perde apenas a combinação ocupada pelo app, e o valor
  anterior é restaurado na remoção. `--no-shortcuts` continua disponível.

## 1.0.0 — 2026-12-06

Primeira release publicada. O código estava pronto desde 2026-10-28; o pacote
`.deb` foi publicado pela primeira vez nesta data.

- Primeira release pública com pacote Debian independente (`Architecture: all`).
- Comando `cannelia-capture`, entrada no menu e ícone próprio do pacote.
- Tradução pt-BR e schema compilados durante o empacotamento.
- Preferências compartilhadas com a instalação por usuário existente.
- `--version`, instruções de instalação/remoção e build reproduzível do `.deb`.
- Dependências declaradas para instalação pelo APT; licença e créditos incluídos.
- Código concentrado em `src/cannelia_capture/`, sem a hierarquia do desktop Cinnamon.
- Removidos licença duplicada, guia redundante, ícone sem uso e utilitário de
  criação inicial do repositório; mantidos licença integral e avisos de origem.
- Instruções de desenvolvimento e empacotamento consolidadas em CONTRIBUTING.md.
- Capturas salvas passam a usar as permissões do umask do usuário em vez de 0600.
- Erros, cancelamento e propriedade da área de transferência são lidos do
  backend que executou a captura, mesmo se o serviço trocar de dono no meio dela.
- O fallback X11 e o backend legado informam o motivo real quando um modo não
  é suportado, em vez de uma falha genérica de captura.
- O diretório de runtime valida dono, permissões e symlink antes de ser usado.
- `--check` passou a informar tipo de sessão, display, monitores, capacidades
  por modo, validade da pasta de destino e avisos.
- `src/cannelia_capture` é um pacote Python com imports relativos; os caminhos
  instalados, o schema e os nomes internos permanecem os mesmos.
- Adicionados lint estático (`tools/lint.py`), checagem de deriva de tradução
  (`tools/check-translations.py` com `po/cannelia-capture.pot`) e checagem de
  consistência de versão (`tools/check-version.py`) ao CI.
- Adicionado workflow de release por tag, com build reproduzível, `SHA256SUMS`
  e publicação na release do GitHub.
- Catálogo pt-BR sem entradas obsoletas e checklist de validação funcional em
  `docs/VALIDATION.md`.
- Validação funcional em Wayland (weston 13 aninhado) registrada em
  `docs/VALIDATION-RESULTS.md`: o app abre e renderiza, mas não captura e falha
  com mensagem explícita.
- `--check` não anuncia mais captura de tela quando não há display X11; a
  capacidade vem do backend ativo e `warnings` explica a indisponibilidade.
- Contrato `org.cinnamon.Screenshot` conferido contra o Cinnamon 6.8.4 e
  validado por `tests/test-new-service.py`, que exercita o cliente contra um
  serviço D-Bus real com a interface do upstream (11 testes).
## 0.1.0 — 2026-10-28

Primeira versão independente do **Cannelia Capture**, derivada do
`cinnamon-screenshot` do Linux Mint.

- GUI compacta, botões de modo destacados, ação principal em largura total
  e cantos inferiores arredondados pelo tema.
- Temporizador, ponteiro e sombra nas Preferências; remoção de Opções,
  Fechar, texto introdutório e espaços vazios desnecessários.
- Tradução pt-BR, identidade Cannelia Capture e diálogo Sobre com licença.
- Pasta Imagens e salvamento/cópia automáticos ativos por padrão.
- Atalhos Super + Shift + A/S/D para tela, região e janela.
- Compatibilidade com a interface de captura do Cinnamon 6.6.
- Correção de recortes fora da imagem, oito alças, movimentação, dimensões,
  zoom até 400%, rolagem e desfazer sem cópias desnecessárias dos pixels.
- Compilação de configurações sob demanda, PNG direto, gravação atômica,
  nomes únicos, bloqueio de concorrência e notificações substituíveis.
- Mensagens de falha, cancelamento sem erro e diagnóstico `--check`.
- Instalador por usuário, entrada no menu, backup/restauração de atalhos,
  atualização e remoção preservando preferências.
- Testes de regressão, benchmark reproduzível e documentação de proveniência.

Os detalhes, limites e evidências estão em [docs/CHANGES.md](docs/CHANGES.md).
