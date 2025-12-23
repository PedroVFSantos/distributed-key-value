import sys
import os
import time
from concurrent import futures


sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import grpc
import storage_pb2 as pb2
import storage_pb2_grpc as pb2_grpc
from storage import LocalStorage
from election import BullyElection

class NodeServicer(pb2_grpc.StorageServiceServicer):
    def __init__(self, node_id, peers):
        self.node_id = node_id
        self.storage = LocalStorage()
        self.peers = peers
        self.is_leader = False
        print(f"Nó {self.node_id} inicializado com {len(self.peers)} pares.")

    def Put(self, request, context):
        print(f"Nó {self.node_id} processando escrita: {request.key} = {request.value}")
        
        
        self.storage.set(request.key, request.value)
        
       
        replicated_count = 0
        for peer in self.peers:
            try:
                
                with grpc.insecure_channel(peer['addr']) as channel:
                    stub = pb2_grpc.StorageServiceStub(channel)
                    
                    stub.Replicate(pb2.DataEntry(key=request.key, value=request.value))
                    replicated_count += 1
            except Exception as e:
                print(f"Falha ao replicar para o nó em {peer['addr']}: {e}")

        return pb2.Status(
            success=True, 
            message=f"Dado salvo no nó {self.node_id} e replicado para {replicated_count} nós."
        )

    def Replicate(self, request, context):
        
        print(f"Nó {self.node_id} recebendo REPLICAÇÃO: {request.key} = {request.value}")
        self.storage.set(request.key, request.value)
        return pb2.Status(success=True, message="Replicação concluída")

    def Get(self, request, context):
        val = self.storage.get(request.key)
        print(f"Nó {self.node_id} processando leitura da chave: {request.key}")
        return pb2.DataEntry(key=request.key, value=val)

    def RequestVote(self, request, context):
        return pb2.VoteResponse(ok=True)

    def Heartbeat(self, request, context):
        return pb2.Status(success=True)

def serve():
    
    node_id = int(os.environ.get('NODE_ID', '1'))
    port = 50050 + node_id 
    
    
    raw_peers = os.environ.get('PEERS', '').split(',')
    peers = []
    for p in raw_peers:
        if p:
            addr = p.strip()
           
            try:
                p_id = int(''.join(filter(str.isdigit, addr.split(':')[0])))
                peers.append({'id': p_id, 'addr': addr})
            except ValueError:
                continue

    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    servicer = NodeServicer(node_id, peers)
    pb2_grpc.add_StorageServiceServicer_to_server(servicer, server)
    
    server.add_insecure_port(f'[::]:{port}')
    server.start()
    
    print(f">>> Nó {node_id} ONLINE na porta {port}")
    
    
    try:
        while True:
            time.sleep(86400)
    except KeyboardInterrupt:
        server.stop(0)

if __name__ == '__main__':
    serve()