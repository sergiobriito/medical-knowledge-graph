import pandas as pd
import webbrowser
import http.server
import socketserver
import threading
import time
from graph import Graph
from export_graph import export_graph

def load_dataset():
    df = pd.read_parquet("hf://datasets/AKCIT/MedPT/data/train-00000-of-00001.parquet")
    df_final = df.groupby('question_type').head(1000).reset_index(drop=True)
    return df_final

def create_graph(df):
    graph = Graph()
    for i, row in df.iterrows():
        question_id = row['id']
        question = row['question']
        answer = row['answer']
        condition = row['condition']
        medical_specialty = row['medical_specialty']

        condition_id = graph.add_node(condition, "Condicao")
        specialty_id = graph.add_node(medical_specialty, "Especialidade Medica")
        question_id = graph.add_node(question, "Pergunta")
        answer_id = graph.add_node(answer, "Resposta")

        graph.add_edge(specialty_id, condition_id, "TRATA")
        graph.add_edge(question_id, condition_id, "PERGUNTA_SOBRE")
        graph.add_edge(answer_id, question_id, "RESPOSTA_PARA")

        print(f"Processed row: {i+1} / {len(df)}")

    export_graph(graph)

def start_server(filename="graph.html", port=8000):
    def serve():
        handler = http.server.SimpleHTTPRequestHandler
        with socketserver.TCPServer(("", port), handler) as httpd:
            print(f"Serving at http://localhost:{port}")
            httpd.serve_forever()

    threading.Thread(target=serve, daemon=True).start()
    
    time.sleep(1)
    webbrowser.open(f"http://localhost:{port}/{filename}")
    
    print("Press Ctrl+C to stop the server.")
    try:
        while True: time.sleep(1)
    except KeyboardInterrupt:
        print("\nServer stopped.")

df = load_dataset()
print("Dataset shape:", df.shape)

create_graph(df)
start_server()

