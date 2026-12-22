# Autorizações e staging da entrega

Confira as autorizações já fornecidas para a entrega e o escopo concreto de commit, push, PR e release. Prepare o pacote verificável e peça decisão apenas para a ação material que ainda não esteja autorizada.

Use a estratégia de branch e os controles remotos do projeto. Quando a entrega exige PR, confira a base e a branch de trabalho antes de publicar. A correção de base preserva alterações locais e respeita a autorização para qualquer operação destrutiva.

Selecione os arquivos da funcionalidade e confronte o diff staged com o recorte aprovado. Exclua credenciais, tokens locais, caminhos pessoais indevidos, temporários, build e arquivos que o usuário marcou para uso local. Documentos de produto e planos de implementação aprovados pertencem à entrega quando foram alterados pela feature.

Antes do staging, confira a procedência e necessidade de cada documento. Não criar nem versionar relatórios de trabalho, entrega, validação, telas, QA, roteiros humanos ou evidências no consumidor, mesmo ignorados. `docs/` admite apenas PRD, spec, design e enunciado original; preserve README/changelog de distribuição. Manifesto/parecer de avaliação e corpo de PR de trabalho ficam no diretório externo autorizado da sessão. Consuma esses resultados explicitamente e publique/resuma as observações sanitizadas no corpo obrigatório do PR.

Use a autoria única do usuário e o formato de commit configurados no repositório, sem qualquer trailer de coautor nem atribuição de IA. Verifique hooks e falhas antes de retomar. Um comando interrompido exige conferir o estado local e remoto para evitar repetir um efeito já publicado.

Antes de declarar conclusão, confira o hash, o push, o PR e a versão que realmente existem. O aceite do produto, a integração e a publicação têm evidências próprias.

## Rede da publicação

A preparação local do pacote não usa rede. A publicação GitHub admite no máximo os destinos literais `github.com` e `api.github.com`, negando os demais. Antes de push, PR ou release, confirme o remoto exato, o repositório e a ação autorizada. Estar na allowlist não autoriza publicar em outro repositório desses hosts.

O bloco YAML documenta esses requisitos; não implementa uma ACL, não altera o cliente e não abre uma exceção no sandbox. Confira a permissão real de rede oferecida pelo cliente para a operação e o destino confirmados. Reaproveite as autorizações existentes para o mesmo recorte, sem repetir decisões já dadas.

Host de GitHub Enterprise, outro provedor ou endpoint fora da allowlist exige configuração que esta skill não faz automaticamente. Mantenha o pacote preparado offline e registre a configuração pendente; não amplie hosts, não crie configuração ou credencial e não execute a publicação nesse estado.

Se o cliente bloquear a conexão a um dos destinos permitidos, registre a operação impedida e a condição de retomada. Continue a preparação local autorizada e só retome a publicação quando a permissão real estiver disponível, sem declarar efeitos ainda não confirmados.
