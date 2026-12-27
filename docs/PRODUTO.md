# Produto — pix-fraude-dados — Fraudes no Pix: quanto some, quanto volta

Checks de UI (axe/visual/performance) da elevação onda 2; o produto é Python.

## Persona
Quem sente a dor que este projeto resolve, no contexto de uso real
descrito no README. Sem persona inventada além do uso documentado.

## Métrica de sucesso
A tarefa principal conclui sem erro e sem vazamento: suíte verde,
console limpo, demonstração abrindo e fluxo principal executável de
ponta a ponta por um usuário novo seguindo o "Como usar".

## Critérios de aceite
- Fluxo principal funciona como documentado, com estados de erro claros.
- Nenhum dado sai do dispositivo/serviço sem necessidade declarada
  (ver PRIVACY.md quando aplicável).
- Acessível por teclado, com foco visível e movimento reduzido.
- Regressão coberta por teste automatizado no CI.

## ESP-01 Produto: práticas vigentes (passada de 27/12/2026)

Registro de produto sem número inventado: hipótese aparece como hipótese, sem amostra, usuário ou métrica afirmada. Medição é local quando existir, sem telemetria de terceiros.

### Feature toggles com ciclo de vida

Fonte: Hodgson e Fowler, Feature Toggles. Todo toggle admitido tem tipo, dono, prazo ou condição de remoção e teste nos dois estados; experimento só liga com hipótese e métrica de guarda registradas antes.

N/A nomeado: feature toggles de experimento ou lançamento não se aplicam porque a superfície é pipeline de dados e relatório estático reproduzível, sem servidor, sem conta e sem variação por usuário. Variação legítima aqui é a janela de análise declarada no relatório, escolhida à vista de quem lê, nunca experimento escondido sobre número de fraude. Se um dia houver servidor ou experimento, o toggle nasce com tipo, dono, remoção e teste nos dois estados, e nunca sobre a validação de linha do dado aberto.

### Árvore de oportunidade e solução (OST)

North Star (definição registrada, sem telemetria afirmada): perguntas sobre fraude no Pix respondidas com número reproduzível do dado aberto do Banco Central, quanto foi confirmado, quanto voltou e por que o restante não voltou, mês a mês. Definição registrada sem telemetria coletada hoje; medição local quando existir, como hipótese de instrumentação futura, sem inventar dado.

Oportunidades a partir da dor real:
- número de fraude circula em manchete sem análise pública reproduzível
- quem quer conferir precisa acreditar na manchete ou baixar o dado bruto sozinho
- devolução baixa é citada sem o motivo de saldo insuficiente ao lado
- série revisada pelo Banco Central muda o número e ninguém sabe qual janela vale

Soluções comparadas:

| Solução | Decisão | Motivo |
|---|---|---|
| pipeline medallion com DuckDB e Polars, relatório e notebook reexecutável | adotada | qualquer pessoa chega aos mesmos números pelo mesmo caminho |
| infográfico com o número final sem dado nem método | descartada | número sem reprodução é manchete de novo |
| estimar fraude não confirmada para completar o quadro | descartada | confirmado e estimado são grandezas diferentes |
| painel ao vivo consultando a API a cada visita | descartada | relatório versionado declara a janela e reproduz igual |

Hipótese e teste de suposição com limiar antes de construir: notebook reexecutável faz quem duvida do número conferir em vez de discutir a manchete. Teste: reexecutar a janela declarada e comparar os totais do relatório; limiar hipotético de fechar a comparação sem passo escondido. Sem amostra coletada.

### Kano (hipótese, sem amostra)

Classificação hipotética nas classes obrigatória, desempenho, atrativa, indiferente e reversa, sem questionário aplicado e sem coeficiente inventado. Regra de decisão: obrigatória incompleta reprova lançamento; indiferente e reversa só permanecem ou são recusadas com a justificativa registrada.

| Funcionalidade | Classe Kano | Justificativa |
|---|---|---|
| cada linha do dado aberto validada antes de entrar na conta | obrigatória | linha ruim silenciosa muda o total publicado |
| janela, fonte e data declaradas junto de cada número | obrigatória | número sem janela não pode ser conferido |
| mês a mês de confirmado, devolvido e percentual de devolução | desempenho | quanto mais visível a tendência, menos manchete solta |
| motivo de não devolução ao lado do percentual que voltou | desempenho | explica o limite da devolução sem culpar a vítima |
| verificação independente contra janela publicada por terceiro | atrativa | diferença pequena declarada sem a pessoa pedir |
| relatório sem JavaScript que abre offline | atrativa | prova aberta para quem não roda código |
| tema visual do relatório | indiferente | não muda número nem método; justificativa registrada |
| exportar gráfico em imagem | indiferente | relatório e notebook resolvem; mantida só se custo baixo |
| afirmar fraude total incluindo a não confirmada | reversa | confirmado não é total; recusada |
| prometer devolução futura a partir da tendência | reversa | tendência passada não garante caso individual; recusada |

### CD3: custo de atraso dividido pela duração

Custo de atraso por semana em ordem de grandeza declarada como estimativa de produto deste repo, unidade relativa própria, sem dado financeiro medido e sem padrão numérico reaproveitado de outro repo. Duração até resultado utilizável em semanas, também estimada. Fila ordenada da maior para a menor razão; dependência obrigatória e item de data fixa não são substituídos pela razão.

