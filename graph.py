from enum import Enum

class NodeType(Enum):
    CONDITION = 'Condicao'
    MEDICAL_SPECIALTY = 'Especialidade Medica'
    QUESTION = 'Pergunta'
    ANSWER = 'Resposta'

class RelationType(Enum):
    TREATS = 'TRATA'
    ASKS_ABOUT = 'PERGUNTA_SOBRE'
    ANSWER_FOR = 'RESPOSTA_PARA'

class Node:
    def __init__(self, node_id, name, node_type):
        self.id = node_id
        self.name = name
        self.type = node_type
        self.metadata = {}
        self.edges = []
    
    def add_edge(self, target_id, relation):
        for edge in self.edges:
            if edge['target'] == target_id and edge['relation'] == relation:
                return
        self.edges.append({'target': target_id, 'relation': relation})

class Graph:
    def __init__(self):
        self.nodes_by_id = {}
        self.nodes_by_name = {}
        self.edges = []
        self.next_id = 0

    def add_node(self, name, node_type):
        name_key = name.lower().strip()
        if name_key not in self.nodes_by_name:
            node = Node(self.next_id, name, node_type)
            self.nodes_by_id[self.next_id] = node
            self.nodes_by_name[name_key] = node
            self.next_id += 1
        return self.nodes_by_name[name_key].id

    def add_edge(self, source_id, target_id, relation):
        exists = any(e['source'] == source_id and 
                     e['target'] == target_id and 
                     e['relation'] == relation for e in self.edges)
        
        if not exists:
            self.edges.append({'source': source_id, 'target': target_id, 'relation': relation})
            self.nodes_by_id[source_id].add_edge(target_id, relation)