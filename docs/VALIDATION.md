# Checklist de validação funcional

Os testes automatizados cobrem contrato D-Bus, interface e empacotamento com
imagens sintéticas; eles **não** comprovam captura real em um compositor.
Use este checklist em uma sessão real antes de publicar uma versão ou de
declarar suporte a uma combinação de ambiente.

Os resultados já medidos estão em [VALIDATION-RESULTS.md](VALIDATION-RESULTS.md):
Wayland foi validado como **sem captura** (o app abre e falha de forma
controlada) e o contrato do Cinnamon recente foi conferido contra o 6.8.4 e
testado contra um serviço D-Bus real. O que falta é uma sessão real com
Cinnamon ≥ 6.8.

## Preparação

```bash
cannelia-capture --version
cannelia-capture --check
```

Anote da saída de `--check`: `backend`, `session_type`, `display`, `desktop`,
`monitors`, `capabilities` e `warnings`. Qualquer modo listado como `false`
em `capabilities` deve ser considerado indisponível naquela sessão.

## Ambientes a validar

| Ambiente | Backend esperado em `--check` | Situação |
| --- | --- | --- |
| Linux Mint 22.3, Cinnamon 6.6, X11 | `LegacyBackend` | Validado |
| Cinnamon ≥ 6.8, X11 | `CinnamonBackend` | Contrato conferido e testado; sessão real pendente |
| Qualquer sessão Wayland | `X11Backend` | Validado como sem captura |

## Itens por sessão

Marque cada item como aprovado, reprovado ou não aplicável. Em caso de
reprovação, registre o modo, o texto exato do erro e a saída de `--check`.

### Captura

- [ ] Tela inteira (`cannelia-capture`) salva em Imagens com nome único.
- [ ] Monitor específico (`--monitor 0` e `--monitor 1` com dois monitores).
- [ ] Janela ativa (`--window`) captura a janela em foco após a GUI sumir.
- [ ] Janela por clique (`--select-window`), somente com `CinnamonBackend`.
- [ ] Região (`--area`): arrastar, ajustar alças, mover, Esc cancela.
- [ ] Ponteiro do mouse incluído quando a preferência está ativa.
- [ ] Sombra da janela respeita a preferência (somente `CinnamonBackend`).
- [ ] Flash aparece quando **Usar flash** está ativo.
- [ ] Temporizador de 1, 5 e 30 segundos.
- [ ] Índice de monitor inválido recai na tela inteira.

### Salvamento e área de transferência

- [ ] Salvamento automático ativo: arquivo criado sem abrir o editor.
- [ ] Salvamento automático desativado: editor abre com a prévia.
- [ ] Cópia ao salvar funciona; colar em um editor de imagens confirma.
- [ ] `--file` grava exatamente no caminho pedido e não sobrescreve arquivo existente.
- [ ] `--clipboard` copia sem gravar arquivo; `--clipboard --file` faz ambos.
- [ ] Permissões do arquivo seguem o umask do usuário (ex.: `-rw-r--r--` com umask 022).
- [ ] Pasta de destino inválida gera erro, sem salvar em outro lugar.
- [ ] Formatos PNG, JPEG, BMP e TIFF abrem corretamente.

### Editor

- [ ] Recortar com as oito alças e mover a seleção; dimensões em pixels corretas.
- [ ] Zoom Ajustar/50%/100%/150%/200%/400% não altera as coordenadas do recorte.
- [ ] Desfazer (botão e Ctrl+Z) restaura a imagem anterior.
- [ ] Salvar mantém a prévia e oferece **Abrir pasta**.
- [ ] Esc fecha o editor.

### Integração

- [ ] Notificação aparece com **Abrir pasta** e não acumula popups.
- [ ] Ações de notificações antigas são ignoradas.
- [ ] Atalhos Super+Shift+A/S/D funcionam com a interface fechada.
- [ ] Segunda captura simultânea é recusada com mensagem.
- [ ] Preferências alteradas valem para a próxima captura por atalho.
- [ ] Remoção (`apt remove` ou `--uninstall`) preserva preferências e capturas.

## Registro

Guarde para cada ambiente: versão do Cannelia Capture, distribuição, versão do
Cinnamon, `session_type`, saída completa de `--check` e a lista de itens
reprovados. Não anexe capturas privadas, preferências completas nem credenciais.
