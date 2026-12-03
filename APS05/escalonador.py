import sys

# PASSO 1: LER O ARQUIVO DE ENTRADA

def ler_entrada(caminho):
    with open(caminho, encoding="utf-8-sig") as arquivo:
        linhas = [l.strip() for l in arquivo if l.strip()]
        
    n_proc, quantum, t_troca = [int(x) for x in linhas[0].split(",")]
    
    processos = []
    for linha in linhas[1:n_proc + 1]:
        id_, tch, prio, tcpu = [int(x) for x in linha.split(",")]
        processos.append({"id": id_, "tch": tch, "prio": prio, "tcpu": tcpu})
        
    return quantum, t_troca, processos




# PASSO 2: FUNÇÕES AUXILIARES DA SIMULAÇÃO
def mover_chegadas(t, pendentes, prontos):
    # Quem já chegou até o instante t sai de 'pendentes' e vai para 'prontos'.
    while pendentes and pendentes[0]["tch"] <= t:
        prontos.append(pendentes.pop(0))
        
def escolher(prontos, algoritmo):
    #dedice quem vai usar a cpu agora.
    if algoritmo == "RR":
        return prontos[0]
    return min(prontos, key=lambda p: (p["prio"], p["tch"], p["id"]))

def existe_melhor(proc, prontos):
    return any(p["prio"] < proc["prio"] for p in prontos)




#PASSO 3: a simulação (1 ms por vez)

def simular(processos, quantum, t_troca, algoritmo):
    procs = [dict(p, restante=p["tcpu"], inicio=None, fim=None) for p in processos]

    pendentes = sorted(procs, key=lambda p: (p["tch"], p["id"]))
    prontos = []
    linha = []
    trocas = 0
    carregado = None
    
    while pendentes or prontos:
        mover_chegadas(len(linha), pendentes, prontos)
        
        if not prontos:
            linha.append("Ociosa")
            carregado = None
            continue
        
        proc = escolher(prontos, algoritmo)
        prontos.remove(proc)
    
        if carregado is not None and carregado is not proc:
            trocas += 1
            for _ in range(t_troca):
                linha.append("Escalonador")
                mover_chegadas(len(linha), pendentes, prontos)
        carregado = proc
    
        if proc["inicio"] is None:
            proc["inicio"] = len(linha)
            
        fatia = 0
        while True:
            linha.append("P" + str(proc["id"]))
            proc["restante"] -= 1
            fatia += 1
            mover_chegadas(len(linha), pendentes, prontos)
            
            if proc["restante"] == 0:
                break
            if algoritmo == "RR" and fatia == quantum:
                break
            if algoritmo == "PRIO" and existe_melhor(proc, prontos):
                break
        
        if proc["restante"] == 0:
            proc["fim"] = len(linha)
        else:
            prontos.append(proc)
            
    return procs, linha, trocas


# PASSO 4: CALCULAR AS MÉTRICAS

def calcular_metricas(procs, linha, trocas, t_troca):
    n = len(procs)
    retornos = {p["id"]: p["fim"] - p["tch"] for p in procs}
    esperas = {p["id"]: p["fim"] - p["tch"] - p["tcpu"] for p in procs}
    primeiro = {p["id"]: p["inicio"] - p["tch"] for p in procs}
    total = len(linha)
    return {
        "retornos": retornos,
        "esperas": esperas,
        "primeiro": primeiro,
        "retorno_medio": sum(retornos.values()) / n,
        "espera_media": sum(esperas.values()) / n,
        "primeiro_medio": sum(primeiro.values()) / n,
        "trocas": trocas,
        "overhead": trocas * t_troca / total,
        "total": total,
    }
    
def comprimir(linha):
    trechos = []
    inicio = 0
    for i in range(1, len(linha) + 1):
        if i == len(linha) or linha[i] != linha[inicio]:
            trechos.append((inicio, i, linha[inicio]))
            inicio = i
    return trechos


def montar_relatorio(titulo, m, linha):
    txt = ["=" * 60, titulo, "=" * 60]
    txt.append("Tempo de retorno de cada processo:")
    for id_ in sorted(m["retornos"]):
        txt.append(f" P{id_}: retorno = {m['retornos'][id_]} ms | "
                   f"espera total = {m['esperas'][id_]} ms | "
                   f"espera ate o 1o acesso = {m['primeiro'][id_]} ms")
    txt.append(f"Tempo medio de retorno: {m['retorno_medio']:.2f} ms")
    txt.append(f"Tempo medio de espera pela CPU (total em fila) {m['espera_media']:.2f} ms")
    txt.append(f"Tempo medio ate o 1o acesso a CPU: {m['primeiro_medio']:.2f} ms")
    txt.append(f"Numero de chaveamentos: {m['trocas']}")
    txt.append(f"Overhead de chaveamento: {m['overhead']:.4f} ({m['overhead'] * 100:.2f}%)")
    txt.append(f"Tempo total para executar todos os processos: {m['total']} ms")
    txt.append(f"Linha do tempo da CPU:")
    for ini, fim, quem in comprimir(linha):
        txt.append(f" {ini:>4} - {fim:>4}: {quem}")
    return "\n".join(txt)
    
    
def main():
    entrada = sys.argv[1] if len(sys.argv) > 1 else "EntradaProcessos.txt"
    saida = sys.argv[2] if len(sys.argv) > 2 else "Saida.txt"
    
    quantum, t_troca, processos = ler_entrada(entrada)
    
    resultado = ""
    for algoritmo, titulo in [("RR", f"ROUND ROBIN (quantum = {quantum} ms)"),
                              ("PRIO", "PRIORIDADE PREEMPTIVA")]:
        procs, linha, trocas = simular(processos, quantum, t_troca, algoritmo)
        metricas = calcular_metricas(procs, linha, trocas, t_troca)
        resultado += montar_relatorio(titulo, metricas, linha) + "\n"
        
    with open(saida, "w", encoding="utf-8") as arquivo:
        arquivo.write(resultado)
    print(resultado)
    
if __name__ == "__main__":
    main()