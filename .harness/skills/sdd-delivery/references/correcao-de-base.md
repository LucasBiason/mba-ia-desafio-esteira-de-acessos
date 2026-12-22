# Conferir a base da branch

Identifique a base prevista no fluxo do repositório e compare com a branch atual. Use `git merge-base`, o histórico e o diff para mostrar se a mudança contém commits fora da entrega.

Se a base estiver incorreta, preserve o trabalho e prepare uma correção reversível. Um novo checkout ou worktree da base correta pode receber os commits selecionados. Confronte o diff antes e depois e mantenha o estado anterior disponível até confirmar o resultado.

Rebase, reset, reaplicação com conflito ou qualquer ação que possa perder alterações respeita a autorização concreta do usuário. As autorizações já dadas continuam válidas para o mesmo recorte. Em conflito, localize as alterações de cada lado e resolva sem apagar o trabalho de outra pessoa.
