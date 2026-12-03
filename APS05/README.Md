# APS 05: Simulador de Escalonamento
 
Simula escalonamento preemptivo em Python com **Round Robin** e **Prioridade** (menor número = maior prioridade). Calcula tempo de retorno, espera, trocas de contexto, overhead, tempo total e linha do tempo da CPU.
 
## Como rodar
 
Requer Python 3.6+ (sem bibliotecas externas).
 
```bash
python3 escalonador.py EntradaProcessos1.txt Saida1.txt
```
 
O primeiro argumento é a entrada e o segundo é a saída gerada (o resultado também aparece na tela). Sem argumentos, o programa lê `EntradaProcessos.txt` e escreve `Saida.txt`.
 
## Formato da entrada
 
```
5,20,1          <- nProc,quantum,tTroca
1,0,1,50        <- ID,Tch,Prio,Tcpu (uma linha por processo)
2,1,0,15
...
```
 
Linhas de legenda depois dos processos são ignoradas.
 
## Arquivos
 
- `escalonador.py`: programa
- `EntradaProcessos1.txt`: exemplo do enunciado
- `EntradaProcessos2.txt`: casos especiais (CPU ociosa, prioridades iguais)
 
## Premissas
 
- Simulação de 1 em 1 ms.
- Só há troca de contexto ao passar para um processo diferente (o primeiro, ou o primeiro após ociosidade, entra sem troca).
- Na Prioridade, só prioridade estritamente melhor interrompe. Empate: quem chegou antes, depois o menor ID.
 
