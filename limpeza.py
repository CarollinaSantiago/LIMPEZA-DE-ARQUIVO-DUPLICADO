import os
import hashlib
import time
from send2trash import send2trash
import keyboard  # pip install keyboard

# Pastas que serão varridas
pastas_usuario = [
    r"D:\Arquivos\JOBS"
]

# Extensões de arquivos considerados "lixo"
extensoes_lixo = ['.tmp', '.log', '.bak', '.old']

# Dicionário para detectar duplicados
hashes = {}
duplicados = []

# Variáveis de controle
arquivos_processados = 0
duplicados_removidos = 0
lixo_removido = 0
pastas_vazias_removidas = 0
pause = False
ultimo_feedback = time.time()
tempo_inicio_total = time.time()

# Função para calcular hash MD5 de arquivos
def hash_arquivo(caminho, bloco=65536):
    h = hashlib.md5()
    try:
        with open(caminho, 'rb') as f:
            for parte in iter(lambda: f.read(bloco), b''):
                h.update(parte)
    except Exception:
        return None
    return h.hexdigest()

print("🔄 Iniciando limpeza segura nas pastas...")

# Listener para pausar e retomar
def toggle_pause(event):
    global pause
    if event.name == 'esc':
        pause = True
        print("\n⏸️ Pausado. Pressione '/' para continuar.")
    elif event.name == '/':
        pause = False
        print("\n▶️ Continuando o processo...")

keyboard.on_press(toggle_pause)

# Função de limpeza
for pasta_usuario in pastas_usuario:
    if not os.path.exists(pasta_usuario):
        print(f"⚠️ Pasta não encontrada: {pasta_usuario}")
        continue

    for raiz, pastas, arquivos in os.walk(pasta_usuario, topdown=False):
        # Espera se estiver pausado
        while pause:
            time.sleep(0.5)

        # Processa arquivos
        for arquivo in arquivos:
            caminho_arquivo = os.path.join(raiz, arquivo)
            arquivos_processados += 1

            # Arquivos de lixo
            _, ext = os.path.splitext(arquivo)
            if ext.lower() in extensoes_lixo:
                try:
                    send2trash(caminho_arquivo)
                    lixo_removido += 1
                except Exception:
                    pass

            # Arquivos duplicados
            h = hash_arquivo(caminho_arquivo)
            if h:
                if h in hashes:
                    try:
                        send2trash(caminho_arquivo)
                        duplicados_removidos += 1
                        duplicados.append(caminho_arquivo)
                    except Exception:
                        pass
                else:
                    hashes[h] = caminho_arquivo

            # Relatório a cada 1 minuto
            if time.time() - ultimo_feedback >= 60:
                tempo_decorrido = time.time() - tempo_inicio_total
                print(f"\n⏱️ Progresso: {arquivos_processados} arquivos processados")
                print(f"Duplicados movidos: {duplicados_removidos}, Lixo removido: {lixo_removido}, Pastas vazias removidas: {pastas_vazias_removidas}")
                print(f"Tempo decorrido: {tempo_decorrido/60:.1f} min")
                ultimo_feedback = time.time()

        # Remove pastas vazias enviando para Lixeira
        for pasta in pastas:
            caminho_pasta = os.path.join(raiz, pasta)
            try:
                if not os.listdir(caminho_pasta):
                    send2trash(caminho_pasta)
                    pastas_vazias_removidas += 1
            except Exception:
                pass

# Relatório final
tempo_total = time.time() - tempo_inicio_total
print("\n✅ Limpeza concluída!")
print(f"Arquivos processados: {arquivos_processados}")
print(f"Duplicados movidos para Lixeira: {duplicados_removidos}")
print(f"Arquivos de lixo movidos para Lixeira: {lixo_removido}")
print(f"Pastas vazias movidas para Lixeira: {pastas_vazias_removidas}")
print(f"Tempo total: {tempo_total/60:.1f} minutos")
