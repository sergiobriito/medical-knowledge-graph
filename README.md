# Medical Knowledge Graph

This project provides a simple pipeline to transform the [MedPT](https://huggingface.co/datasets/AKCIT/MedPT) (Brazilian Portuguese medical dataset) into an interactive, web-based **Knowledge Graph**. 
It extracts relationships between medical specialties, health conditions, questions, and answers, then visualizes them using a HTML simulation.

This project is for study purposes only.

## Architecture

The project is divided into three core modules:

1.  **`graph.py`**: Defines `Node` and `Graph` classes that manage the in-memory data structure and prevent duplicate entries.
2.  **`export_graph.py`**: Converts the Python graph into a JSON data structure and bundles it with a dynamic HTML/CSS/JS frontend.
3.  **`create_graph.py`**: Handles data loading, triggers the graph construction, and launches the local web server.

## Schema Definition

The graph follows a specific medical ontology:

| Node Type | Description | Relation | Connected To |
| :--- | :--- | :--- | :--- |
| **Pergunta** | User Question | `PERGUNTA_SOBRE` | Condição |
| **Resposta** | Professional Answer | `RESPOSTA_PARA` | Pergunta |
| **Especialidade Medica** | Medical Specialty | `TRATA` | Condição |
| **Condicao** | Health Condition/Disease | - | - |

## Installation & Usage

### 1. Prerequisites
Ensure you have Python installed. You will need `pandas` and `pyarrow` (for Parquet files):

```bash
pip install pandas pyarrow
```

### 2. Running the Project
Execute the main script to generate the graph and start the server:

```bash
python create_graph.py
```

### 3. Viewing the Graph
Once the script finishes processing:
1.  A browser window will automatically open at `http://localhost:8000/graph.html`.
2.  The script will generate three files in your directory:
    * `graph.json`: The raw graph data.
    * `graph.js`: The visualization logic.
    * `graph.html`: The user interface.
