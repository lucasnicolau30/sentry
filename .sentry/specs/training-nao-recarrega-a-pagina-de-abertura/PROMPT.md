# Training nao recarrega a pagina de abertura

Os dois primeiros segundos do video de treinamento mostram a tela de login, cortam e voltam para ela. Causa: o gravar abre a base antes dos passos e o primeiro passo do roteiro (ir /) abre a mesma pagina de novo, recarregando a animacao de entrada; alem disso a faixa de legenda fica vazia ate o inicio do passo 1. Decisao do Lucas: o ir inicial nao e necessario.
