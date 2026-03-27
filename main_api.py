from fastapi import FastAPI
from neo4j import GraphDatabase
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import uvicorn
import json
import os

app = FastAPI()

# --- 1. 解决跨域问题 ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- 2. Neo4j 连接配置 ---
URI = "bolt://localhost:7687"
AUTH = ("neo4j", "Ljy449155760")
driver = GraphDatabase.driver(URI, auth=AUTH)


# ==========================================
# 系统 A：历史图谱 (History KG)
# ==========================================
@app.get("/system_history")
def get_history_page():
    return FileResponse("page_history.html")


@app.get("/api/graph_history")
def get_graph_history():
    nodes, links, node_ids = [], [], set()
    with driver.session() as session:
        query = "MATCH (n)-[r]->(m) WHERE n.system = 'history' AND m.system = 'history' RETURN n, r, m LIMIT 200"
        results = session.run(query)
        for record in results:
            for node in [record['n'], record['m']]:
                if node.id not in node_ids:
                    label = list(node.labels)[0] if node.labels else "Unknown"
                    display_name = node.get('title') or node.get('name') or node.get('content', '')[:10]
                    nodes.append({"id": str(node.id), "name": display_name, "category": label,
                                  "value": node.get('content') or node.get('summary') or ""})
                    node_ids.add(node.id)
            links.append({"source": str(record['n'].id), "target": str(record['m'].id), "value": record['r'].type})
    return {"nodes": nodes, "links": links}


# ==========================================
# 系统 B：理论思想图谱 (Ideological KG)
# ==========================================
@app.get("/system_Ideological")
def get_ideological_page():
    return FileResponse("page_Ideological.html")


@app.get("/api/graph_other")
def get_graph_ideological():
    nodes, links, node_ids = [], [], set()
    with driver.session() as session:
        query = "MATCH (n)-[r]->(m) WHERE n.system = 'Ideological' AND m.system = 'Ideological' RETURN n, r, m LIMIT 200"
        results = session.run(query)
        for record in results:
            for node in [record['n'], record['m']]:
                if node.id not in node_ids:
                    label = list(node.labels)[0] if node.labels else "Unknown"
                    for l in node.labels:
                        if l != 'Ideological':
                            label = l
                            break
                    display_name = node.get('title') or node.get('name') or node.get('content', '')[:10]
                    nodes.append({"id": str(node.id), "name": display_name, "category": label,
                                  "value": node.get('content') or node.get('summary') or ""})
                    node_ids.add(node.id)
            links.append({"source": str(record['n'].id), "target": str(record['m'].id), "value": record['r'].type})
    return {"nodes": nodes, "links": links}


# ==========================================
# 系统 C：全新功能 - 原文沉浸式阅读器 (Reader)
# ==========================================
@app.get("/system_reader")
def get_reader_page():
    return FileResponse("page_reader.html")


@app.get("/api/book_chapters")
def get_book_chapters():
    """极速读取已经预处理好的 JSON 文件"""
    json_path = "book_data.json"

    if not os.path.exists(json_path):
        return {"error": "未找到 book_data.json，请先运行 preprocess_txt.py 脚本生成数据。"}

    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    return data


@app.on_event("shutdown")
def shutdown_event():
    driver.close()


if __name__ == "__main__":
    uvicorn.run("main_api:app", host="127.0.0.1", port=8000, reload=True)