import json
import os

def export_graph(graph, filename_base="graph"):
    adjacency_map = {n_id: [] for n_id in graph.nodes_by_id}
    
    for edge in graph.edges:
        src_id = edge['source']
        tgt_id = edge['target']
        rel = edge['relation']
        
        src_name = graph.nodes_by_id[src_id].name
        tgt_name = graph.nodes_by_id[tgt_id].name
        
        adjacency_map[src_id].append({"name": tgt_name, "rel": rel})
        adjacency_map[tgt_id].append({"name": src_name, "rel": rel})

    nodes_list = []
    for n in graph.nodes_by_id.values():
        display_name = n.name
        if len(display_name) > 40:
            display_name = display_name[:37] + "..."

        nodes_list.append({
            "id": n.id,
            "full_name": n.name,
            "name": display_name,
            "type": n.type,
            "adj": adjacency_map[n.id]
        })

    links_list = [{"source": e['source'], "target": e['target'], "type": e['relation']} for e in graph.edges]

    with open(f"{filename_base}.json", "w", encoding="utf-8") as f:
        json.dump({"nodes": nodes_list, "links": links_list}, f, ensure_ascii=False)

    js_content = f"""
    let data = null;
    let simulation = null;
    let width = window.innerWidth, height = window.innerHeight;
    const dpr = window.devicePixelRatio || 1;
    let transform = d3.zoomIdentity;
    let selectedNode = null;
    const canvas = document.querySelector("#canvas");
    const ctx = canvas.getContext("2d");

    const nodeColors = {{
        "Condicao": "#fb7185",
        "Especialidade Medica": "#38bdf8",
        "Pergunta": "#fbbf24",
        "Resposta": "#34d399",
        "Outro": "#9ca3af"
    }};

    window.activeFilters = {{
        "Condicao": true,
        "Especialidade Medica": true,
        "Pergunta": true,
        "Resposta": true,
        "Outro": true
    }};

    async function loadGraph() {{
        try {{
            const response = await fetch('{filename_base}.json');
            data = await response.json();
            createLegend();
            initSimulation();
            resize();
            setupSearch();
        }} catch (e) {{
            console.error(e);
        }}
    }}

    function createLegend() {{
        const container = document.getElementById('legend-filters');
        if (!container) return;
        
        container.innerHTML = Object.entries(nodeColors).map(([type, color]) => `
            <div class="filter-item">
                <input type="checkbox" id="check-${{type}}" ${{window.activeFilters[type] ? 'checked' : ''}} 
                    onchange="window.toggleFilter('${{type}}')">
                <div class="filter-dot" style="background: ${{color}};"></div>
                <label for="check-${{type}}">${{type}}</label>
            </div>
        `).join('');
    }}

    window.toggleFilter = function(type) {{
        window.activeFilters[type] = !window.activeFilters[type];
        render();
    }};

    function initSimulation() {{
        simulation = d3.forceSimulation(data.nodes)
            .force("link", d3.forceLink(data.links).id(d => d.id).distance(100))
            .force("charge", d3.forceManyBody().strength(-300))
            .force("center", d3.forceCenter(width / 2, height / 2))
            .force("collision", d3.forceCollide().radius(50))
            .on("tick", render);
    }}

    function render() {{
        ctx.clearRect(0, 0, width, height);
        ctx.save();
        ctx.translate(transform.x, transform.y);
        ctx.scale(transform.k, transform.k);

        data.links.forEach(link => {{
            const sType = typeof link.source === 'object' ? link.source.type : data.nodes.find(n => n.id === link.source).type;
            const tType = typeof link.target === 'object' ? link.target.type : data.nodes.find(n => n.id === link.target).type;

            if (window.activeFilters[sType] && window.activeFilters[tType]) {{
                ctx.beginPath();
                ctx.moveTo(link.source.x, link.source.y);
                ctx.lineTo(link.target.x, link.target.y);
                ctx.strokeStyle = (selectedNode && (link.source.id === selectedNode.id || link.target.id === selectedNode.id)) 
                    ? "rgba(56, 189, 248, 0.8)" : "rgba(150, 150, 150, 0.1)";
                ctx.lineWidth = (selectedNode && (link.source.id === selectedNode.id || link.target.id === selectedNode.id)) ? 2 : 1;
                ctx.stroke();
            }}
        }});

        data.nodes.forEach(node => {{
            if (window.activeFilters[node.type]) {{
                ctx.beginPath();
                ctx.arc(node.x, node.y, node === selectedNode ? 8 : 5, 0, 2 * Math.PI);
                ctx.fillStyle = nodeColors[node.type] || nodeColors["Outro"];
                ctx.fill();
                
                if (transform.k > 0.6 || node === selectedNode) {{
                    ctx.font = node === selectedNode ? "bold 12px Inter" : "10px Inter";
                    ctx.fillStyle = node === selectedNode ? "var(--accent)" : "var(--node-label)";
                    ctx.fillText(node.name, node.x + 8, node.y + 3);
                }}
            }}
        }});
        ctx.restore();
    }}

    function setupSearch() {{
        const searchInput = document.getElementById('search');
        const resultsContainer = document.getElementById('search-results');
        
        searchInput.addEventListener('input', (e) => {{
            const term = e.target.value.toLowerCase();
            if (term.length < 2) {{ resultsContainer.style.display = 'none'; return; }}
            
            const matches = data.nodes.filter(n => 
                n.full_name.toLowerCase().includes(term) && window.activeFilters[n.type]
            ).slice(0, 10);
            
            resultsContainer.innerHTML = matches.map(n => `
                <div class="search-item" onclick="window.jumpToNodeById(${{n.id}})">
                    <strong>${{n.name}}</strong><br>
                    <small>${{n.type}}</small>
                </div>
            `).join('');
            resultsContainer.style.display = matches.length ? 'block' : 'none';
        }});
    }}

    window.jumpToNodeById = function(id) {{
        const node = data.nodes.find(n => n.id === id);
        if (node) window.jumpToNode(node);
        document.getElementById('search-results').style.display = 'none';
        document.getElementById('search').value = '';
    }};

    window.jumpToNode = function(node) {{
        selectedNode = node;
        const t = d3.zoomIdentity.translate(width/2 - node.x*1.5, height/2 - node.y*1.5).scale(1.5);
        d3.select(canvas).transition().duration(750).call(zoom.transform, t);
        showSidebar(node);
    }};

    function showSidebar(node) {{
        const sidebar = document.getElementById("sidebar");
        document.getElementById("side-type").textContent = node.type;
        document.getElementById("side-name").textContent = node.name;
        document.getElementById("side-full-name").textContent = node.full_name;
        
        const relsContainer = document.getElementById("side-rels");
        relsContainer.innerHTML = "";

        const seen = new Set();
        
        node.adj.forEach(a => {{
            const relKey = `${{a.rel}}-${{a.name}}`;
            if (seen.has(relKey)) return;
            seen.add(relKey);

            const target = data.nodes.find(n => n.full_name === a.name);
            if (target && window.activeFilters[target.type]) {{
                const div = document.createElement("div");
                div.className = "rel-item";
                div.onclick = () => window.jumpToNode(target);
                div.innerHTML = `<span class=\"rel-type\">${{a.rel}}</span><strong>${{a.name}}</strong>`;
                relsContainer.appendChild(div);
            }}
        }});
        sidebar.style.display = "block";
        render();
    }}

    window.closeSidebar = function() {{
        selectedNode = null;
        document.getElementById("sidebar").style.display = "none";
        render();
    }};

    window.toggleTheme = function() {{
        document.body.classList.toggle('light-mode');
        const btn = document.getElementById('theme-btn');
        btn.textContent = document.body.classList.contains('light-mode') ? '🌙' : '☀️';
    }};

    function resize() {{
        width = window.innerWidth;
        height = window.innerHeight;
        canvas.width = width * dpr;
        canvas.height = height * dpr;
        canvas.style.width = width + "px";
        canvas.style.height = height + "px";
        ctx.scale(dpr, dpr);
        if (simulation) simulation.force("center", d3.forceCenter(width / 2, height / 2)).alpha(0.3).restart();
        render();
    }}

    const zoom = d3.zoom().scaleExtent([0.1, 8]).on("zoom", (e) => {{ transform = e.transform; render(); }});
    d3.select(canvas).call(zoom);

    canvas.addEventListener("click", (e) => {{
        const p = transform.invert([e.offsetX, e.offsetY]);
        const node = simulation.find(p[0], p[1], 20);
        if (node && window.activeFilters[node.type]) window.jumpToNode(node);
        else window.closeSidebar();
    }});

    window.addEventListener("resize", resize);
    loadGraph();
    """

    with open(f"{filename_base}.js", "w", encoding="utf-8") as f:
        f.write(js_content)

    html_template = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Medical Knowledge Graph</title>
        <script src="https://d3js.org/d3.v7.min.js"></script>
        <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap" rel="stylesheet">
        <style>
            :root {{
                --bg: #0b0d0f;
                --card-bg: rgba(23, 27, 31, 0.98);
                --text-main: #f1f5f9;
                --text-secondary: #94a3b8;
                --accent: #38bdf8;
                --border: rgba(255, 255, 255, 0.1);
                --shadow: 0 10px 40px rgba(0, 0, 0, 0.6);
                --node-label: rgba(255, 255, 255, 0.7);
            }}
            body.light-mode {{
                --bg: #f8fafc;
                --card-bg: rgba(255, 255, 255, 0.98);
                --text-main: #1e293b;
                --text-secondary: #64748b;
                --accent: #0284c7;
                --border: rgba(0, 0, 0, 0.1);
                --shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
                --node-label: #334155;
            }}
            body {{
                margin: 0; overflow: hidden; font-family: 'Inter', sans-serif;
                background: var(--bg); color: var(--text-main);
            }}
            #canvas {{ width: 100vw; height: 100vh; display: block; }}
            .controls {{
                position: fixed; top: 20px; left: 20px;
                width: 280px; background: var(--card-bg);
                padding: 20px; border-radius: 16px;
                border: 1px solid var(--border); box-shadow: var(--shadow);
                backdrop-filter: blur(12px); z-index: 100;
            }}
            .controls h3 {{ margin: 0 0 15px 0; font-size: 18px; }}
            .search-container {{ position: relative; }}
            input {{
                width: 100%; padding: 12px; background: rgba(0,0,0,0.2);
                border: 1px solid var(--border); border-radius: 8px;
                color: white; box-sizing: border-box; outline: none;
            }}
            body.light-mode input {{ background: white; color: black; }}
            #search-results {{
                position: absolute; width: 100%; background: var(--card-bg);
                border-radius: 8px; margin-top: 5px; max-height: 200px;
                overflow-y: auto; border: 1px solid var(--border); display: none;
            }}
            .filter-section {{ margin-top: 20px; padding-top: 15px; border-top: 1px solid var(--border); }}
            .filter-section h4 {{ margin: 0 0 12px 0; font-size: 11px; text-transform: uppercase; color: var(--text-secondary); }}
            .filter-item {{
                display: flex; align-items: center; margin-bottom: 10px; cursor: pointer;
            }}
            .filter-item input {{ width: auto; margin-right: 12px; cursor: pointer; }}
            .filter-dot {{ width: 10px; height: 10px; border-radius: 50%; margin-right: 10px; }}
            .filter-item label {{ font-size: 13px; cursor: pointer; flex-grow: 1; }}
            
            #sidebar {{
                position: fixed; right: 20px; top: 20px; bottom: 20px;
                width: 350px; background: var(--card-bg);
                padding: 30px; border-radius: 20px;
                border: 1px solid var(--border); box-shadow: var(--shadow);
                display: none; overflow-y: auto; z-index: 100;
            }}
            .tag {{
                display: inline-block; padding: 4px 10px; border-radius: 6px;
                background: var(--accent); color: white; font-size: 11px;
                font-weight: bold; text-transform: uppercase; margin-bottom: 15px;
            }}
            .rel-item {{
                padding: 12px; margin: 8px 0; border-radius: 10px;
                background: rgba(0,0,0,0.05); border: 1px solid var(--border);
                cursor: pointer; font-size: 13px;
            }}
            .rel-type {{ display: block; font-size: 10px; color: var(--text-secondary); margin-bottom: 4px; }}
            .theme-toggle {{
                position: fixed; bottom: 20px; left: 20px;
                width: 45px; height: 45px; border-radius: 50%;
                background: var(--card-bg); border: 1px solid var(--border);
                cursor: pointer; z-index: 101; font-size: 20px;
            }}
        </style>
    </head>
    <body>
        <button class="theme-toggle" onclick="toggleTheme()" id="theme-btn">🌙</button>
        
        <div class="controls">
            <h3>Buscar</h3>
            <div class="search-container">
                <input type="text" id="search" placeholder="..." autocomplete="off">
                <div id="search-results"></div>
            </div>
            
            <div class="filter-section">
                <h4>Filtrar por Tipo</h4>
                <div id="legend-filters"></div>
            </div>
        </div>

        <canvas id="canvas"></canvas>
        
        <div id="sidebar">
            <div id="sidebar-content">
                <span class="tag" id="side-type">Type</span>
                <h2 id="side-name">Name</h2>
                <p id="side-full-name" style="font-size: 14px; line-height: 1.6; color: var(--text-secondary);"></p>
                <div id="side-rels"></div>
            </div>
        </div>

        <script src="{filename_base}.js"></script>
    </body>
    </html>
    """

    with open(f"{filename_base}.html", "w", encoding="utf-8") as f:
        f.write(html_template)

    print(f"Exported graph to {filename_base}.html")