# Privacidade — pix-fraude-dados — Fraudes no Pix: quanto some, quanto volta

- **Telemetria de terceiros: nenhuma.** Sem analytics, pixel ou fonte
  externa rastreável na demonstração.
- **Dado local fica local.** O que a interface guarda no navegador
  (localStorage/IndexedDB, quando usa) serve só ao funcionamento no
  próprio dispositivo, com expiração e caminho de apagar/exportar na
  própria interface quando há dado do usuário.
- **Minimização:** só o campo necessário à tarefa; nada de CPF, senha
  ou dado sensível em log, URL ou armazenamento em claro.
- **Base legal e finalidade:** execução da tarefa pedida pelo usuário;
  nenhum compartilhamento com terceiros além do serviço que o próprio
  usuário configurar explicitamente.
- **Direitos:** apagar os dados locais do navegador encerra o
  tratamento local; dúvidas pelo canal do SECURITY.md.

## Registro de tratamento (LGPD, ESP-13)
- Finalidade: executar a tarefa pedida pelo usuário neste produto.
- Base legal: execução de contrato/legítimo interesse conforme o uso;
  dado sensível só com base legal específica declarada na interface.
- Retenção: dado local expira/apaga pelo próprio usuário; sem cópia
  em servidor além do que o serviço configurado por ele exigir.
- Direitos: acesso, correção, exportação e eliminação pelo canal do
  SECURITY.md; encarregado/DPO responde por esse canal.
- IA Aplicada: quando houver modelo/IA, a interface declara uso,
  limites e revisão humana para decisão sobre pessoa.

## Sigilo após o término do tratamento (LGPD, artigo 47), 2026-12-30

Neste projeto a prática é N/A por superfície inexistente, e a fronteira
é esta: nenhum dado pessoal: a fonte do Banco Central é agregada por mês, sem pessoa, chave ou conta identificável. Sem dado pessoal não há controlador, operador ou
pessoa interveniente com acesso para encerrar, nem cópia para recolher.
Se uma fonte futura trouxer dado pessoal, o tratamento só entra com
obrigação de sigilo registrada para quem acessa, encerramento de acesso
ao sair da função ou do contrato, recolhimento ou apagamento de cópias
com registro e conservação posterior somente para a finalidade
autorizada, sob as mesmas medidas de segurança.
