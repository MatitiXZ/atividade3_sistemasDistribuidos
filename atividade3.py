import boto3, random, json, os

# Endereço do servidor MinIO
ENDPOINT = "http://localhost:9001"

# Conexão com o MinIO
ACCESS_KEY = "minioadmin"
SECRET_KEY = "minioadmin"

# Buckets que simulam nós distribuídos
NODES = ["node1", "node2", "node3", "node4", "node5"]
REPLICATION_FACTOR = 2
METADATA_FILE = "metadata.json"

# Cliente S3 apontando para o MinIO
s3 = boto3.client(
    "s3",
    endpoint_url=ENDPOINT,
    aws_access_key_id=ACCESS_KEY,
    aws_secret_access_key=SECRET_KEY
)

def load_metadata():
    return json.load(open(METADATA_FILE)) if os.path.exists(METADATA_FILE) else {}

def save_metadata(metadata):
    with open(METADATA_FILE, "w") as f:
        json.dump(metadata, f, indent=4)

def upload(file_path):
    if not os.path.exists(file_path):
        print("Arquivo não encontrado.")
        return
    metadata = load_metadata()
    filename = os.path.basename(file_path)

    # Escolhe buckets aleatórios para replicação
    chosen = random.sample(NODES, REPLICATION_FACTOR)

    for bucket in chosen:
        s3.upload_file(file_path, bucket, filename)

    metadata[filename] = chosen
    save_metadata(metadata)
    print(f"Arquivo replicado em buckets: {chosen}")

def download(filename):
    metadata = load_metadata()
    if filename not in metadata:
        print("Arquivo não encontrado no sistema.")
        return

    for bucket in metadata[filename]:
        try:
            s3.download_file(bucket, filename, filename)
            print(f"Arquivo '{filename}' baixado de: {bucket}")
            return
        except Exception as e:
            print(f"Tentativa falhou em {bucket}: {e}")
    print("Arquivo não pôde ser baixado de nenhum bucket.")

if __name__ == "__main__":
    while True:
        print("\n1 - Upload\n2 - Download\n3 - Sair")
        op = input("Escolha: ")

        if op == "1":
            caminho = input("Informe o caminho COMPLETO do arquivo para upload: ")
            upload(caminho.strip('"'))
        elif op == "2":
            nome = input("Informe o nome do arquivo para download: ")
            download(nome)
        else:
            break


#
# Passo a passo para o MinIO
# 
# Baixar o MinIO Server Community: https://dl.min.io/server/minio/release/windows-amd64/minio.exe
# Criar uma pasta no diretório "C:\minio" e colocar o arquivo baixado lá
# Criar uma pasta com o nome "data" dentro da pasta "minio"
# No cmd, colocar o comando: cd C:\minio
# Depois o comando: minio.exe server C:\minio\data --console-address ":9001"
# Acessar http://localhost:9001 no navegador
# Logar com minioadmin / minioadmin (credenciais criadas por padrão)
# Criar os 5 buckets nomeando node1, node2, node3, node4, node5
#
# --x--
#
# No terminal integrado do programa rodar o comando: pip install boto3
#
# Para rodar o programa rodar o comando: python atividade3.py