| Item candidato | Custo de atraso por semana (estimativa) | Duração até utilizável (semanas, estimativa) | CD3 |
|---|---:|---:|---:|
| atualização mensal da série com conferência de revisão guiada | 11 | 1 | 11,00 |
| comparação entre janela nova e janela já publicada | 6 | 1 | 6,00 |
| leitura por motivo de não devolução ao longo dos anos | 8,5 | 1,5 | 5,67 |
| resumo em linguagem simples para vítima e família | 5 | 1,5 | 3,33 |
| dicionário de campos do dado aberto com exemplo por campo | 3 | 1 | 3,00 |

### Pré-mortem

Premissa: daqui a um ano o produto fracassou de forma espetacular e pública. Causas plausíveis específicas, cada uma convertida em mitigação, sinal de alerta precoce ou decisão registrada, com dono:

- Causa: Banco Central revisa a série e o relatório envelhece em silêncio. Resposta: sinal precoce: janela e data de coleta declaradas; decisão: atualização entra antes de qualquer feature; dono: mantenedor.
- Causa: leitor toma percentual devolvido como chance do próprio caso. Resposta: mitigação: limite honesto declarado junto do percentual; dono: mantenedor.
- Causa: linha duplicada ou revisada entra duas vezes na conta. Resposta: sinal precoce: validação por linha com caso plantado; decisão: formato novo entra com teste; dono: mantenedor.
- Causa: dinheiro em ponto flutuante desloca centavo do total bilionário. Resposta: mitigação: valores tratados sem perda declarada no método; dono: mantenedor.
- Causa: notebook quebra em ambiente novo e a reprodução morre. Resposta: decisão: reprodução do zero entra na conferência de cada atualização; dono: mantenedor.

### Mapeamento de suposições

Cada crença classificada em desejabilidade, viabilidade ou factibilidade e posicionada por importância e evidência observável. O quadrante importante e sem evidência é testado primeiro pelo teste mais barato nomeado; opinião sem observação conta como ausência de evidência.

| Suposição | Tipo | Importância | Evidência | Teste mais barato do quadrante importante sem evidência | Decisão registrada |
|---|---|---|---|---|---|
| quem lê quer quanto some, quanto volta e por que não volta, juntos | desejabilidade | alta | baixa | ler o relatório e nomear os três números sem voltar à manchete | perseverar se a resposta fechar; pivotar a abertura se não fechar |
| dado aberto do Banco Central sustenta a conta inteira sem dado solto | viabilidade | alta | média | reproduzir do zero e conferir os totais | fechar a lacuna onde a reprodução pedir dado externo |
| atualização mensal cabe em passada curta e repetível | factibilidade | média | média | executar a atualização guiada e registrar o atrito | pivotar o guia se a atualização travar |
| motivo de não devolução muda a conversa sobre o MED | desejabilidade | alta | baixa | ler o motivo e repetir com as próprias palavras | reescrever o trecho que travar |
| duas engines no pipeline pegam divergência real | viabilidade | média | média | rodar DuckDB e Polars e comparar os totais | encerrar a duplicidade se ela não pegar divergência alguma |
| relatório estático basta para quem não programa | factibilidade | baixa | média | abrir o relatório offline e seguir os números | perseverar se a leitura fechar sem código |

### Mapa de impacto

Objetivo mensurável no centro, atores que podem ajudar ou bloquear, impacto como mudança de comportamento observável, entregável ligado a impacto nomeado e suposição testável, sem entrega órfã. Fonte: Gojko Adzic, Impact Mapping. Replanejamento registrado quando o impacto for atingido ou a entrega não mover o comportamento.

Objetivo: perguntas sobre fraude no Pix respondidas com número reproduzível do dado aberto do Banco Central, quanto foi confirmado, quanto voltou e por que o restante não voltou, mês a mês.

| Ator | Impacto (comportamento observável) | Entregável | Suposição testável |
|---|---|---|---|
| vítima e família | entendem por que a devolução é baixa sem promessa falsa | resumo em linguagem simples com motivo nomeado | o motivo é repetido sem jargão |
| jornalista e pesquisador | citam número com janela, fonte e método declarados | relatório com janela ao lado do número | a citação carrega a janela junto |
| quem estuda dados abertos | reexecuta o notebook e chega aos mesmos totais | notebook reexecutável do pipeline | os totais reproduzidos igualam os publicados |
| mantenedor | atualiza a série só com coleta datada e validação verde | atualização mensal guiada | dado ruim reprova antes de publicar |

### Teste de porta falsa

Fonte: Testing Business Ideas, seção Fake Door. Protocolo registrado antes de qualquer exposição, sem resultado inventado: a porta ainda não foi exposta, nenhum clique, pedido ou amostra é afirmado aqui.

- Funcionalidade candidata: recorte por estado ou por tipo de golpe, ainda não construído.
- Ponto de entrada e aviso honesto: ponto de entrada honesto no relatório dizendo que o recorte está em estudo, com pedido de aviso opcional e sem afirmar que o dado aberto sustenta o recorte. O clique leva a aviso de que ainda não existe, sem cobrar por algo inexistente.
- Hipótese registrada antes: hipótese: quem lê quer saber onde a fraude se concentra, não só o total nacional.
- Limiar de decisão definido antes da exposição: limiar definido antes da exposição: construir só se pelo menos 1 em cada 6 leituras expostas pedir aviso na janela registrada, hipótese declarada sem tráfego medido hoje.
- Registro do resultado: campo a preencher ao fim da janela com expostos, cliques e pedidos de aviso contados localmente, decisão de construir ou não construir e data da decisão; enquanto a janela não rodar, o resultado é declarado como não executado.
- Retirada do artefato: a porta é retirada ao fim da janela registrada, qualquer que seja o resultado, e só volta como funcionalidade construída se o limiar prévio for atingido; dono da retirada: mantenedor.
