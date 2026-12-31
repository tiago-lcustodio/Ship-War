# Ship War — Game Design Document
Status: versão 1.0.0 publicada com o escopo homologado da 0.15.0. As expansões abaixo permanecem propostas para versões futuras.
## Visão
Shoot 'em up vertical retrofuturista, com exploração, comércio e RPG leve. Nihl, um Grey preso na Terra, recupera três fragmentos do Navigation Core e decide partir (LEAVE) ou ficar (STAY). Python/Pygame, desktop offline, computadores modestos. Preservar sistemas existentes e evoluir incrementalmente.
## Campanha
Manter 10 missões principais: Terra, Alta Atmosfera, Lua (Core 1), Órbita Lunar, Marte, Cinturão de Asteroides (Core 2), Júpiter, Saturno, Sistema Exterior, Deep Space Station (Core 3). Quatro opcionais: Vênus, Urano, Netuno, Plutão. Preservar conexões atuais como base; adicionar poucos atalhos desbloqueáveis, sem permitir contornar fragmentos obrigatórios. Repetição opcional de missões. Final não exige concluir rotas secretas.
## Combate
Manter oito arquétipos atuais e ampliar para cerca de 16, com silhuetas legíveis e funções táticas (reparo, escudo, minas, carrier, sniper, jammer). Meta de oito chefes distintos, ajustável. Fases dirigidas por sequências de eventos, ondas e objetivos; variação procedural limitada. Obstáculos e perigos telegrafados; escolta, interceptação, recuperação, fuga e destruição de alvos. Duração variável, sem impor quatro minutos a toda missão. Reutilizar componentes e evitar geração injusta.
## Arte e interface
Renderização vetorial/procedural em Pygame; cache de superfícies, animações leves e parallax. Substituir PNGs gradualmente, incluindo fundos. Naves sem rosto do piloto; Classic Saucer, Interceptor e Heavy Saucer com identidades e vantagens distintas, todas viáveis até o fim. Equipamentos visíveis quando apropriado. Retrato separado de Nihl no HUD, diálogos e briefings; expressões contextuais e ferimentos visuais após impactos graves, sem sistema médico separado. Estética pulp dos anos 1950, painéis metálicos e instrumentos legíveis.
## RPG
XP por combate, missões, exploração e objetivos; meta de 20 níveis, cinco atributos (pilotagem, combate, engenharia, comércio, navegação), bônus moderados e limite de acúmulo. XP pertence ao piloto, não à nave. Evitar grind obrigatório. Equipamentos com trade-offs e orçamento energético simples; preservar catálogo existente e introduzir slots adicionais apenas quando úteis. Créditos financiam equipamentos, não XP.
## Comércio e facções
Preservar oito postos: Tranquility Exchange, Ceres Scrap Market, Ringward Bazaar, Outer Reach Depot, Venus Cloud Exchange, Uranus Blue Market, Neptune Deep Bazaar, Pluto Last Outpost. Serviços compartilhados de compra/venda, oficina, estaleiro, informações e contratos; nem todos em todos os postos. Mercadores Grey, Reptilian e Mantid com nomes, retratos, humor e relacionamento simples. Preservar equipamentos exclusivos das quatro rotas secretas. Sete facções propostas: Human Military, Human Space Command, Grey Collective, Reptilian Syndicate, Mantid Guild, Free Pirates, Independent Traders. Reputação limitada (-100 a 100), efeitos pontuais em preços, encontros, diálogos e contratos. Sem economia ou política simulada em tempo real.
## Exploração e narrativa
Encontros de viagem curtos, com escolhas e consequências predefinidas; contratos opcionais reutilizando missões e objetivos. Diário de bordo simples. Dois finais principais com variações breves de epílogo baseadas nas decisões. Sem IA generativa em runtime. Não bloquear a campanha por reputação ou eventos aleatórios.
## Persistência
Salvar localmente em JSON versionado, com validação e recuperação de dados; preservar passwords legados como recuperação do progresso essencial, documentando limitações. Testar compatibilidade e evitar perda de progresso.
## Roadmap
- A.01: auditoria estática (realizada; execução ainda pendente).
- A.02: consolidar GDD (este documento).
- A.03: arquitetura, dependências, testes básicos, versionamento e baseline executável.
- B: renderização, naves, inimigos, projéteis, efeitos, cenários, retratos e HUD (implementação visual concluída em 0.15.0; homologação integral pendente).
- C: combate, equipamentos, XP, economia, reputação, persistência, mapa e encontros.
- D: concluir e homologar individualmente as dez fases principais.
- E: concluir e homologar as quatro fases secretas.
- F: narrativa, finais, áudio, balanceamento, desempenho, testes de campanha e release 1.0.
## Critérios de entrega
Cada incremento deve ser pequeno, testável e homologado em dev antes de main. Manter comportamento existente durante refatorações. Uma futura expansão completa prevê campanha do início ao fim, ambos os finais, quatro fases opcionais, equipamentos funcionais, progressão persistente, controles responsivos e desempenho aceitável medido em hardware de referência. Metas numéricas são ajustáveis mediante homologação. Não adicionar sistemas grandes sem benefício claro ao jogo.
