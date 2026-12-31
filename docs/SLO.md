# SLO e recuperação — pix-fraude-dados — Fraudes no Pix: quanto some, quanto volta

- **Objetivo:** demonstração/serviço disponível e íntegro; orçamento
  de erro mensal de 1% das verificações de uptime (quando há uptime).
- **Detecção:** workflow de uptime/console do CI; falha abre alerta e
  só fecha com recuperação verificada, nunca por silêncio.
- **Recuperação:** rollback pela release anterior (docs/ROLLBACK.md);
  dado local do usuário não é tocado pela recuperação.
- **Revisão:** SLO e orçamento revistos a cada rotação de especialistas.

## Alerta de queima multijanela, decisão de 2026-12-30

Prática N/A neste repositório por superfície inexistente, com decisão e
números em vez de alerta fingido. O pipeline roda em lote quando o dado mensal do Banco Central sai e publica relatório estático: são 0 processos residentes e nenhuma sonda contínua cuja falha queime orçamento. Frescor mensal e reprodutibilidade são os objetivos medidos. Se um dia houver API pública servindo as métricas, o gatilho para alerta multijanela é a primeira rota servida, com orçamento declarado antes dela. Quando o gatilho
acontecer, o desenho é o do Google SRE Workbook, capítulo 5: queima
acima do limiar na janela longa e na curta ao mesmo tempo, janela curta
perto de um doze avos da longa, chamado imediato só para queima rápida
e tarefa para queima lenta, com precisão, cobertura e tempos de
detecção e rearme medidos.

## Quando chamar uma pessoa (ESP-20, 2026-12-31)

Aqui, chamar uma pessoa exige número errado no ar com potencial de
virar manchete ou decisão: total de fraude, taxa de devolução ou série
histórica divergindo da fonte do BCB depois de uma atualização. Nesse
caso a ação é clara, retirar ou corrigir a publicação e registrar a
divergência. Coleta que falhou uma vez e será refeita na próxima
rodada, notebook lento e gráfico com legenda apertada não chamam
ninguém de madrugada, porque o relatório de ontem continua verdadeiro
enquanto o de hoje não sai.
