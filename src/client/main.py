import grpc
import sys
import os

sys.path.append(os.path.join(os.getcwd(), 'src', 'node'))

import storage_pb2 as pb2
import storage_pb2_grpc as pb2_grpc

def run_test():
    print("--- Testando Sistema Distribuído BCC-UFSCar ---")

    with grpc.insecure_channel('localhost:50051') as channel:
        stub = pb2_grpc.StorageServiceStub(channel)
        print("\n[Cliente] Enviando 'Universidade: UFSCar' para o Nó 1...")
        response = stub.Put(pb2.DataEntry(key="Universidade", value="UFSCar"))
        print(f"[Nó 1] Resposta: {response.message}")

    with grpc.insecure_channel('localhost:50052') as channel:
        stub = pb2_grpc.StorageServiceStub(channel)
        print("\n[Cliente] Lendo chave 'Universidade' do Nó 2...")
        data = stub.Get(pb2.Key(key="Universidade"))
        print(f"[Nó 2] Valor recuperado: {data.value}")

if __name__ == '__main__':
    run_test()